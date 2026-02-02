import cv2
import math
import numpy as np
from ultralytics import YOLO
from collections import deque
import easyocr
import os
from datetime import datetime
import csv

# ---------------- SETTINGS ----------------
VIDEO_PATH = "video.mp4"
WINDOW_WIDTH = 960
WINDOW_HEIGHT = 540
SMOOTHING_WINDOW = 10
SPEED_LIMIT = 80  # km/h

ROAD_WIDTH = 9
ROAD_LENGTH = 30

# Road points for homography
src_pts = np.array([[656, 1444],[1476, 1620],[1692, 1224],[1188, 1204]], dtype=np.float32)
dst_pts = np.array([[0, ROAD_LENGTH],[ROAD_WIDTH, ROAD_LENGTH],[ROAD_WIDTH, 0],[0, 0]], dtype=np.float32)
H, _ = cv2.findHomography(src_pts, dst_pts)
road_polygon = src_pts.astype(int)

# ---------------- MODEL ----------------
model = YOLO("yolov8n.pt")  # or yolov8s.pt
cap = cv2.VideoCapture(VIDEO_PATH)
FPS = cap.get(cv2.CAP_PROP_FPS) or 30

cv2.namedWindow("Speed Detection", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Speed Detection", WINDOW_WIDTH, WINDOW_HEIGHT)

# ---------------- TRACKING ----------------
track_history = {}   # id -> deque of world points
next_id = 0

# ---------------- VIOLATION LOGGING ----------------
os.makedirs("violations", exist_ok=True)
log_file = "violations.csv"
if not os.path.exists(log_file):
    with open(log_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Vehicle_ID", "License_Plate", "Max_Speed_kmh", "Time", "Image"])

violated_vehicles = {}  # tid -> dict {plate, max_speed, time, img_path}

# ---------------- EASYOCR ----------------
reader = easyocr.Reader(['en'])

# ---------------- HELPERS ----------------
def project_point(pt):
    p = np.array([[pt[0], pt[1], 1]], dtype=np.float32).T
    dst = H @ p
    dst /= dst[2]
    return (dst[0][0], dst[1][0])

def calculate_speed(history):
    if len(history) < 2: return 0
    p1, p2 = history[0], history[-1]
    dist = math.hypot(p2[0]-p1[0], p2[1]-p1[1])
    time = (len(history)-1)/FPS
    return dist/time*3.6

def point_inside_polygon(point, polygon):
    return cv2.pointPolygonTest(polygon, point, False) >= 0

def read_license_plate(image):
    results = reader.readtext(image)
    plates = [res[1] for res in results]
    return " ".join(plates).strip()

# ---------------- MAIN LOOP ----------------
while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break

    cv2.polylines(frame, [road_polygon], True, (255, 0, 0), 2)

    results = model(frame, verbose=False)
    detections = results[0].boxes.xyxy.cpu().numpy()
    classes = results[0].boxes.cls.cpu().numpy()

    vehicle_classes = [2,5,7]
    vehicle_boxes = [box for box, cls in zip(detections, classes) if int(cls) in vehicle_classes]

    new_track_history = {}

    for box in vehicle_boxes:
        x1, y1, x2, y2 = map(int, box)
        cx, cy = (x1+x2)//2, (y1+y2)//2

        if not point_inside_polygon((cx,cy), road_polygon):
            continue

        world_pt = project_point((cx,cy))
        assigned = False

        for tid, history in track_history.items():
            last_pt = history[-1]
            dist = math.hypot(world_pt[0]-last_pt[0], world_pt[1]-last_pt[1])

            if dist < 2:
                history.append(world_pt)
                if len(history) > SMOOTHING_WINDOW:
                    history.popleft()

                speed = calculate_speed(history)
                new_track_history[tid] = history

                color = (0,255,0)
                cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
                cv2.putText(frame,f"{int(speed)} km/h",(x1,y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX,1.2,(0,0,255),3)

                # ---------------- SPEED VIOLATION ----------------
                if speed > SPEED_LIMIT:
                    if tid not in violated_vehicles:
                        vehicle_img = frame[y1:y2, x1:x2]
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        img_path = f"violations/vehicle_{tid}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                        cv2.imwrite(img_path, vehicle_img)

                        plate = read_license_plate(vehicle_img)

                        violated_vehicles[tid] = {
                            "plate": plate,
                            "max_speed": int(speed),
                            "time": timestamp,
                            "img_path": img_path
                        }

                        with open(log_file, "a", newline="") as f:
                            writer = csv.writer(f)
                            writer.writerow([tid, plate, int(speed), timestamp, img_path])

                    else:
                        # update max speed if current speed is higher
                        if speed > violated_vehicles[tid]["max_speed"]:
                            violated_vehicles[tid]["max_speed"] = int(speed)
                assigned = True
                break

        if not assigned:
            new_track_history[next_id] = deque([world_pt], maxlen=SMOOTHING_WINDOW)
            cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
            cv2.putText(frame,"0 km/h",(x1,y1-10),cv2.FONT_HERSHEY_SIMPLEX,1.2,(0,0,255),3)
            next_id += 1

    track_history = new_track_history

    frame_resized = cv2.resize(frame,(WINDOW_WIDTH,WINDOW_HEIGHT))
    cv2.imshow("Speed Detection", frame_resized)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
