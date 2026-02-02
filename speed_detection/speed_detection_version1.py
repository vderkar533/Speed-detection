import cv2
import math
import numpy as np
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort
from collections import deque

# ---------------- LOAD CAMERA PARAMETERS ----------------
# Approximate camera matrix (bypass chessboard calibration)
mtx = np.array([[600, 0, 320],
                [0, 600, 240],
                [0, 0, 1]], dtype=np.float32)
dist = np.zeros(5)

# ---------------- ROAD SETUP ----------------
ROAD_WIDTH = 8
ROAD_LENGTH = 30

src_pts = np.array([
    [508,1508],[1368,1744],[1664,1300],[1128,1228]
], dtype=np.float32)

dst_pts = np.array([
    [0,ROAD_LENGTH],[ROAD_WIDTH,ROAD_LENGTH],[ROAD_WIDTH,0],[0,0]
], dtype=np.float32)

H,_ = cv2.findHomography(src_pts,dst_pts)
road_polygon = src_pts.astype(int)

# ---------------- INIT DETECTION ----------------
model = YOLO("yolov8s.pt")  # Use a slightly bigger model for better detection
tracker = DeepSort(max_age=30)

cap = cv2.VideoCapture("video.mp4")
FPS = cap.get(cv2.CAP_PROP_FPS)
if FPS == 0: FPS = 30

track_history = {}

# ---------------- HELPERS ----------------
def project(pt):
    p = np.array([[pt[0],pt[1],1]],dtype=np.float32).T
    d = H@p
    d/=d[2]
    return (d[0][0],d[1][0])

def point_in_road(pt):
    return cv2.pointPolygonTest(road_polygon,pt,False)>=0

def calc_speed(history):
    if len(history)<2: return 0
    p1,p2=history[0],history[-1]
    dist=math.hypot(p2[0]-p1[0],p2[1]-p1[1])
    time=(len(history)-1)/FPS
    return (dist/time)*3.6

# ---------------- MAIN LOOP ----------------
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.undistort(frame, mtx, dist)

    # Draw road polygon
    cv2.polylines(frame, [road_polygon], True, (255,0,0), 2)

    # Run YOLO detection
    results = model(frame, verbose=False)[0]

    detections = []
    if len(results.boxes) == 0:
        print("No objects detected in this frame.")
    for box, cls in zip(results.boxes.xyxy.cpu().numpy(),
                         results.boxes.cls.cpu().numpy()):
        x1, y1, x2, y2 = box
        cls_id = int(cls)
        # COCO IDs for vehicles: 2=car, 5=bus, 7=truck
        if cls_id in [2,5,7]:
            detections.append(([x1,y1,x2-x1,y2-y1], 1.0, "vehicle"))
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0,255,255), 2)
            cv2.putText(frame, f"Class {cls_id}", (int(x1), int(y1)-5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,255), 1)

    # Update tracker
    tracks = tracker.update_tracks(detections, frame=frame)

    for track in tracks:
        if not track.is_confirmed():
            continue

        tid = track.track_id
        l, t, r, b = map(int, track.to_ltrb())
        cx, cy = l + (r-l)//2, t + (b-t)//2

        if not point_in_road((cx, cy)):
            continue

        world_pt = project((cx, cy))

        if tid not in track_history:
            track_history[tid] = deque(maxlen=10)

        track_history[tid].append(world_pt)
        speed = calc_speed(track_history[tid])

        cv2.rectangle(frame, (l, t), (r, b), (0,255,0), 2)
        cv2.putText(frame, f"{int(speed)} km/h", (l, t-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

    # Show frame
    frame_resized = cv2.resize(frame, (960,540))
    cv2.imshow("Speed Detection", frame_resized)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
        break

cap.release()
cv2.destroyAllWindows()
