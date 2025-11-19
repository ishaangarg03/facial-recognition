# delete_student_safe.py
import os, pickle, shutil
from datetime import datetime
import hashlib
import cv2

DATA_DIR = os.path.join("attendence system", "data")
ATT_DIR = os.path.join("attendence system", "Attendance")
FACES_FILE = os.path.join(DATA_DIR, "faces_data.pkl")
LABELS_FILE = os.path.join(DATA_DIR, "labels_per_image.pkl")
NAMES_FILE = os.path.join(DATA_DIR, "names.pkl")

def load_pickle(p):
    if os.path.exists(p):
        with open(p,"rb") as f:
            return pickle.load(f)
    return None

def backup(p):
    if os.path.exists(p):
        dest = f"{p}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2(p, dest)
        print(f"Backed up {p} -> {dest}")

def find_debug_dirs(name_lower):
    found=[]
    if not os.path.isdir(DATA_DIR): return found
    for e in os.listdir(DATA_DIR):
        full = os.path.join(DATA_DIR, e)
        if os.path.isdir(full) and e.lower().startswith(name_lower + "_"):
            found.append(full)
    return found

def main():
    print("Safe delete tool (preview mode).")
    faces = load_pickle(FACES_FILE)
    labels = load_pickle(LABELS_FILE)
    names = load_pickle(NAMES_FILE)

    if faces is None:
        print("No faces file found. Exiting.")
        return
    if labels is None:
        print("No labels_per_image.pkl found; aborting to avoid unsafe deletion.")
        return

    unique_labels = sorted(set(labels))
    print("Unique labels in dataset:", unique_labels)
    name_in = input("Enter student name to remove (case-insensitive): ").strip()
    if not name_in:
        print("No name entered. Exiting.")
        return
    name_lower = name_in.lower()

    # find matching labels (case-insensitive)
    matched = [lab for lab in unique_labels if lab.lower() == name_lower]
    if not matched:
        print("No exact case-insensitive label match found. Showing partial matches...")
        partial = [lab for lab in unique_labels if name_lower in lab.lower()]
        if not partial:
            print("No matches found. Aborting.")
            return
        print("Partial matches:", partial)
        use = input("Type exact label from above to proceed (or press Enter to abort): ").strip()
        if not use:
            print("Aborted.")
            return
        target_label = use
    else:
        target_label = matched[0]
    # preview how many images will be removed
    indices = [i for i,lab in enumerate(labels) if str(lab) == target_label]
    print(f"Preview: Will remove label '{target_label}' at {len(indices)} image(s).")
    # show debug dirs if present
    debug_dirs = find_debug_dirs(name_lower)
    if debug_dirs:
        print("Found debug folders:", debug_dirs)

    confirm = input("Type YES or Y to confirm deletion (case-insensitive): ").strip().lower()
    if confirm not in ("y", "yes"):
        print("Aborted by user. No changes made.")
        return

    # backups
    print("Creating backups...")
    backup(FACES_FILE); backup(LABELS_FILE); backup(NAMES_FILE)

    # perform deletion
    new_faces = []
    new_labels = []
    removed = 0
    import numpy as np
    for face, lab in zip(faces, labels):
        if str(lab) == target_label:
            removed += 1
        else:
            new_faces.append(face)
            new_labels.append(lab)
    # save
    with open(FACES_FILE, "wb") as f:
        pickle.dump(new_faces, f)
    with open(LABELS_FILE, "wb") as f:
        pickle.dump(new_labels, f)

    # update names.pkl
    if isinstance(names, list):
        names2 = [n for n in names if n != target_label]
        with open(NAMES_FILE, "wb") as f:
            pickle.dump(names2, f)

    # optional: remove debug folders
    if debug_dirs:
        rem = input("Remove debug folders found? type YES to delete (case-insensitive): ").strip().lower()
        if rem in ("y", "yes"):
            for d in debug_dirs:
                shutil.rmtree(d, ignore_errors=True)
                print("Deleted", d)

    # optional: remove from attendance CSVs
    rematt = input("Remove name from attendance CSVs? type YES to remove: ").strip().lower()
    if rematt in ("y","yes"):
        import pandas as pd
        for fn in os.listdir(ATT_DIR) if os.path.isdir(ATT_DIR) else []:
            if fn.lower().endswith(".csv"):
                p = os.path.join(ATT_DIR, fn)
                df = pd.read_csv(p)
                if "Name" in df.columns:
                    before = len(df)
                    df = df[df["Name"].astype(str) != target_label]
                    after = len(df)
                    if after != before:
                        df.to_csv(p, index=False)
                        print(f"Removed {before-after} rows from {p}")

    print(f"Done. Removed {removed} images/labels for '{target_label}'.")
    print("If anything looks wrong, restore from backups with the .backup.* files created.")

if __name__ == "__main__":
    main()
