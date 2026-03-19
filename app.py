import streamlit as st
import requests
from PIL import Image

# --- 1. CONFIGURATION (Must be first) ---
st.set_page_config(page_title="SafeMeds", page_icon="💊")

# Keep this as 127.0.0.1 for local/tunnel use
API_URL = "http://127.0.0.1:8000/analyze"

# --- 2. SIDEBAR ---
with st.sidebar:
    st.header("SafeMeds Scanner")
    st.write("Detect Counterfeit & Banned Medicines.")
    st.info("Upload a photo or use the camera to scan the medicine packaging.")

# --- 3. MAIN APP ---
st.title("💊 Medicine Safety Check")

# Simple Tabs
tab1, tab2 = st.tabs(["📷 Camera", "📂 Upload File"])

img_file = None

with tab1:
    camera_input = st.camera_input("Take a photo")
    if camera_input:
        img_file = camera_input

with tab2:
    upload_input = st.file_uploader("Choose an image", type=['jpg', 'png', 'jpeg'])
    if upload_input:
        img_file = upload_input

# --- 4. PROCESSING ---
if img_file:
    # --- FIX: Changed use_container_width to use_column_width ---
    st.image(img_file, caption="Selected Image", use_column_width=True)
    
    if st.button("Check Medicine", type="primary"):
        with st.spinner("Analyzing..."):
            try:
                # Send to backend
                files = {"file": img_file.getvalue()}
                response = requests.post(API_URL, files=files)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    verdict = data.get("verdict", "Unknown Result")
                    color = data.get("color", "gray")
                    details = data.get("details", [])

                    # --- RESULTS DISPLAY ---
                    st.divider()
                    
                    if color == "green":
                        st.success(f"### {verdict}")
                    elif color == "red":
                        st.error(f"### {verdict}")
                    else:
                        st.warning(f"### {verdict}")

                    # Show details only if relevant
                    if details:
                        with st.expander("View Details"):
                            for item in details:
                                st.write(f"- {item}")
                                
                else:
                    st.error("Error: Could not get a response from the server.")
                    
            except Exception as e:
                st.error(f"Connection Failed. Is the backend running? Error: {e}")