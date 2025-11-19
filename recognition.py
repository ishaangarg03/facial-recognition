import cv2
import numpy as np
import pickle
from sklearn.neighbors import KNeighborsClassifier
import os

# Paths
DATA_DIR = os.path.join("attendence system", "data")
faces_file = os.path.join(DATA_DIR, "faces_data.pkl")
labels_file = os.path.join(DATA_DIR, "labels_per_image.pkl")  # new file

with open(faces_file, "rb") as f:
    faces_all = pickle.load(f)

with open(labels_file, "rb") as f:
    labels_all = pickle.load(f)

if len(faces_all) == 0:
    print("No faces found. Run collecting_data.py or rebuild script.")
    exit()

if len(faces_all) != len(labels_all):
    print("Still mismatch:", len(faces_all), len(labels_all))
    exit()

faces = np.array([face.reshape(-1) for face in faces_all])
labels = np.array(labels_all)
# ... rest unchanged


# Train model
model = KNeighborsClassifier(n_neighbors=3)
model.fit(faces, labels)

# Load Haar cascade
cascade = cv2.CascadeClassifier(os.path.join(DATA_DIR, "haarcascade_frontalface_default.xml"))
if cascade.empty():
    print("ERROR: Haar cascade not loaded")
    exit()

# Start webcam
cap = cv2.VideoCapture(0)

print("Recognition started. Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces_detected = cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces_detected:
        face_img = frame[y:y+h, x:x+w]
        face_resized = cv2.resize(face_img, (50, 50)).reshape(1, -1)

        pred = model.predict(face_resized)[0]

        cv2.putText(frame, pred, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (255, 255, 0), 2)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)

    cv2.imshow("Face Recognition", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
