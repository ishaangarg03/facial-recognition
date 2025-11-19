```markdown
# Facial Recognition Attendance System

A lightweight facial-recognition based attendance system built with OpenCV, scikit-learn (KNN), and Streamlit for a simple dashboard.  
This repo contains scripts to collect face data, train a lightweight recognizer in-memory, mark attendance via a GUI, and manage dataset entries.

---

## Features
- Collect face images for multiple users via webcam.
- Train a KNN classifier on collected faces.
- Real-time recognition and attendance marking (press `o` to register).
- Attendance stored as daily CSV files (`attendence system/Attendance/Attendance_YYYY-MM-DD.csv`).
- Streamlit dashboard to view attendance.
- Utilities to rebuild dataset, delete a student's data safely, and inspect saved face data.
- Windows TTS support (SAPI) to announce attendance when marked.

---

## Repository structure (important files)
```

.
├─ app.py                        # Streamlit dashboard (attendance viewer)
├─ collecting_data.py            # Collect face images (creates faces_data.pkl and debug images)
├─ collecting_data_labelled.py   # Alternate collector that writes labels_per_image.pkl
├─ check_face_data.py            # Inspect saved faces_data.pkl and names
├─ recognition.py                # Real-time recognition script (uses labels_per_image.pkl)
├─ test.py                       # Attendance GUI — press 'o' to mark attendance (speaks on Windows)
├─ delete_student.py             # Delete a student's face/label data (safe tool)
├─ delete_student_safe.py        # Safer preview-mode delete tool
├─ rebuild_dataset_from_debug.py # Rebuild labels_per_image.pkl from debug image folders
├─ requirements.txt
└─ attendence system/
├─ data/
│  ├─ haarcascade_frontalface_default.xml
│  ├─ faces_data.pkl
│  ├─ labels_per_image.pkl
│  └─ <Name_timestamp>/ (debug images)
└─ Attendance/
└─ Attendance_YYYY-MM-DD.csv

````

> **Note:** The project folder is intentionally named `attendence system` (spelling matters). Keep that name or update every script accordingly.

---

## Quickstart (Windows)

1. Create & activate virtual environment:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1    # PowerShell
````

2. Install dependencies:

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

3. Put the Haar cascade file here:

```
attendence system/data/haarcascade_frontalface_default.xml
```

Download from OpenCV if missing.

4. Collect faces (for each person):

```powershell
python collecting_data.py
# or for labelled collector
python collecting_data_labelled.py
```

Follow on-screen prompts and look at the camera. Script will save `faces_data.pkl` and debug images. For the labelled collector you will also get `labels_per_image.pkl`.

5. Verify dataset:

```powershell
python check_face_data.py
```

6. Run recognition (test):

```powershell
python recognition.py
```

7. Run attendance GUI & mark attendance:

```powershell
python test.py
# When a name is detected, press: o  (lowercase letter o)
# Press q to quit
```

8. View dashboard:

```powershell
streamlit run app.py
```

---

## Important notes & tips

* **Do not commit raw face images or large `.pkl` files** to GitHub. Use `.gitignore` to exclude `attendence system/data/*.pkl` and debug folders. If you must store large files, consider Git LFS or external storage.
* **Windows-only TTS:** `test.py` uses `win32com.client.Dispatch("SAPI.SpVoice")`. On macOS/Linux comment this out or use `pyttsx3`.
* **Paths are case-sensitive on Linux/macOS**; keep exact names.
* If you change folder names, update paths in scripts (prefer `os.path.join`).

---

## Troubleshooting

* `Cascade not loaded` — ensure `haarcascade_frontalface_default.xml` is present and `facedetect.empty()` is False.
* `Mismatch: faces != labels` — run `rebuild_dataset_from_debug.py` or re-collect using the labelled collector to create aligned `labels_per_image.pkl`.
* Camera not opening — try `cv2.VideoCapture(1)` or close other apps using the camera.
* If OpenCV window is blank on headless server, use a desktop environment / VNC.

---

## Managing dataset

* **Delete a student:** `python delete_student_safe.py` (preview mode) or `python delete_student.py` (original).
* **Rebuild labels:** `python rebuild_dataset_from_debug.py` (uses per-person debug folders).
* **Add new features:** See TODOs in code comments (model saving, better classifier, preventing duplicates across days, add roll numbers, etc).

---

## Git & GitHub

* Add an appropriate `.gitignore` and **do not** push `attendence system/data/*.pkl` or raw images.
* Use SSH or a Personal Access Token (PAT) for HTTPS pushes.

---

## License

Choose a license (e.g., MIT). Add `LICENSE` to the repo if you want this project open-source.

---

## Contact

Created by Ishaan (you). For help, open an issue or message me.

````

---

## 2) Command: create README.md file (PowerShell)
Run this from your project root (`D:\facial_recognition\Facial_Recognition_Attendance_System`):

```powershell
# This writes the README content to README.md using a here-string (PowerShell)
@'
# Facial Recognition Attendance System

A lightweight facial-recognition based attendance system built with OpenCV, scikit-learn (KNN), and Streamlit for a simple dashboard.  
This repo contains scripts to collect face data, train a lightweight recognizer in-memory, mark attendance via a GUI, and manage dataset entries.

---

## Features
- Collect face images for multiple users via webcam.
- Train a KNN classifier on collected faces.
- Real-time recognition and attendance marking (press `o` to register).
- Attendance stored as daily CSV files (`attendence system/Attendance/Attendance_YYYY-MM-DD.csv`).
- Streamlit dashboard to view attendance.
- Utilities to rebuild dataset, delete a student's data safely, and inspect saved face data.
- Windows TTS support (SAPI) to announce attendance when marked.

---

## Repository structure (important files)
````

.
├─ app.py                        # Streamlit dashboard (attendance viewer)
├─ collecting_data.py            # Collect face images (creates faces_data.pkl and debug images)
├─ collecting_data_labelled.py   # Alternate collector that writes labels_per_image.pkl
├─ check_face_data.py            # Inspect saved faces_data.pkl and names
├─ recognition.py                # Real-time recognition script (uses labels_per_image.pkl)
├─ test.py                       # Attendance GUI — press 'o' to mark attendance (speaks on Windows)
├─ delete_student.py             # Delete a student's face/label data (safe tool)
├─ delete_student_safe.py        # Safer preview-mode delete tool
├─ rebuild_dataset_from_debug.py # Rebuild labels_per_image.pkl from debug image folders
├─ requirements.txt
└─ attendence system/
├─ data/
│  ├─ haarcascade_frontalface_default.xml
│  ├─ faces_data.pkl
│  ├─ labels_per_image.pkl
│  └─ <Name_timestamp>/ (debug images)
└─ Attendance/
└─ Attendance_YYYY-MM-DD.csv

````

> **Note:** The project folder is intentionally named `attendence system` (spelling matters). Keep that name or update every script accordingly.

---

## Quickstart (Windows)

1. Create & activate virtual environment:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1    # PowerShell
````

2. Install dependencies:

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

3. Put the Haar cascade file here:

```
attendence system/data/haarcascade_frontalface_default.xml
```

Download from OpenCV if missing.

4. Collect faces (for each person):

```powershell
python collecting_data.py
# or for labelled collector
python collecting_data_labelled.py
```

Follow on-screen prompts and look at the camera. Script will save `faces_data.pkl` and debug images. For the labelled collector you will also get `labels_per_image.pkl`.

5. Verify dataset:

```powershell
python check_face_data.py
```

6. Run recognition (test):

```powershell
python recognition.py
```

7. Run attendance GUI & mark attendance:

```powershell
python test.py
# When a name is detected, press: o  (lowercase letter o)
# Press q to quit
```

8. View dashboard:

```powershell
streamlit run app.py
```

---

## Important notes & tips

* **Do not commit raw face images or large `.pkl` files** to GitHub. Use `.gitignore` to exclude `attendence system/data/*.pkl` and debug folders. If you must store large files, consider Git LFS or external storage.
* **Windows-only TTS:** `test.py` uses `win32com.client.Dispatch("SAPI.SpVoice")`. On macOS/Linux comment this out or use `pyttsx3`.
* **Paths are case-sensitive on Linux/macOS**; keep exact names.
* If you change folder names, update paths in scripts (prefer `os.path.join`).

---

## Troubleshooting

* `Cascade not loaded` — ensure `haarcascade_frontalface_default.xml` is present and `facedetect.empty()` is False.
* `Mismatch: faces != labels` — run `rebuild_dataset_from_debug.py` or re-collect using the labelled collector to create aligned `labels_per_image.pkl`.
* Camera not opening — try `cv2.VideoCapture(1)` or close other apps using the camera.
* If OpenCV window is blank on headless server, use a desktop environment / VNC.

---

## Managing dataset

* **Delete a student:** `python delete_student_safe.py` (preview mode) or `python delete_student.py` (original).
* **Rebuild labels:** `python rebuild_dataset_from_debug.py` (uses per-person debug folders).
* **Add new features:** See TODOs in code comments (model saving, better classifier, preventing duplicates across days, add roll numbers, etc).

---

## Git & GitHub

* Add an appropriate `.gitignore` and **do not** push `attendence system/data/*.pkl` or raw images.
* Use SSH or a Personal Access Token (PAT) for HTTPS pushes.

---

## License

Choose a license (e.g., MIT). Add `LICENSE` to the repo if you want this project open-source.

---

## Contact

Created by Ishaan (you). For help, open an issue or message me.
'@ | Out-File -Encoding UTF8 README.md

````

---

## 3) Git commands: add, commit, push
After creating the README file, run these commands in PowerShell from your project root.

1. Check remote and current branch:
```powershell
git remote -v
git branch --show-current
````

2. If `origin` is present and points to your GitHub repo, set correct URL (run only if needed):

```powershell
git remote set-url origin https://github.com/ishaangarg03/facial-recognition.git
```

(or use your SSH URL: `git@github.com:ishaangarg03/facial-recognition.git`)

3. Stage & commit README:

```powershell
git add README.md
git commit -m "Add project README"
```

4. Push to your main branch (adjust branch name if not `main`):

```powershell
# if your branch is 'main'
git push -u origin main

# if your branch is 'master'
# git push -u origin master
```

If Git prompts for credentials and you are using HTTPS, use a GitHub Personal Access Token (PAT) as the password. Alternatively set up SSH keys and use the SSH URL.

---

## 4) If push fails because branch doesn't exist on remote

If remote is empty or no `main` branch exists yet, run:

```powershell
git branch -M main
git push -u origin main
```

---

## 5) Next suggestions (optional but recommended)

* Add `.gitignore` before committing large data so you never accidentally push `attendence system/data/*.pkl`.
* Commit in small chunks with meaningful messages.
* Create a `LICENSE` (MIT recommended) and add a short `CONTRIBUTING.md` if you plan to share code.

---

If you want, I can:

* generate the recommended `.gitignore` and `LICENSE` and show the exact commands to add & commit them, or
* run through these commands interactively with exact outputs you get (paste outputs here and I’ll respond), or
* produce a trimmed README variant if you want a shorter one.

Tell me which of those you want next — or just run the commands above and paste any git output if something errors.
