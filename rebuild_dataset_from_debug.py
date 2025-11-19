# rebuild_dataset_from_debug.py
import os
import pickle
import cv2
import numpy as np

DATA_DIR = os.path.join("attendence system", "data")
faces_file = os.path.join(DATA_DIR, "faces_data.pkl")
labels_file = os.path.join(DATA_DIR, "labels_per_image.pkl")  # new
names_file = os.path.join(DATA_DIR, "names.pkl")

# find debug folders: pattern NAME_timestamp
entries = os.listdir(DATA_DIR)
person_dirs = [e for e in entries if os.path.isdir(os.path.join(DATA_DIR, e)) and "_" in e]

if not person_dirs:
    print("No per-person debug folders found in", DATA_DIR)
    print("Folders look like: <Name>_<timestamp>. If you don't have them, use Option B.")
    exit(1)

faces = []
labels = []
names_list = []  # will store unique names in order found

for d in sorted(person_dirs):  # sort for determinism
    full = os.path.join(DATA_DIR, d)
    # extract name (before last underscore)
    name = "_".join(d.split("_")[:-1])
    names_list.append(name)
    # gather images inside folder
    imgs = sorted([f for f in os.listdir(full) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
    print(f"Found {len(imgs)} images for {name}")
    for imgname in imgs:
        imgpath = os.path.join(full, imgname)
        img = cv2.imread(imgpath)
        if img is None:
            print("Warning: failed to read", imgpath)
            continue
        # Ensure consistent size 50x50 (same as training)
        img_r = cv2.resize(img, (50, 50))
        faces.append(img_r)
        labels.append(name)

# Save rebuilt files
os.makedirs(DATA_DIR, exist_ok=True)
with open(faces_file, "wb") as f:
    pickle.dump(faces, f)
with open(labels_file, "wb") as f:
    pickle.dump(labels, f)
with open(names_file, "wb") as f:
    # keep names.pkl for compatibility (unique names)
    pickle.dump(names_list, f)

print("Rebuilt dataset:")
print(" faces:", len(faces))
print(" labels:", len(labels))
print(" unique names:", names_list)
print("Saved faces to", faces_file)
print("Saved labels to", labels_file)
print("Updated names.pkl to unique names list.")
