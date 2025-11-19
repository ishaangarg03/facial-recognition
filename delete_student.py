# delete_student.py
"""
Safe deletion tool for a student's face+label data.

What it does:
 - Creates backups of faces_data.pkl, labels_per_image.pkl, names.pkl (if present)
 - Removes entries in faces_data.pkl and labels_per_image.pkl that match the given student name
 - Removes per-person debug folders named "<name>_<timestamp>" inside attendence system/data
 - Optionally removes that student's rows from attendance CSVs in attendence system/Attendance
 - Writes updated pickle files and prints a summary

Usage:
    python delete_student.py
"""
import os
import pickle
import shutil
import time
from datetime import datetime

DATA_DIR = os.path.join("attendence system", "data")
ATT_DIR = os.path.join("attendence system", "Attendance")
FACES_FILE = os.path.join(DATA_DIR, "faces_data.pkl")
LABELS_FILE = os.path.join(DATA_DIR, "labels_per_image.pkl")
NAMES_FILE = os.path.join(DATA_DIR, "names.pkl")

def backup_file(path):
    if os.path.exists(path):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = f"{path}.backup.{ts}"
        shutil.copy2(path, dest)
        print(f"Backed up: {path} -> {dest}")
        return dest
    return None

def load_pickle(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return pickle.load(f)
    return None

def save_pickle(path, obj):
    with open(path, "wb") as f:
        pickle.dump(obj, f)

def find_debug_folders(name):
    """Find debug directories like 'Name_<timestamp>' inside DATA_DIR."""
    if not os.path.isdir(DATA_DIR):
        return []
    found = []
    for entry in os.listdir(DATA_DIR):
        full = os.path.join(DATA_DIR, entry)
        if os.path.isdir(full) and entry.startswith(name + "_"):
            found.append(full)
    return found

def remove_attendance_records(name):
    """Remove rows matching name from all attendance CSVs."""
    import pandas as pd
    removed_files = []
    if not os.path.isdir(ATT_DIR):
        return removed_files
    for fname in os.listdir(ATT_DIR):
        if not fname.lower().endswith(".csv"):
            continue
        p = os.path.join(ATT_DIR, fname)
        try:
            df = pd.read_csv(p)
        except Exception as e:
            print(f"Warning: cannot read {p}: {e}")
            continue
        if "Name" not in df.columns:
            continue
        before = len(df)
        df2 = df[df["Name"].astype(str) != name]
        after = len(df2)
        if after != before:
            df2.to_csv(p, index=False)
            removed_files.append((p, before - after))
    return removed_files

def main():
    print("=== Delete student face/label data tool ===")
    student = input("Enter the EXACT student name to delete (case-sensitive): ").strip()
    if not student:
        print("No name entered. Exiting.")
        return

    if not os.path.exists(FACES_FILE):
        print(f"Error: faces file not found at {FACES_FILE}. Nothing to do.")
        return

    faces = load_pickle(FACES_FILE)
    labels = load_pickle(LABELS_FILE)   # preferred
    names = load_pickle(NAMES_FILE)

    # Show high-level info
    print()
    print("Current dataset summary:")
    print(" - faces file exists:", os.path.exists(FACES_FILE), "  (count: {})".format(len(faces) if faces is not None else 0))
    print(" - labels_per_image file exists:", os.path.exists(LABELS_FILE))
    if labels is not None:
        print("    -> labels count:", len(labels))
    print(" - names.pkl exists:", os.path.exists(NAMES_FILE))
    if names is not None:
        print("    -> names list:", names)

    # Ask the user to confirm action
    print()
    confirm = input(f"Are you sure you want to DELETE data for '{student}'? Type YES to confirm: ")
    if confirm != "YES":
        print("Aborted by user. No changes made.")
        return

    # Backup files
    print("\nCreating backups...")
    b1 = backup_file(FACES_FILE)
    b2 = backup_file(LABELS_FILE) if os.path.exists(LABELS_FILE) else None
    b3 = backup_file(NAMES_FILE) if os.path.exists(NAMES_FILE) else None

    # If labels_per_image exists: align-by-index removal
    if labels is not None and len(labels) == len(faces):
        print("\nRemoving entries where label == student in labels_per_image.pkl ...")
        new_faces = []
        new_labels = []
        removed_count = 0
        for face_img, lab in zip(faces, labels):
            if str(lab) == student:
                removed_count += 1
            else:
                new_faces.append(face_img)
                new_labels.append(lab)
        save_pickle(FACES_FILE, new_faces)
        save_pickle(LABELS_FILE, new_labels)
        print(f"Removed {removed_count} face(s) and labels for '{student}'.")
    else:
        # Fallback: If labels_per_image is missing or mismatch: try per-person debug folders & names.pkl
        print("\nlabels_per_image.pkl not usable or mismatch. Using fallback strategy.")
        # First try to rebuild by skipping names in names.pkl if names align with groups
        removed_count = 0
        # If names exists and likely contains unique persons, try to remove all faces that were saved under that person by inspecting debug folders
        debug_dirs = find_debug_folders(student)
        if debug_dirs:
            print(f"Found debug folders for {student}:")
            for d in debug_dirs:
                print("  -", d)
        else:
            print("No per-person debug folders found for that exact name.")

        # Try to remove by checking labels if present but shorter than faces:
        if labels is not None and len(labels) != len(faces):
            # This case likely means labels store per-person entries. We'll attempt to expand labels:
            print("labels_per_image exists but length mismatch. Attempting to map by groups (best-effort).")
            # Best-effort: if names exists use names order and assume group counts equal splits -- fragile; inform user
            if names:
                # Try to infer groups by counting debug folder images if present
                total_faces = len(faces)
                print("names list:", names)
                # naive split: can't reliably map -> abort destructive action
                print("Cannot safely map labels to faces automatically. Aborting destructive removal.")
                print("Recommended: run the rebuild script to create labels_per_image.pkl or use the GUI to re-collect.")
                return
            else:
                print("No reliable labels available. Aborting.")
                return
        else:
            # If labels is None but debug folders exist we will filter faces by checking saved debug images filenames
            if debug_dirs:
                # build set of debug images (resized) to compare by file content hash -> more robust
                import cv2, hashlib
                debug_hashes = set()
                for dd in debug_dirs:
                    for fname in os.listdir(dd):
                        if fname.lower().endswith((".png", ".jpg", ".jpeg")):
                            p = os.path.join(dd, fname)
                            img = cv2.imread(p)
                            if img is None:
                                continue
                            img = cv2.resize(img, (50,50))
                            # compute a quick hash from bytes
                            h = hashlib.md5(img.tobytes()).hexdigest()
                            debug_hashes.add(h)
                # now filter faces by matching hashes
                new_faces = []
                removed_count = 0
                import numpy as np
                for face in faces:
                    # face might be numpy array, ensure resized 50x50
                    try:
                        arr = face
                        if hasattr(arr, "shape"):
                            if arr.shape[:2] != (50,50):
                                arr = cv2.resize(arr, (50,50))
                        else:
                            arr = np.array(arr).reshape(50,50,3)
                    except Exception:
                        arr = cv2.resize(face, (50,50))
                    h = hashlib.md5(arr.tobytes()).hexdigest()
                    if h in debug_hashes:
                        removed_count += 1
                    else:
                        new_faces.append(face)
                save_pickle(FACES_FILE, new_faces)
                print(f"Removed {removed_count} face images matching debug images for '{student}'.")
            else:
                print("No labels file and no debug folders found. Nothing done.")
                return

    # Update names.pkl to remove the student (if present)
    if os.path.exists(NAMES_FILE):
        try:
            names_list = load_pickle(NAMES_FILE)
            if isinstance(names_list, list) and student in names_list:
                names_list = [n for n in names_list if n != student]
                save_pickle(NAMES_FILE, names_list)
                print(f"Removed '{student}' from names.pkl")
        except Exception as e:
            print("Warning: failed to update names.pkl:", e)

    # Optionally remove debug folders
    debug_dirs = find_debug_folders(student)
    if debug_dirs:
        remove = input(f"Remove debug folder(s) for '{student}'? Type YES to remove: ")
        if remove == "YES":
            for d in debug_dirs:
                try:
                    shutil.rmtree(d)
                    print("Deleted folder:", d)
                except Exception as e:
                    print("Failed to remove folder:", d, e)
        else:
            print("Skipped deleting debug folder(s).")

    # Optionally remove attendance CSV rows
    if os.path.isdir(ATT_DIR):
        remove_att = input(f"Do you want to remove '{student}' from attendance CSV files? Type YES to remove: ")
        if remove_att == "YES":
            removed_files = remove_attendance_records(student)
            if removed_files:
                for p, count in removed_files:
                    print(f"Removed {count} rows from {p}")
            else:
                print("No attendance rows removed (none found).")
        else:
            print("Skipped attendance CSV modification.")

    print("\nDONE. Please re-run recognition.py or test.py to rebuild/refresh model.")
    print("If something looks wrong, restore from backups created earlier.")

if __name__ == "__main__":
    main()
