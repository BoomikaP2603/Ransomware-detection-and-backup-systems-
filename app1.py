import streamlit as st
import pandas as pd
import joblib
import os
import shutil
from datetime import datetime
import matplotlib.pyplot as plt

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Ransomware Detection Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# =========================
# PROJECT PATHS
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "models", "best_ransomware_model.pkl")
QUARANTINE_DIR = os.path.join(BASE_DIR, "quarantine")
BACKUP_DIR = os.path.join(BASE_DIR, "backup")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Create folders if missing
os.makedirs(QUARANTINE_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

DETECTION_LOG = os.path.join(LOGS_DIR, "detection_log.csv")
QUARANTINE_LOG = os.path.join(LOGS_DIR, "quarantine_log.csv")
BACKUP_LOG = os.path.join(LOGS_DIR, "backup_log.csv")
RECOVERY_LOG = os.path.join(LOGS_DIR, "recovery_log.csv")

# =========================
# HELPER FUNCTIONS
# =========================
def log_action(log_file, data_dict):
    """Append action data to CSV log file."""
    df_new = pd.DataFrame([data_dict])

    if os.path.exists(log_file):
        df_old = pd.read_csv(log_file)
        df_all = pd.concat([df_old, df_new], ignore_index=True)
        df_all.to_csv(log_file, index=False)
    else:
        df_new.to_csv(log_file, index=False)

def load_model():
    """Load trained ransomware detection model."""
    if not os.path.exists(MODEL_PATH):
        st.error(f"❌ Model not found at: {MODEL_PATH}")
        return None
    try:
        model = joblib.load(MODEL_PATH)
        return model
    except Exception as e:
        st.error(f"❌ Failed to load model: {e}")
        return None

def save_uploaded_csv(uploaded_file):
    """Save uploaded suspicious CSV temporarily."""
    temp_dir = os.path.join(BASE_DIR, "temp_uploads")
    os.makedirs(temp_dir, exist_ok=True)

    temp_path = os.path.join(temp_dir, uploaded_file.name)

    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return temp_path

def load_suspicious_features(csv_path, expected_columns):
    """
    Load suspicious feature CSV.
    Must contain EXACTLY one row with correct feature count.
    No header expected in uploaded CSV.
    """
    try:
        suspicious_df = pd.read_csv(csv_path, header=None)

        if suspicious_df.shape[0] != 1:
            raise ValueError("Uploaded CSV must contain EXACTLY 1 row.")

        if suspicious_df.shape[1] != len(expected_columns):
            raise ValueError(
                f"Feature count mismatch. Expected {len(expected_columns)} features, but found {suspicious_df.shape[1]}."
            )

        suspicious_df.columns = expected_columns
        return suspicious_df

    except Exception as e:
        st.error(f"❌ Failed to load suspicious feature file: {e}")
        return None

def quarantine_uploaded_file(file_path):
    """Move uploaded file to quarantine folder."""
    if not os.path.exists(file_path):
        return None, "File not found."

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.basename(file_path)
    new_name = f"quarantined_{timestamp}_{filename}"
    destination = os.path.join(QUARANTINE_DIR, new_name)

    shutil.copy(file_path, destination)

    log_action(QUARANTINE_LOG, {
        "timestamp": timestamp,
        "original_file": file_path,
        "quarantine_file": destination,
        "action": "Quarantined"
    })

    return destination, None

def backup_uploaded_file(file_path):
    """Copy uploaded file to backup folder."""
    if not os.path.exists(file_path):
        return None, "File not found."

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.basename(file_path)
    new_name = f"backup_{timestamp}_{filename}"
    destination = os.path.join(BACKUP_DIR, new_name)

    shutil.copy(file_path, destination)

    log_action(BACKUP_LOG, {
        "timestamp": timestamp,
        "original_file": file_path,
        "backup_file": destination,
        "action": "Backed Up"
    })

    return destination, None

def recover_latest_backup():
    """Recover latest backup file (simulation)."""
    backup_files = [
        os.path.join(BACKUP_DIR, f)
        for f in os.listdir(BACKUP_DIR)
        if os.path.isfile(os.path.join(BACKUP_DIR, f))
    ]

    if not backup_files:
        return None, "No backup files found."

    latest_backup = max(backup_files, key=os.path.getctime)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    log_action(RECOVERY_LOG, {
        "timestamp": timestamp,
        "recovered_file": latest_backup,
        "action": "Recovered Latest Backup"
    })

    return latest_backup, None

def read_log_file(log_path):
    """Read log file if exists."""
    if os.path.exists(log_path):
        try:
            return pd.read_csv(log_path)
        except:
            return pd.DataFrame()
    return pd.DataFrame()

# =========================
# STREAMLIT UI
# =========================
st.title("🛡️ Intelligent Ransomware Detection Dashboard")
st.markdown("### Machine Learning-Based Ransomware Detection, Quarantine, Backup & Recovery")

# Top info
col1, col2, col3 = st.columns(3)
col1.metric("Final Selected Model", "Random Forest")
col2.metric("Best Accuracy", "99.70%")
col3.metric("Project Type", "Comparative ML Security System")

st.markdown("---")

# =========================
# MODEL COMPARISON SECTION
# =========================
st.subheader("📊 Model Comparison")

model_data = pd.DataFrame({
    "Model": ["Random Forest", "SVM", "Logistic Regression"],
    "Accuracy": [0.9970, 0.7598, 0.8527]
})

col_table, col_chart = st.columns(2)

with col_table:
    st.dataframe(model_data, use_container_width=True)

with col_chart:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(model_data["Model"], model_data["Accuracy"])
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Accuracy")
    ax.set_title("Model Accuracy Comparison")
    plt.xticks(rotation=15)
    st.pyplot(fig)

st.markdown("---")

# =========================
# LOAD MODEL
# =========================
model = load_model()

if model is not None:
    # Try to get expected feature names from model
    if hasattr(model, "feature_names_in_"):
        expected_columns = list(model.feature_names_in_)
    else:
        st.error("❌ Could not determine expected feature names from saved model.")
        st.stop()

    st.subheader("📂 Upload Suspicious Feature CSV")
    st.info(f"Upload a CSV file with EXACTLY 1 row and EXACTLY {len(expected_columns)} feature values (NO header).")

    uploaded_file = st.file_uploader(
        "Upload suspicious_file_features.csv",
        type=["csv"]
    )

    if uploaded_file is not None:
        temp_file_path = save_uploaded_csv(uploaded_file)

        st.success(f"✅ Uploaded file saved temporarily: {uploaded_file.name}")

        suspicious_df = load_suspicious_features(temp_file_path, expected_columns)

        if suspicious_df is not None:
            st.subheader("🔍 Uploaded Feature Preview")
            st.dataframe(suspicious_df, use_container_width=True)

            if st.button("🚨 Detect Suspicious File"):
                try:
                    prediction = model.predict(suspicious_df)[0]

                    result_text = "RANSOMWARE" if prediction == 1 else "BENIGN"

                    # Detection log
                    log_action(DETECTION_LOG, {
                        "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
                        "uploaded_file": uploaded_file.name,
                        "prediction": int(prediction),
                        "result": result_text
                    })

                    st.subheader("🧠 Detection Result")

                    if prediction == 1:
                        st.error("🔴 RANSOMWARE DETECTED")
                        st.warning("Recommended actions: Quarantine the file, Backup clean state, and Recover if needed.")
                    else:
                        st.success("🟢 FILE IS BENIGN")
                        st.info("No malicious behavior detected. No action required.")

                    # Save result in session state
                    st.session_state["prediction"] = int(prediction)
                    st.session_state["temp_file_path"] = temp_file_path
                    st.session_state["uploaded_file_name"] = uploaded_file.name

                except Exception as e:
                    st.error(f"❌ Prediction failed: {e}")

# =========================
# ACTION BUTTONS
# =========================
st.markdown("---")
st.subheader("⚙️ Security Response Actions")

prediction_available = "prediction" in st.session_state
is_ransomware = prediction_available and st.session_state["prediction"] == 1

col_q, col_b, col_r = st.columns(3)

with col_q:
    if st.button("🗂️ Quarantine File"):
        if prediction_available:
            if is_ransomware:
                quarantined_path, err = quarantine_uploaded_file(st.session_state["temp_file_path"])
                if err:
                    st.error(f"❌ Quarantine failed: {err}")
                else:
                    st.success(f"✅ File quarantined successfully.")
                    st.code(quarantined_path)
            else:
                st.warning("⚠️ Current file is BENIGN. Quarantine not required.")
        else:
            st.warning("⚠️ Please upload and detect a file first.")

with col_b:
    if st.button("💾 Backup File"):
        if prediction_available:
            backup_path, err = backup_uploaded_file(st.session_state["temp_file_path"])
            if err:
                st.error(f"❌ Backup failed: {err}")
            else:
                st.success(f"✅ Backup created successfully.")
                st.code(backup_path)
        else:
            st.warning("⚠️ Please upload and detect a file first.")

with col_r:
    if st.button("♻️ Recover Latest Backup"):
        recovered_file, err = recover_latest_backup()
        if err:
            st.error(f"❌ Recovery failed: {err}")
        else:
            st.success("✅ Latest backup recovered successfully.")
            st.code(recovered_file)

st.markdown("---")

# =========================
# LOG VIEWER
# =========================
st.subheader("📜 System Logs")

log_option = st.selectbox(
    "Select Log to View",
    ["Detection Log", "Quarantine Log", "Backup Log", "Recovery Log"]
)

if log_option == "Detection Log":
    log_df = read_log_file(DETECTION_LOG)
elif log_option == "Quarantine Log":
    log_df = read_log_file(QUARANTINE_LOG)
elif log_option == "Backup Log":
    log_df = read_log_file(BACKUP_LOG)
else:
    log_df = read_log_file(RECOVERY_LOG)

if not log_df.empty:
    st.dataframe(log_df, use_container_width=True)
else:
    st.info("No log entries yet.")

st.markdown("---")

# =========================
# FOOTER / WORKFLOW
# =========================
st.subheader("🧩 Workflow Summary")
st.markdown("""
1. **Upload suspicious feature CSV**
2. **Load trained Random Forest model**
3. **Predict whether the file is Benign or Ransomware**
4. **If Ransomware is detected:**
   - Quarantine the uploaded file
   - Backup the uploaded file
   - Recover latest clean backup if needed
5. **All actions are logged for auditing**
""")