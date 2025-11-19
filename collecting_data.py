# collecting_data.py
import cv2
import os
import pickle
import numpy as np
import time

# CONFIG
DATA_DIR = os.path.join("attendence system", "data")
ATT_DIR = os.path.join("attendence system", "Attendance")
CASCADE_FN = "haarcascade_frontalface_default.xml"
CASCADE_PATH = os.path.join(DATA_DIR, CASCADE_FN)
TARGET_IMAGES_PER_PERSON = 50
SAVE_DEBUG_IMAGES = True  # also save as individual image files to debug

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(ATT_DIR, exist_ok=True)

# Load cascade
facedetect = cv2.CascadeClassifier(CASCADE_PATH)
if facedetect.empty():
    print("ERROR: Haar cascade failed to load from:", CASCADE_PATH)
    print("Make sure the file exists and the path is exact.")
    raise SystemExit(1)

# Load previous dataset if exists
faces_file = os.path.join(DATA_DIR, "faces_data.pkl")
names_file = os.path.join(DATA_DIR, "names.pkl")

if os.path.exists(faces_file):
    with open(faces_file, "rb") as f:
        faces_all = pickle.load(f)
    if not isinstance(faces_all, list):
        faces_all = list(faces_all)
else:
    faces_all = []

if os.path.exists(names_file):
    with open(names_file, "rb") as f:
        names_all = pickle.load(f)
    if not isinstance(names_all, list):
        names_all = list(names_all)
else:
    names_all = []

# Input
person_name = input("ENTER YOUR NAME (no spaces recommended): ").strip()
if person_name == "":
    print("Name empty. Exiting.")
    raise SystemExit(1)

# Start camera
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Can't open camera. Try changing index (0 -> 1).")
    raise SystemExit(1)

collected = 0
timestamp = int(time.time())
person_dir = os.path.join(DATA_DIR, f"{person_name}_{timestamp}")
os.makedirs(person_dir, exist_ok=True)

print("Starting capture. Look at the camera. Press 'q' to quit early.")
print(f"Target images: {TARGET_IMAGES_PER_PERSON}")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to read frame from camera.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # detect faces (adjust scaleFactor, minNeighbors, minSize if no detections)
    faces = facedetect.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))

    # debug print (uncomment to see detection counts in console)
    # print("Detected faces:", len(faces))

    for (x, y, w, h) in faces:
        # slightly expand box
        pad = 10
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(frame.shape[1], x + w + pad)
        y2 = min(frame.shape[0], y + h + pad)

        face_img = frame[y1:y2, x1:x2]
        if face_img.size == 0:
            continue

        # resize to consistent size
        face_resized = cv2.resize(face_img, (50, 50))
        faces_all.append(face_resized)  # store as color images (50,50,3)

        # save debug image
        if SAVE_DEBUG_IMAGES:
            fname = os.path.join(person_dir, f"{person_name}_{collected:03d}.png")
            cv2.imwrite(fname, face_resized)

        collected += 1

        # draw rectangle and count on frame
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{person_name} {collected}/{TARGET_IMAGES_PER_PERSON}",
                    (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

        # break if reached target
        if collected >= TARGET_IMAGES_PER_PERSON:
            break

    # show instruction & frame
    cv2.putText(frame, "Press 'q' to quit early.", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
    cv2.imshow("Collecting Faces", frame)

    # short wait to process key and GUI events
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        print("Quitting by user.")
        break
    if collected >= TARGET_IMAGES_PER_PERSON:
        print("Collected required images.")
        break

# release
cap.release()
cv2.destroyAllWindows()

# Save names and faces
names_all.append(person_name)
with open(names_file, "wb") as f:
    pickle.dump(names_all, f)
with open(faces_file, "wb") as f:
    pickle.dump(faces_all, f)

print(f"Done. Collected {collected} images for {person_name}.")
print("Saved debug images to:", person_dir)
print("Total faces in dataset:", len(faces_all))
