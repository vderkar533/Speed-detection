import cv2
import time
import numpy as np
from ultralytics import YOLO
from scipy.spatial import distance as dist

VIDEO_PATH = "plant_vid_1.mp4"
PIXELS_PER_METER = 42   # <-- calibrate this
MAX_DIST = 80           # max centroid jump for same vehicle

model = YOLO("yolov8n.pt")  # use yolov8s.pt for better accuracy

cap = cv2.VideoCapture(VIDEO_PATH)

trackers = {}
speeds = {}
next_id = 0

def centroid(box):
    x1, y1, x2, y2 = box
    return int((x1 + x2) / 2), int((y1 + y2) / 2)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    now = time.time()

    results = model(frame, conf=0.25, iou=0.5)[0]

    detections = []
    for box, cls in zip(results.boxes.xyxy, results.boxes.cls):
        cls = int(cls)
        if cls in [2, 3, 5, 7]:  # car, motorcycle, bus, truck
            box = box.cpu().numpy()
            detections.append(box)

    new_trackers = {}

    for box in detections:
        c = centroid(box)

        matched_id = None
        min_d = float("inf")

        for tid, (prev_c, prev_t) in trackers.items():
            d = dist.euclidean(prev_c, c)
            if d < min_d and d < MAX_DIST:
                min_d = d
                matched_id = tid

        if matched_id is None:
            new_trackers[next_id] = (c, now)
            next_id += 1
        else:
            prev_c, prev_t = trackers[matched_id]
            px_dist = dist.euclidean(prev_c, c)
            meters = px_dist / PIXELS_PER_METER
            dt = now - prev_t

            if dt > 0:
                speed_kmph = (meters / dt) * 3.6
                speeds[matched_id] = speed_kmph

            new_trackers[matched_id] = (c, now)

        x1, y1, x2, y2 = map(int, box)
        cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)

        if matched_id in speeds:
            cv2.putText(
                frame,
                f"{speeds[matched_id]:.1f} km/h",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0,0,255),
                2
            )

    trackers = new_trackers

    cv2.imshow("Accurate Speed Detection", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
