# import cv2
# import time
# import numpy as np
# from ultralytics import YOLO

# VIDEO_PATH = "plant_vid_1.mp4"

# # ------------------ REAL WORLD DIMENSIONS ------------------
# REAL_WIDTH = 10.0     # meters (road width)
# REAL_HEIGHT = 40.0    # meters (visible road length)
# # -----------------------------------------------------------

# # ------------------ ROAD POINTS (PIXELS) -------------------
# # YOU MUST SET THESE FROM YOUR VIDEO
# src_pts = np.float32([
#     [420, 300],   # top-left
#     [860, 300],   # top-right
#     [200, 720],   # bottom-left
#     [1080, 720]   # bottom-right
# ])

# dst_pts = np.float32([
#     [0, 0],
#     [REAL_WIDTH, 0],
#     [0, REAL_HEIGHT],
#     [REAL_WIDTH, REAL_HEIGHT]
# ])
# # -----------------------------------------------------------

# H, _ = cv2.findHomography(src_pts, dst_pts)

# model = YOLO("yolov8s.pt")  # s-model recommended

# cap = cv2.VideoCapture(VIDEO_PATH)

# track_history = {}   # id: (world_point, time)
# speeds = {}

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         break

#     now = time.time()

#     results = model.track(
#         frame,
#         persist=True,
#         tracker="bytetrack.yaml",
#         conf=0.3,
#         iou=0.5
#     )[0]

#     if results.boxes.id is None:
#         continue

#     for box, tid in zip(results.boxes.xyxy, results.boxes.id):
#         tid = int(tid)
#         x1, y1, x2, y2 = box.cpu().numpy()

#         # bottom-center point (best ground contact)
#         px = (x1 + x2) / 2
#         py = y2

#         point = np.array([[px, py]], dtype="float32")
#         world_point = cv2.perspectiveTransform(point[None, :, :], H)[0][0]

#         if tid in track_history:
#             prev_point, prev_time = track_history[tid]
#             dist_m = np.linalg.norm(world_point - prev_point)
#             dt = now - prev_time

#             if dt > 0:
#                 speeds[tid] = (dist_m / dt) * 3.6  # km/h

#         track_history[tid] = (world_point, now)

#         # Draw
#         cv2.rectangle(frame, (int(x1),int(y1)), (int(x2),int(y2)), (0,255,0), 2)

#         if tid in speeds:
#             cv2.putText(
#                 frame,
#                 f"{speeds[tid]:.1f} km/h",
#                 (int(x1), int(y1)-10),
#                 cv2.FONT_HERSHEY_SIMPLEX,
#                 0.6,
#                 (0,0,255),
#                 2
#             )

#     cv2.imshow("High Accuracy Speed Detection", frame)
#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()
#########################only object detction










# import cv2
# import time
# import numpy as np
# from ultralytics import YOLO

# # -------------------- CONFIG --------------------
# VIDEO_PATH = "plant_vid_1.mp4"

# REAL_WIDTH = 10.0     # meters (road width)
# REAL_HEIGHT = 40.0    # meters (road length)

# ALPHA = 0.2           # smoothing factor (lower = steadier)

# # Pick these 4 road points from YOUR video
# SRC_POINTS = np.float32([
#     [420, 300],   # top-left
#     [860, 300],   # top-right
#     [200, 720],   # bottom-left
#     [1080, 720]   # bottom-right
# ])

# DST_POINTS = np.float32([
#     [0, 0],
#     [REAL_WIDTH, 0],
#     [0, REAL_HEIGHT],
#     [REAL_WIDTH, REAL_HEIGHT]
# ])
# # ------------------------------------------------

# H, _ = cv2.findHomography(SRC_POINTS, DST_POINTS)

# model = YOLO("yolov8s.pt")
# cap = cv2.VideoCapture(VIDEO_PATH)

# track_history = {}   # id -> (world_point, time)
# speeds = {}          # smoothed speed

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         break

#     now = time.time()

#     results = model.track(
#         frame,
#         persist=True,
#         tracker="bytetrack.yaml",
#         conf=0.3,
#         iou=0.5
#     )[0]

#     if results.boxes.id is None:
#         cv2.imshow("Speed Detection", frame)
#         if cv2.waitKey(1) & 0xFF == 27:
#             break
#         continue

#     for box, tid in zip(results.boxes.xyxy, results.boxes.id):
#         tid = int(tid)
#         x1, y1, x2, y2 = box.cpu().numpy()

#         # bottom-center (road contact point)
#         px = (x1 + x2) / 2
#         py = y2

#         point = np.array([[px, py]], dtype="float32")
#         world_point = cv2.perspectiveTransform(point[None, :, :], H)[0][0]

#         if tid in track_history:
#             prev_point, prev_time = track_history[tid]
#             dist_m = np.linalg.norm(world_point - prev_point)
#             dt = now - prev_time

#             if dt > 0:
#                 raw_speed = (dist_m / dt) * 3.6  # km/h

#                 # -------- EMA SMOOTHING --------
#                 if tid in speeds:
#                     speeds[tid] = ALPHA * raw_speed + (1 - ALPHA) * speeds[tid]
#                 else:
#                     speeds[tid] = raw_speed
#                 # ------------------------------

#         track_history[tid] = (world_point, now)

#         # Draw box
#         cv2.rectangle(frame, (int(x1), int(y1)),
#                              (int(x2), int(y2)), (0,255,0), 2)

#         # Draw speed
#         if tid in speeds:
#             cv2.putText(
#                 frame,
#                 f"{speeds[tid]:.1f} km/h",
#                 (int(x1), int(y1) - 10),
#                 cv2.FONT_HERSHEY_SIMPLEX,
#                 0.6,
#                 (0,0,255),
#                 2
#             )

#     cv2.imshow("Stable Vehicle Speed", frame)
#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()
#######object detction with smooth speed showing








# import cv2
# import time
# import numpy as np
# from ultralytics import YOLO

# # ---------------- CONFIG ----------------
# VIDEO_PATH = "plant_vid_1.mp4"

# REAL_WIDTH = 10.0
# REAL_HEIGHT = 40.0

# ALPHA = 0.2                  # smoothing
# MIN_MOVEMENT_METERS = 0.05   # jitter threshold
# MIN_SPEED_KMPH = 1.0         # static suppression
# IOU_THRESHOLD = 0.5

# SRC_POINTS = np.float32([
#     [420, 300],
#     [860, 300],
#     [200, 720],
#     [1080, 720]
# ])

# DST_POINTS = np.float32([
#     [0, 0],
#     [REAL_WIDTH, 0],
#     [0, REAL_HEIGHT],
#     [REAL_WIDTH, REAL_HEIGHT]
# ])
# # ---------------------------------------

# H, _ = cv2.findHomography(SRC_POINTS, DST_POINTS)

# model = YOLO("yolov8s.pt")
# cap = cv2.VideoCapture(VIDEO_PATH)

# track_history = {}
# speeds = {}

# # ---------- Helper Functions ----------
# def iou(boxA, boxB):
#     xA = max(boxA[0], boxB[0])
#     yA = max(boxA[1], boxB[1])
#     xB = min(boxA[2], boxB[2])
#     yB = min(boxA[3], boxB[3])
#     inter = max(0, xB - xA) * max(0, yB - yA)
#     areaA = (boxA[2]-boxA[0])*(boxA[3]-boxA[1])
#     areaB = (boxB[2]-boxB[0])*(boxB[3]-boxB[1])
#     return inter / (areaA + areaB - inter + 1e-6)

# def merge_boxes(boxes, ids):
#     merged = []
#     used = set()
#     for i, (b1, id1) in enumerate(zip(boxes, ids)):
#         if i in used:
#             continue
#         x1, y1, x2, y2 = b1
#         for j, (b2, _) in enumerate(zip(boxes, ids)):
#             if j <= i or j in used:
#                 continue
#             if iou(b1, b2) > IOU_THRESHOLD:
#                 x1 = min(x1, b2[0])
#                 y1 = min(y1, b2[1])
#                 x2 = max(x2, b2[2])
#                 y2 = max(y2, b2[3])
#                 used.add(j)
#         merged.append(([x1, y1, x2, y2], id1))
#     return merged
# # ------------------------------------

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         break

#     now = time.time()

#     results = model.track(
#         frame,
#         persist=True,
#         tracker="bytetrack.yaml",
#         conf=0.3,
#         iou=0.5
#     )[0]

#     if results.boxes.id is None:
#         cv2.imshow("Vehicle Speed Detection", frame)
#         if cv2.waitKey(1) & 0xFF == 27:
#             break
#         continue

#     boxes = []
#     ids = []

#     for box, cls, tid in zip(
#         results.boxes.xyxy,
#         results.boxes.cls,
#         results.boxes.id
#     ):
#         if int(cls) in [2, 3, 5, 7]:  # vehicle classes
#             boxes.append(box.cpu().numpy())
#             ids.append(int(tid))

#     merged = merge_boxes(boxes, ids)

#     for box, tid in merged:
#         x1, y1, x2, y2 = box
#         px = (x1 + x2) / 2
#         py = y2

#         world_point = cv2.perspectiveTransform(
#             np.array([[[px, py]]], dtype="float32"), H
#         )[0][0]

#         if tid in track_history:
#             prev_point, prev_time = track_history[tid]
#             dist_m = np.linalg.norm(world_point - prev_point)
#             dt = now - prev_time

#             if dist_m > MIN_MOVEMENT_METERS and dt > 0:
#                 raw_speed = (dist_m / dt) * 3.6

#                 if raw_speed > MIN_SPEED_KMPH:
#                     speeds[tid] = (
#                         ALPHA * raw_speed +
#                         (1 - ALPHA) * speeds.get(tid, raw_speed)
#                     )

#         track_history[tid] = (world_point, now)

#         cv2.rectangle(frame, (int(x1), int(y1)),
#                              (int(x2), int(y2)), (0,255,0), 2)

#         if tid in speeds:
#             cv2.putText(
#                 frame,
#                 f"{speeds[tid]:.1f} km/h",
#                 (int(x1), int(y1)-10),
#                 cv2.FONT_HERSHEY_SIMPLEX,
#                 0.6,
#                 (0,0,255),
#                 2
#             )

#     cv2.imshow("Vehicle Speed Detection", frame)
#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()
###################vehicle only detected











# import cv2
# import time
# import numpy as np
# from ultralytics import YOLO

# VIDEO_PATH = "plant_vid_1.mp4"

# # -------- REAL WORLD DIMENSIONS --------
# REAL_W = 10.0   # meters
# REAL_L = 45.0   # meters

# # -------- HOMOGRAPHY POINTS --------
# SRC = np.float32([
#     [844, 408],     # TL
#     [1028, 394],    # TR
#     [1246, 660],    # BR
#     [960, 686]      # BL
# ])

# DST = np.float32([
#     [0, 0],
#     [REAL_W, 0],
#     [REAL_W, REAL_L],
#     [0, REAL_L]
# ])

# H, _ = cv2.findHomography(SRC, DST)

# # -------- PARAMETERS --------
# ALPHA = 0.3
# MIN_DIST_M = 0.02     # ✅ LOWERED (CRITICAL FIX)
# MIN_SPEED = 1.0       # km/h

# model = YOLO("yolov8s.pt")
# cap = cv2.VideoCapture(VIDEO_PATH)

# tracks = {}
# speeds = {}

# def inside_roi(pt, poly):
#     return cv2.pointPolygonTest(poly, pt, False) >= 0

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         break

#     t_now = time.time()

#     results = model.track(
#         frame,
#         persist=True,
#         tracker="bytetrack.yaml",
#         conf=0.35
#     )[0]

#     # Draw homography box
#     cv2.polylines(frame, [SRC.astype(int)], True, (0,0,255), 3)

#     if results.boxes.id is not None:
#         for box, cls, tid in zip(
#             results.boxes.xyxy,
#             results.boxes.cls,
#             results.boxes.id
#         ):
#             if int(cls) not in [2,3,5,7]:
#                 continue

#             tid = int(tid)
#             x1, y1, x2, y2 = map(int, box)

#             foot = (int((x1 + x2) / 2), y2)

#             if not inside_roi(foot, SRC.astype(np.int32)):
#                 continue

#             # Pixel → meter
#             world_pt = cv2.perspectiveTransform(
#                 np.array([[[foot[0], foot[1]]]], dtype=np.float32),
#                 H
#             )[0][0]

#             if tid in tracks:
#                 prev_pt, prev_t = tracks[tid]
#                 dist = np.linalg.norm(world_pt - prev_pt)
#                 dt = t_now - prev_t

#                 if dt > 0 and dist > MIN_DIST_M:
#                     speed = (dist / dt) * 3.6

#                     if speed > MIN_SPEED:
#                         speeds[tid] = (
#                             speed if tid not in speeds
#                             else ALPHA * speed + (1 - ALPHA) * speeds[tid]
#                         )

#             tracks[tid] = (world_pt, t_now)

#             # -------- DRAW BOX --------
#             cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)

#             # -------- DRAW SPEED (GUARANTEED VISIBLE) --------
#             if tid in speeds:
#                 cx = int((x1 + x2) / 2)
#                 cy = int((y1 + y2) / 2)

#                 cv2.putText(
#                     frame,
#                     f"{speeds[tid]:.1f} km/h",
#                     (cx - 40, cy),
#                     cv2.FONT_HERSHEY_SIMPLEX,
#                     0.7,
#                     (0, 255, 255),
#                     2
#                 )

#     frame = cv2.resize(frame, (960, 540))
#     cv2.imshow("Homography Speed Detection", frame)

#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()
################speed detection inside homograhic area with speed showing but still slow






# import cv2
# import time
# import numpy as np
# from ultralytics import YOLO

# # ---------------- SETTINGS ----------------
# VIDEO_PATH = "plant_vid_1.mp4"  # Update path if needed

# # Real-world dimensions (meters)
# REAL_W = 10.0
# REAL_L = 45.0

# # Homography points (pixels)
# SRC = np.float32([
#     [844, 408],  # TL
#     [1028, 394], # TR
#     [1246, 660], # BR
#     [960, 686]   # BL
# ])

# DST = np.float32([
#     [0, 0],
#     [REAL_W, 0],
#     [REAL_W, REAL_L],
#     [0, REAL_L]
# ])

# H, _ = cv2.findHomography(SRC, DST)

# # Parameters
# ALPHA = 0.3
# MIN_DIST_M = 0.02
# MIN_SPEED = 1.0  # km/h
# FRAME_SCALE = 0.5  # Scale factor for YOLO input (smaller = faster)
# DETECTION_EVERY_N_FRAMES = 2  # Run YOLO every N frames
# TRACK_MAX_AGE = 1.5  # seconds; remove tracks not seen longer than this

# # ---------------- YOLO SETUP (CPU ONLY) ----------------
# model = YOLO("yolov8n.pt")  # nano model, fastest on CPU

# # ---------------- VIDEO SETUP ----------------
# cap = cv2.VideoCapture(VIDEO_PATH)
# tracks = {}        # tid -> (world_pt, last_time)
# speeds = {}        # tid -> smoothed speed
# last_boxes = {}    # tid -> (x1, y1, x2, y2)

# SRC_POLY = SRC.astype(np.int32)
# frame_count = 0

# def inside_roi(pt, poly):
#     return cv2.pointPolygonTest(poly, pt, False) >= 0

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         break

#     t_now = time.time()

#     # ---------------- DETECTION ----------------
#     if frame_count % DETECTION_EVERY_N_FRAMES == 0:
#         small_frame = cv2.resize(frame, (0, 0), fx=FRAME_SCALE, fy=FRAME_SCALE)
#         results = model.track(
#             small_frame,
#             persist=True,
#             tracker="bytetrack.yaml",
#             conf=0.35
#         )[0]

#         if results.boxes.id is not None:
#             for box, cls, tid in zip(results.boxes.xyxy, results.boxes.cls, results.boxes.id):
#                 if int(cls) not in [2,3,5,7]:
#                     continue

#                 tid = int(tid)
#                 x1, y1, x2, y2 = map(int, box / FRAME_SCALE)
#                 foot = (int((x1 + x2)/2), y2)

#                 if not inside_roi(foot, SRC_POLY):
#                     continue

#                 world_pt = cv2.perspectiveTransform(
#                     np.array([[[foot[0], foot[1]]]], dtype=np.float32),
#                     H
#                 )[0][0]

#                 # Calculate speed
#                 if tid in tracks:
#                     prev_pt, prev_t = tracks[tid]
#                     dist = np.linalg.norm(world_pt - prev_pt)
#                     dt = t_now - prev_t
#                     if dt > 0 and dist > MIN_DIST_M:
#                         speed = (dist / dt) * 3.6
#                         if speed > MIN_SPEED:
#                             speeds[tid] = (
#                                 speed if tid not in speeds
#                                 else ALPHA * speed + (1 - ALPHA) * speeds[tid]
#                             )

#                 # Update tracks and last_boxes
#                 tracks[tid] = (world_pt, t_now)
#                 last_boxes[tid] = (x1, y1, x2, y2)

#     # ---------------- CLEANUP OLD TRACKS ----------------
#     to_delete = []
#     for tid, (_, last_time) in tracks.items():
#         if t_now - last_time > TRACK_MAX_AGE:
#             to_delete.append(tid)
#     for tid in to_delete:
#         tracks.pop(tid, None)
#         speeds.pop(tid, None)
#         last_boxes.pop(tid, None)

#     # ---------------- DRAWING ----------------
#     # Draw ROI
#     cv2.polylines(frame, [SRC_POLY], True, (0,0,255), 2)

#     # Draw all tracked objects every frame using last known boxes
#     for tid, bbox in last_boxes.items():
#         x1, y1, x2, y2 = bbox
#         cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
#         if tid in speeds:
#             cx = (x1 + x2) // 2
#             cy = (y1 + y2) // 2
#             cv2.putText(
#                 frame,
#                 f"{speeds[tid]:.1f} km/h",
#                 (cx - 40, cy),
#                 cv2.FONT_HERSHEY_SIMPLEX,
#                 0.6,
#                 (0, 255, 255),
#                 2
#             )

#     # Resize for display
#     display_frame = cv2.resize(frame, (960, 540))
#     cv2.imshow("CPU Persistent Speed Detection", display_frame)

#     frame_count += 1
#     if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
#         break

# cap.release()
# cv2.destroyAllWindows()
##############spee improved but frames shwing problem







































# import cv2
# import time
# import numpy as np
# from ultralytics import YOLO

# # ---------------- SETTINGS ----------------
# VIDEO_PATH = "C:/project/plant_vid_1.mp4"  # Update path if needed

# # Real-world dimensions (meters)
# REAL_W = 10.0
# REAL_L = 85.0

# # Homography points (pixels)
# SRC = np.float32([
#     [822, 310],  # TL
#     [948, 300], # TR
#     [1418, 872], # BR
#     [1098, 908]   # BL
# ])

# DST = np.float32([
#     [0, 0],
#     [REAL_W, 0],
#     [REAL_W, REAL_L],
#     [0, REAL_L]
# ])

# H, _ = cv2.findHomography(SRC, DST)

# # Parameters
# ALPHA = 0.3
# MIN_DIST_M = 0.02
# MIN_SPEED = 1.0  # km/h
# FRAME_SCALE = 0.5  # Scale factor for YOLO input
# DETECTION_INTERVAL = 3  # Only run YOLO every N frames
# TRACK_MAX_AGE = 1.5  # seconds; remove tracks not seen longer than this

# # ---------------- YOLO SETUP (CPU ONLY) ----------------
# model = YOLO("yolov8n.pt")  # nano model for fastest CPU inference

# # ---------------- VIDEO SETUP ----------------
# cap = cv2.VideoCapture(VIDEO_PATH)
# tracks = {}        # tid -> (world_pt, last_time)
# speeds = {}        # tid -> smoothed speed
# last_boxes = {}    # tid -> (x1, y1, x2, y2)

# SRC_POLY = SRC.astype(np.int32)
# frame_count = 0

# def inside_roi(pt, poly):
#     return cv2.pointPolygonTest(poly, pt, False) >= 0

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         break

#     t_now = time.time()

#     # ---------------- FRAME SKIPPING DETECTION ----------------
#     if frame_count % DETECTION_INTERVAL == 0:
#         small_frame = cv2.resize(frame, (0,0), fx=FRAME_SCALE, fy=FRAME_SCALE)
#         results = model.track(
#             small_frame,
#             persist=True,
#             tracker="bytetrack.yaml",
#             conf=0.35
#         )[0]

#         if results.boxes.id is not None:
#             for box, cls, tid in zip(results.boxes.xyxy, results.boxes.cls, results.boxes.id):
#                 if int(cls) not in [2,3,5,7]:
#                     continue

#                 tid = int(tid)
#                 x1, y1, x2, y2 = map(int, box / FRAME_SCALE)
#                 foot = (int((x1 + x2)/2), y2)

#                 # Only track objects inside ROI
#                 if not inside_roi(foot, SRC_POLY):
#                     continue

#                 world_pt = cv2.perspectiveTransform(
#                     np.array([[[foot[0], foot[1]]]], dtype=np.float32),
#                     H
#                 )[0][0]

#                 # Calculate speed
#                 if tid in tracks:
#                     prev_pt, prev_t = tracks[tid]
#                     dist = np.linalg.norm(world_pt - prev_pt)
#                     dt = t_now - prev_t
#                     if dt > 0 and dist > MIN_DIST_M:
#                         speed = (dist / dt) * 3.6
#                         if speed > MIN_SPEED:
#                             speeds[tid] = (
#                                 speed if tid not in speeds
#                                 else ALPHA * speed + (1 - ALPHA) * speeds[tid]
#                             )

#                 # Update tracks and last_boxes
#                 tracks[tid] = (world_pt, t_now)
#                 last_boxes[tid] = (x1, y1, x2, y2)

#     # ---------------- CLEANUP OLD TRACKS ----------------
#     to_delete = []
#     for tid, (_, last_time) in tracks.items():
#         # Remove if too old OR if foot is outside ROI
#         x1, y1, x2, y2 = last_boxes.get(tid, (0,0,0,0))
#         foot = (int((x1 + x2)/2), y2)
#         if (t_now - last_time > TRACK_MAX_AGE) or (not inside_roi(foot, SRC_POLY)):
#             to_delete.append(tid)

#     for tid in to_delete:
#         tracks.pop(tid, None)
#         speeds.pop(tid, None)
#         last_boxes.pop(tid, None)

#     # ---------------- DRAWING ----------------
#     # Draw ROI
#     cv2.polylines(frame, [SRC_POLY], True, (0,0,255), 2)

#     # Draw all tracked objects every frame
#     for tid, bbox in last_boxes.items():
#         x1, y1, x2, y2 = bbox
#         cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
#         if tid in speeds:
#             cx = (x1 + x2) // 2
#             cy = (y1 + y2) // 2
#             # cv2.putText(
#             #     frame,
#             #     f"{speeds[tid]:.1f} km/h",
#             #     (cx - 40, cy),
#             #     cv2.FONT_HERSHEY_SIMPLEX,
#             #     0.6,
#             #     (0, 255, 255),
#             #     2
#             # )
#             cv2.putText(
#                 frame, f"{speed:.1f} km/h",
#                 (cx - 10, cy),
#                 cv2.FONT_HERSHEY_SIMPLEX,
#                 0.9,      # 🔼 Bigger text
#                 (0,255,255),
#                 4
#             )        # 🔼 Thicker text


#     # Resize for display
#     display_frame = cv2.resize(frame, (1280, 940))
#     cv2.imshow("CPU Optimized Speed Detection", display_frame)

#     frame_count += 1
#     if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
#         break

# cap.release()
# cv2.destroyAllWindows()






##############################################################################
#####################FINAL CODE FOR SPEED DETECTION############################
##############################################################################







# import cv2
# import time
# import numpy as np
# import os
# from ultralytics import YOLO

# # ---------------- CCTV SETTINGS ----------------
# CCTV_URL = "rtsp://vivek:Vivek@007@172.16.13.23:554/stream1"  # 🔴 CHANGE THIS
# # Example: rtsp://admin:admin123@192.168.1.64:554/Streaming/Channels/101http:///

# SPEED_LIMIT = 20.0  # km/h
# VIOLATION_FOLDER = "violation"
# os.makedirs(VIOLATION_FOLDER, exist_ok=True)

# # ---------------- REAL WORLD DIMENSIONS ----------------
# REAL_W = 10.0
# REAL_L = 90.0

# # ---------------- HOMOGRAPHY POINTS ----------------
# SRC = np.float32([
#     [820, 360],  # TL
#     [950, 360], # TR
#     [1500, 1016], # BR
#     [1100, 1016]   # BL
# ])

# DST = np.float32([
#     [0, 0],
#     [REAL_W, 0],
#     [REAL_W, REAL_L],
#     [0, REAL_L]
# ])

# H, _ = cv2.findHomography(SRC, DST)

# # ---------------- PARAMETERS ----------------
# ALPHA = 0.3
# MIN_DIST_M = 0.02
# MIN_SPEED = 1.0
# FRAME_SCALE = 0.5
# DETECTION_INTERVAL = 3
# TRACK_MAX_AGE = 1.5

# # ---------------- YOLO SETUP ----------------
# model = YOLO("yolov8n.pt")  # fast CPU model

# # ---------------- VIDEO SETUP ----------------
# cap = cv2.VideoCapture(CCTV_URL)
# cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # reduce latency

# tracks = {}
# speeds = {}
# last_boxes = {}
# violations_done = set()
# SRC_POLY = SRC.astype(np.int32)
# frame_count = 0

# def inside_roi(pt, poly):
#     return cv2.pointPolygonTest(poly, pt, False) >= 0

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         print("⚠️ CCTV Frame not received. Reconnecting...")
#         time.sleep(1)
#         continue

#     t_now = time.time()

#     # ---------------- DETECTION ----------------
#     if frame_count % DETECTION_INTERVAL == 0:
#         small_frame = cv2.resize(frame, (0,0), fx=FRAME_SCALE, fy=FRAME_SCALE)

#         results = model.track(
#             small_frame,
#             persist=True,
#             tracker="bytetrack.yaml",
#             conf=0.35
#         )[0]

#         if results.boxes.id is not None:
#             for box, cls, tid in zip(results.boxes.xyxy, results.boxes.cls, results.boxes.id):
#                 if int(cls) not in [2,3,5,7]:  # vehicles only
#                     continue

#                 tid = int(tid)
#                 x1, y1, x2, y2 = map(int, box / FRAME_SCALE)
#                 foot = (int((x1 + x2) / 2), y2)

#                 if not inside_roi(foot, SRC_POLY):
#                     continue

#                 world_pt = cv2.perspectiveTransform(
#                     np.array([[[foot[0], foot[1]]]], dtype=np.float32), H
#                 )[0][0]

#                 if tid in tracks:
#                     prev_pt, prev_t = tracks[tid]
#                     dist = np.linalg.norm(world_pt - prev_pt)
#                     dt = t_now - prev_t
#                     if dt > 0 and dist > MIN_DIST_M:
#                         speed = (dist / dt) * 3.6
#                         if speed > MIN_SPEED:
#                             speeds[tid] = (
#                                 speed if tid not in speeds
#                                 else ALPHA * speed + (1 - ALPHA) * speeds[tid]
#                             )

#                 tracks[tid] = (world_pt, t_now)
#                 last_boxes[tid] = (x1, y1, x2, y2)

#     # ---------------- CLEANUP ----------------
#     to_delete = []
#     for tid, (_, last_time) in tracks.items():
#         x1, y1, x2, y2 = last_boxes.get(tid, (0,0,0,0))
#         foot = (int((x1 + x2)/2), y2)
#         if (t_now - last_time > TRACK_MAX_AGE) or not inside_roi(foot, SRC_POLY):
#             to_delete.append(tid)

#     for tid in to_delete:
#         tracks.pop(tid, None)
#         speeds.pop(tid, None)
#         last_boxes.pop(tid, None)
#         violations_done.discard(tid)

#     # ---------------- DRAW & VIOLATIONS ----------------
#     cv2.polylines(frame, [SRC_POLY], True, (0,0,255), 2)

#     for tid, (x1, y1, x2, y2) in last_boxes.items():
#         cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

#         if tid in speeds:
#             speed = speeds[tid]
#             cx = (x1 + x2) // 2
#             cy = max(y1 - 10, 15)

#             cv2.putText(frame, f"{speed:.1f} km/h",
#                         (cx - 40, cy),
#                         cv2.FONT_HERSHEY_SIMPLEX,
#                         0.6, (0,255,255), 2)

#             # Save violation
#             if speed > SPEED_LIMIT and tid not in violations_done:
#                 crop = frame[y1:y2, x1:x2]
#                 filename = os.path.join(VIOLATION_FOLDER, f"{int(time.time())}_tid{tid}.jpg")
#                 cv2.imwrite(filename, crop)
#                 violations_done.add(tid)

#     display = cv2.resize(frame, (960, 540))
#     cv2.imshow("CCTV Speed Detection", display)

#     frame_count += 1
#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()






####################################################################
####################################################################
#                     ALMOST FINAL
##########################################################################
#######################################################################







# import cv2
# import time
# import numpy as np
# import os
# from ultralytics import YOLO

# # ---------------- CCTV SETTINGS ----------------
# CCTV_URL = "rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"

# SPEED_LIMIT = 20.0
# VIOLATION_FOLDER = "violation"
# os.makedirs(VIOLATION_FOLDER, exist_ok=True)

# # ---------------- REAL WORLD DIMENSIONS ----------------
# REAL_W = 10.0
# REAL_L = 90.0

# # ---------------- HOMOGRAPHY POINTS ----------------
# SRC = np.float32([
#     [820, 360],
#     [950, 360],
#     [1500, 1016],
#     [1100, 1016]
# ])

# DST = np.float32([
#     [0, 0],
#     [REAL_W, 0],
#     [REAL_W, REAL_L],
#     [0, REAL_L]
# ])

# H, _ = cv2.findHomography(SRC, DST)

# # ---------------- PARAMETERS ----------------
# ALPHA = 0.15
# MIN_DIST_M = 0.10
# MIN_SPEED = 1.0
# FRAME_SCALE = 0.5
# DETECTION_INTERVAL = 1
# MAX_MISSING_FRAMES = 10

# # ---------------- YOLO SETUP ----------------
# model = YOLO("yolov8n.pt")

# # ---------------- VIDEO SETUP ----------------
# cap = cv2.VideoCapture(CCTV_URL, cv2.CAP_FFMPEG)
# cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# tracks = {}
# speeds = {}
# last_boxes = {}
# last_seen_frame = {}
# violations_done = set()
# SRC_POLY = SRC.astype(np.int32)
# frame_count = 0

# def inside_roi(pt, poly):
#     return cv2.pointPolygonTest(poly, pt, False) >= 0

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         time.sleep(0.5)
#         continue

#     t_now = time.time()

#     # ---------------- DETECTION ----------------
#     if frame_count % DETECTION_INTERVAL == 0:
#         small_frame = cv2.resize(frame, (0,0), fx=FRAME_SCALE, fy=FRAME_SCALE)

#         results = model.track(
#             small_frame,
#             persist=True,
#             tracker="bytetrack.yaml",
#             conf=0.4
#         )[0]

#         if results.boxes.id is not None:
#             for box, cls, tid in zip(results.boxes.xyxy, results.boxes.cls, results.boxes.id):
#                 if int(cls) not in [2,3,5,7]:
#                     continue

#                 tid = int(tid)
#                 x1, y1, x2, y2 = map(int, box / FRAME_SCALE)

#                 # 🔧 FOOT POINT CORRECTION
#                 h = y2 - y1
#                 foot_y = int(y2 - 0.08 * h)

#                 if int(cls) == 7:     # truck
#                     foot_y = int(y2 - 0.12 * h)
#                 elif int(cls) == 5:   # bus
#                     foot_y = int(y2 - 0.10 * h)

#                 foot = (int((x1 + x2) / 2), foot_y)

#                 if not inside_roi(foot, SRC_POLY):
#                     continue

#                 world_pt = cv2.perspectiveTransform(
#                     np.array([[[foot[0], foot[1]]]], dtype=np.float32), H
#                 )[0][0]

#                 if tid in tracks:
#                     prev_pt, prev_t = tracks[tid]
#                     dist = np.linalg.norm(world_pt - prev_pt)
#                     dt = t_now - prev_t

#                     if dt > 0 and dist > MIN_DIST_M:
#                         speed = (dist / dt) * 3.6
#                         if speed < 120:
#                             speeds[tid] = (
#                                 speed if tid not in speeds
#                                 else ALPHA * speed + (1 - ALPHA) * speeds[tid]
#                             )

#                 tracks[tid] = (world_pt, t_now)
#                 last_boxes[tid] = (x1, y1, x2, y2)
#                 last_seen_frame[tid] = frame_count

#     # ---------------- CLEANUP ----------------
#     to_delete = []
#     for tid in list(last_boxes.keys()):
#         if tid not in last_seen_frame or frame_count - last_seen_frame[tid] > MAX_MISSING_FRAMES:
#             to_delete.append(tid)

#     for tid in to_delete:
#         tracks.pop(tid, None)
#         speeds.pop(tid, None)
#         last_boxes.pop(tid, None)
#         last_seen_frame.pop(tid, None)
#         violations_done.discard(tid)

#     # ---------------- DRAW ----------------
#     cv2.polylines(frame, [SRC_POLY], True, (0,0,255), 2)

#     for tid, (x1, y1, x2, y2) in last_boxes.items():
#         cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

#         if tid in speeds:
#             speed = speeds[tid]
#             cx = (x1 + x2)//2
#             cy = max(y1 - 12, 20)

#             cv2.putText(frame, f"{speed:.1f} km/h",
#                         (cx - 50, cy),
#                         cv2.FONT_HERSHEY_SIMPLEX,
#                         0.9, (0,255,255), 3)

#             if speed > SPEED_LIMIT and tid not in violations_done:
#                 crop = frame[y1:y2, x1:x2]
#                 fname = os.path.join(VIOLATION_FOLDER, f"{int(time.time())}_tid{tid}.jpg")
#                 cv2.imwrite(fname, crop)
#                 violations_done.add(tid)

#     display = cv2.resize(frame, (1280, 720))
#     cv2.imshow("CCTV Speed Detection", display)

#     frame_count += 1
#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()




############################################################################
##############################################################################
#                         FINAL 
###############################################################
###############################################################








import cv2
import time
import numpy as np
import os
from ultralytics import YOLO

# ---------------- CCTV SETTINGS ----------------
CCTV_URL = "rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"


SPEED_LIMIT = 20.0
VIOLATION_FOLDER = "violations"
os.makedirs(VIOLATION_FOLDER, exist_ok=True)

# ---------------- REAL WORLD DIMENSIONS ----------------
REAL_W = 10.0
REAL_L = 90.0

# ---------------- HOMOGRAPHY POINTS ----------------
SRC = np.float32([
    [820, 360],
    [990, 360],
    [1500, 1016],
    [1100, 1016]
])

DST = np.float32([
    [0, 0],
    [REAL_W, 0],
    [REAL_W, REAL_L],
    [0, REAL_L]
])

H, _ = cv2.findHomography(SRC, DST)

# ---------------- PARAMETERS ----------------
ALPHA = 0.15
MIN_DIST_M = 0.10
MIN_SPEED = 1.0
FRAME_SCALE = 0.5
DETECTION_INTERVAL = 1
MAX_MISSING_FRAMES = 10

# ---------------- YOLO SETUP ----------------
model = YOLO("yolov8n.pt")

# ---------------- VIDEO SETUP ----------------
cap = cv2.VideoCapture(CCTV_URL, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

tracks = {}
speeds = {}
last_boxes = {}
last_seen_frame = {}
violations_done = set()
SRC_POLY = SRC.astype(np.int32)
frame_count = 0

def inside_roi(pt, poly):
    return cv2.pointPolygonTest(poly, pt, False) >= 0

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        time.sleep(0.5)
        continue

    t_now = time.time()

    # ---------------- DETECTION ----------------
    if frame_count % DETECTION_INTERVAL == 0:
        small_frame = cv2.resize(frame, (0,0), fx=FRAME_SCALE, fy=FRAME_SCALE)

        results = model.track(
            small_frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=0.4
        )[0]

        if results.boxes.id is not None:
            for box, cls, tid in zip(results.boxes.xyxy, results.boxes.cls, results.boxes.id):
                if int(cls) not in [2,3,5,7]:
                    continue

                tid = int(tid)
                x1, y1, x2, y2 = map(int, box / FRAME_SCALE)

                # 🔧 FOOT POINT CORRECTION
                h = y2 - y1
                foot_y = int(y2 - 0.08 * h)

                if int(cls) == 7:     # truck
                    foot_y = int(y2 - 0.12 * h)
                elif int(cls) == 5:   # bus
                    foot_y = int(y2 - 0.10 * h)

                foot = (int((x1 + x2) / 2), foot_y)

                if not inside_roi(foot, SRC_POLY):
                    continue

                world_pt = cv2.perspectiveTransform(
                    np.array([[[foot[0], foot[1]]]], dtype=np.float32), H
                )[0][0]

                if tid in tracks:
                    prev_pt, prev_t = tracks[tid]
                    dist = np.linalg.norm(world_pt - prev_pt)
                    dt = t_now - prev_t

                    if dt > 0 and dist > MIN_DIST_M:
                        speed = (dist / dt) * 3.6
                        if speed < 120:
                            speeds[tid] = (
                                speed if tid not in speeds
                                else ALPHA * speed + (1 - ALPHA) * speeds[tid]
                            )

                tracks[tid] = (world_pt, t_now)
                last_boxes[tid] = (x1, y1, x2, y2)
                last_seen_frame[tid] = frame_count

    # ---------------- CLEANUP ----------------
    to_delete = []
    for tid in list(last_boxes.keys()):
        if tid not in last_seen_frame or frame_count - last_seen_frame[tid] > MAX_MISSING_FRAMES:
            to_delete.append(tid)

    for tid in to_delete:
        tracks.pop(tid, None)
        speeds.pop(tid, None)
        last_boxes.pop(tid, None)
        last_seen_frame.pop(tid, None)
        violations_done.discard(tid)

    # ---------------- DRAW ----------------
    cv2.polylines(frame, [SRC_POLY], True, (0,0,255), 2)

    for tid, (x1, y1, x2, y2) in last_boxes.items():
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

        if tid in speeds:
            speed = speeds[tid]
            cx = (x1 + x2)//2
            cy = max(y1 - 12, 20)

            cv2.putText(frame, f"{speed:.1f} km/h",
                        (cx - 50, cy),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.9, (0,255,255), 3)

            if speed > SPEED_LIMIT and tid not in violations_done:
                crop = frame[y1:y2, x1:x2]
                fname = os.path.join(VIOLATION_FOLDER, f"{int(time.time())}_tid{tid}.jpg")
                cv2.imwrite(fname, crop)
                violations_done.add(tid)

    display = cv2.resize(frame, (1280, 720))
    cv2.imshow("CCTV Speed Detection", display)

    frame_count += 1
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()

# import cv2
# import time
# import numpy as np
# import os
# from ultralytics import YOLO

# # =================== CCTV SETTINGS ===================
# CCTV_URL = "rtsp://vivek:Vivek@007@172.16.13.23:554/stream1"
# SPEED_LIMIT = 20.0  # km/h
# VIOLATION_FOLDER = "violation"
# os.makedirs(VIOLATION_FOLDER, exist_ok=True)

# # =================== REAL WORLD DIMENSIONS ===================
# REAL_W = 10.0
# REAL_L = 90.0

# # =================== HOMOGRAPHY POINTS ===================
# SRC = np.float32([
#     [820, 360],
#     [950, 360],
#     [1500, 1016],
#     [1100, 1016]
# ])

# DST = np.float32([
#     [0, 0],
#     [REAL_W, 0],
#     [REAL_W, REAL_L],
#     [0, REAL_L]
# ])

# H, _ = cv2.findHomography(SRC, DST)
# SRC_POLY = SRC.astype(np.int32)

# # =================== PARAMETERS ===================
# ALPHA = 0.3
# MIN_DIST_M = 0.02
# MIN_SPEED = 1.0
# FRAME_SCALE = 0.5
# DETECTION_INTERVAL = 2
# TRACK_MAX_AGE = 1.2

# # =================== YOLO SETUP ===================
# model = YOLO("yolov8m.pt")  # better for trailers & containers

# # =================== VIDEO SETUP ===================
# cap = cv2.VideoCapture(CCTV_URL)
# cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# tracks = {}
# speeds = {}
# last_boxes = {}
# violations_done = set()
# frame_count = 0

# # =================== UTILS ===================

# def inside_roi(pt, poly):
#     return cv2.pointPolygonTest(poly, pt, False) >= 0

# def merge_boxes(boxes, iou_thresh=0.35):
#     merged = []
#     used = [False]*len(boxes)

#     for i in range(len(boxes)):
#         if used[i]:
#             continue
#         x1,y1,x2,y2 = boxes[i]

#         for j in range(i+1, len(boxes)):
#             if used[j]:
#                 continue
#             xa,ya,xb,yb = boxes[j]

#             inter_x1 = max(x1, xa)
#             inter_y1 = max(y1, ya)
#             inter_x2 = min(x2, xb)
#             inter_y2 = min(y2, yb)

#             if inter_x2 > inter_x1 and inter_y2 > inter_y1:
#                 used[j] = True
#                 x1 = min(x1, xa)
#                 y1 = min(y1, ya)
#                 x2 = max(x2, xb)
#                 y2 = max(y2, yb)

#         merged.append((x1,y1,x2,y2))
#         used[i] = True

#     return merged

# # =================== MAIN LOOP ===================

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         print("⚠️ Reconnecting CCTV...")
#         time.sleep(1)
#         continue

#     t_now = time.time()

#     if frame_count % DETECTION_INTERVAL == 0:
#         small_frame = cv2.resize(frame, (0,0), fx=FRAME_SCALE, fy=FRAME_SCALE)

#         results = model.track(
#             small_frame,
#             persist=True,
#             conf=0.4,
#             iou=0.5,
#             classes=[2,3,5,7]
#         )[0]

#         raw_boxes = []

#         if results.boxes is not None:
#             for box, cls in zip(results.boxes.xyxy, results.boxes.cls):
#                 if int(cls) not in [2,3,5,7]:
#                     continue
#                 x1,y1,x2,y2 = map(int, box / FRAME_SCALE)
#                 raw_boxes.append((x1,y1,x2,y2))

#         merged_boxes = merge_boxes(raw_boxes)

#         for (x1,y1,x2,y2) in merged_boxes:
#             foot = (int((x1+x2)//2), y2)

#             if not inside_roi(foot, SRC_POLY):
#                 continue

#             world_pt = cv2.perspectiveTransform(
#                 np.array([[[foot[0], foot[1]]]], dtype=np.float32), H
#             )[0][0]

#             tid = hash((x1,y1,x2,y2)) % 100000  # stable synthetic ID

#             if tid in tracks:
#                 prev_pt, prev_t = tracks[tid]
#                 dist = np.linalg.norm(world_pt - prev_pt)
#                 dt = t_now - prev_t
#                 if dt > 0 and dist > MIN_DIST_M:
#                     speed = (dist / dt) * 3.6
#                     if speed > MIN_SPEED:
#                         speeds[tid] = speed if tid not in speeds else ALPHA*speed + (1-ALPHA)*speeds[tid]

#             tracks[tid] = (world_pt, t_now)
#             last_boxes[tid] = (x1,y1,x2,y2)

#     # ================= CLEANUP =================
#     to_delete = []
#     for tid, (_, last_time) in tracks.items():
#         x1,y1,x2,y2 = last_boxes.get(tid,(0,0,0,0))
#         foot = (int((x1+x2)//2), y2)
#         if (t_now - last_time > TRACK_MAX_AGE) or not inside_roi(foot, SRC_POLY):
#             to_delete.append(tid)

#     for tid in to_delete:
#         tracks.pop(tid,None)
#         speeds.pop(tid,None)
#         last_boxes.pop(tid,None)
#         violations_done.discard(tid)

#     # ================= DRAW =================
#     cv2.polylines(frame, [SRC_POLY], True, (0,0,255), 2)

#     for tid, (x1,y1,x2,y2) in last_boxes.items():
#         cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)

#         if tid in speeds:
#             speed = speeds[tid]
#             cv2.putText(frame, f"{speed:.1f} km/h", (x1,y1-8),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,255), 2)

#             if speed > SPEED_LIMIT and tid not in violations_done:
#                 crop = frame[y1:y2, x1:x2]
#                 fname = os.path.join(VIOLATION_FOLDER, f"{int(time.time())}_tid{tid}.jpg")
#                 cv2.imwrite(fname, crop)
#                 violations_done.add(tid)

#     display = cv2.resize(frame, (1280, 720))
#     cv2.imshow("CCTV Speed Detection", display)

#     frame_count += 1
#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()
