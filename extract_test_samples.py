import os
import pandas as pd

# =========================
# PATHS
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(BASE_DIR, "dataset", "ransomware_dataset.csv")  # update if your dataset name differs
OUTPUT_DIR = os.path.join(BASE_DIR, "suspicious_files")

BENIGN_OUTPUT = os.path.join(OUTPUT_DIR, "benign_test.csv")
RANSOMWARE_OUTPUT = os.path.join(OUTPUT_DIR, "ransomware_test.csv")

# =========================
# CREATE OUTPUT FOLDER
# =========================
os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# LOAD DATASET
# =========================
print("[STEP 1] Loading dataset...")
df = pd.read_csv(DATASET_PATH)
print("[INFO] Dataset loaded successfully.")

# =========================
# IDENTIFY TARGET COLUMN
# =========================
target_col = None
possible_targets = ["Benign", "label", "Label", "Class", "class", "Target", "target"]

for col in possible_targets:
    if col in df.columns:
        target_col = col
        break

if target_col is None:
    raise ValueError("Target column not found. Please check your dataset.")

print(f"[INFO] Using target column: {target_col}")

# =========================
# DROP NON-FEATURE COLUMNS
# =========================
drop_cols = []
for col in ["FileName", "md5Hash", target_col]:
    if col in df.columns:
        drop_cols.append(col)

feature_cols = [col for col in df.columns if col not in drop_cols]

print(f"[INFO] Feature columns count: {len(feature_cols)}")
print(f"[INFO] Feature columns: {feature_cols}")

# =========================
# EXTRACT ONE BENIGN SAMPLE
# =========================
# Assumption: Benign = 1 means SAFE
benign_rows = df[df[target_col] == 1]

if benign_rows.empty:
    raise ValueError("No benign rows found with label 1. Please check label encoding.")

benign_sample = benign_rows.iloc[[0]][feature_cols]
benign_sample.to_csv(BENIGN_OUTPUT, index=False)

print(f"[INFO] Benign sample saved at: {BENIGN_OUTPUT}")

# =========================
# EXTRACT ONE RANSOMWARE SAMPLE
# =========================
# Assumption: Benign = 0 means MALICIOUS / RANSOMWARE
ransomware_rows = df[df[target_col] == 0]

if ransomware_rows.empty:
    raise ValueError("No ransomware rows found with label 0. Please check label encoding.")

ransomware_sample = ransomware_rows.iloc[[0]][feature_cols]
ransomware_sample.to_csv(RANSOMWARE_OUTPUT, index=False)

print(f"[INFO] Ransomware sample saved at: {RANSOMWARE_OUTPUT}")

print("\n[COMPLETED] Both test files created successfully.")
print(f"SAFE FILE: {BENIGN_OUTPUT}")
print(f"RANSOMWARE FILE: {RANSOMWARE_OUTPUT}")