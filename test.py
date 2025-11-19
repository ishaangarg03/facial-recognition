import cv2
import numpy as np
import pickle
import os
import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from datetime import datetime
import win32com.client

def speak(text):
    speaker = win32com.client.Dispatch("SAPI.SpVoice")
    speaker.Speak(text)


# Paths
DATA_DIR = os.path.join("attendence system", "data")
ATT_DIR = os.path.join("attendence system", "Attendance")

os.makedirs(ATT_DIR, exist_ok=True)

faces_file = os.path.join(DATA_DIR, "faces_data.pkl")
labels_file = os.path.join(DATA_DIR, "labels_per_image.pkl")
cascade_path = os.path.join(DATA_DIR, "haarcascade_frontalface_default.xml")

# Load Data
with open(faces_file, "rb") as f:
    faces_all = pickle.load(f)

with open(labels_file, "rb") as f:
    labels_all = pickle.load(f)

# Validation
if len(faces_all) != len(labels_all):
    print("Mismatch between faces and labels!")
    print("Faces:", len(faces_all))
    print("Labels:", len(labels_all))
    exit()

faces = np.array([face.reshape(-1) for face in faces_all])
labels = np.array(labels_all)

# Train Classifier
model = KNeighborsClassifier(n_neighbors=3)
model.fit(faces, labels)

# Load Cascade
cascade = cv2.CascadeClassifier(cascade_path)
if cascade.empty():
    print("Cascade file load error.")
    exit()

# Attendance file
today = datetime.now().strftime("%Y-%m-%d")
attendance_file = os.path.join(ATT_DIR, f"Attendance_{today}.csv")

if os.path.isfile(attendance_file):
    df = pd.read_csv(attendance_file)
else:
    df = pd.DataFrame(columns=["Name", "Time"])

# Background
background = cv2.imread("background.png")
if background is None:
    print("Error: background.png not found in project folder.")
    exit()

# Camera
cap = cv2.VideoCapture(0)

print("Attendance system running...")
print("Press 'o' to mark attendance.")
print("Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    small_frame = cv2.resize(frame, (640, 480))  # show webcam inside background
    background[100:580, 80:720] = small_frame

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces_detected = cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces_detected:
        face_img = frame[y:y+h, x:x+w]
        face_resized = cv2.resize(face_img, (50, 50)).reshape(1, -1)

        name = model.predict(face_resized)[0]

        cv2.rectangle(background, (x+80, y+100), (x+w+80, y+h+100), (0, 255, 0), 2)
        cv2.putText(background, name, (x+80, y+90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

        detected_name = name

    cv2.imshow("Attendance System", background)

    key = cv2.waitKey(1) & 0xFF

    # Mark attendance
    if key == ord('o'):
        if 'detected_name' in locals():

            if detected_name not in df["Name"].values:
                now = datetime.now().strftime("%H:%M:%S")
                df = df._append({"Name": detected_name, "Time": now}, ignore_index=True)
                df.to_csv(attendance_file, index=False)

                message = f"Attendance taken for {detected_name}"
                print(message)
                speak(message)

            else:
                message = f"{detected_name} is already marked present"
                print(message)
                speak(message)

    else:
        print("No face detected to mark attendance.")
        speak("No face detected to mark attendance")


    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
