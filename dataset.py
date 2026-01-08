# # # # # # # # # from roboflow import Roboflow

# # # # # # # # # rf = Roboflow(api_key="RNgwnWbfp97eDeg2sgGm")
# # # # # # # # # project = rf.workspace("arvind-kumar-wjygd").project("anpr2-syxl7")
# # # # # # # # # version = project.version(8)
# # # # # # # # # dataset = version.download("yolov8")   # use yolov8 format, train with yolov9




# # # # # import os
# # # # # import re
# # # # # import tempfile
# # # # # import sqlite3
# # # # # import pandas as pd
# # # # # import streamlit as st
# # # # # import cv2
# # # # # from ultralytics import YOLO
# # # # # from transformers import AutoProcessor, VisionEncoderDecoderModel
# # # # # from PIL import Image
# # # # # import torch

# # # # # # ----------------------------
# # # # # # Config
# # # # # # ----------------------------
# # # # # DB_FILE = "vehicle_system.db"
# # # # # MODEL_PATH = "yolov8n.pt"  # Your YOLO model file (update if custom)
# # # # # THRESHOLD = 0.6
# # # # # BLUR_THRESHOLD = 120.0  # Minimum clarity required

# # # # # # ----------------------------
# # # # # # SQLite Database Functions
# # # # # # ----------------------------
# # # # # def create_db():
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     c = conn.cursor()
# # # # #     c.execute('''
# # # # #         CREATE TABLE IF NOT EXISTS plates (
# # # # #             plate_number TEXT UNIQUE
# # # # #         )
# # # # #     ''')
# # # # #     conn.commit()
# # # # #     conn.close()

# # # # # def load_db():
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     c = conn.cursor()
# # # # #     c.execute("SELECT plate_number FROM plates")
# # # # #     data = c.fetchall()
# # # # #     conn.close()
# # # # #     return [row[0] for row in data]

# # # # # def save_to_db(plate_number):
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     c = conn.cursor()
# # # # #     try:
# # # # #         c.execute("INSERT INTO plates (plate_number) VALUES (?)", (plate_number,))
# # # # #         conn.commit()
# # # # #     except sqlite3.IntegrityError:
# # # # #         pass
# # # # #     conn.close()

# # # # # # Create DB if it doesn't exist
# # # # # create_db()

# # # # # # ----------------------------
# # # # # # Load YOLO Model
# # # # # # ----------------------------
# # # # # yolo_model = YOLO(MODEL_PATH)

# # # # # # ----------------------------
# # # # # # Load TrOCR Model
# # # # # # ----------------------------
# # # # # @st.cache_resource
# # # # # def load_trocr_model():
# # # # #     try:
# # # # #         processor = AutoProcessor.from_pretrained("microsoft/trocr-base-printed")
# # # # #         model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
# # # # #         return processor, model
# # # # #     except Exception as e:
# # # # #         st.error(f"TrOCR load failed: {e}")
# # # # #         return None, None

# # # # # processor, model = load_trocr_model()

# # # # # def run_trocr(pil_img):
# # # # #     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
# # # # #     with torch.no_grad():
# # # # #         generated_ids = model.generate(pixel_values)
# # # # #     generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
# # # # #     return generated_text.strip()

# # # # # # ----------------------------
# # # # # # Streamlit UI
# # # # # # ----------------------------
# # # # # st.title("🚗 Automatic Number Plate Recognition (TrOCR + SQLite DB)")

# # # # # uploaded_file = st.file_uploader("Upload Vehicle Image", type=["jpg", "jpeg", "png"])

# # # # # if uploaded_file:
# # # # #     tfile = tempfile.NamedTemporaryFile(delete=False)
# # # # #     tfile.write(uploaded_file.read())
# # # # #     img = cv2.imread(tfile.name)
# # # # #     img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
# # # # #     results = yolo_model(img_rgb)
# # # # #     db_plates = load_db()

# # # # #     detected_plates = []

# # # # #     for box in results[0].boxes:
# # # # #         conf = box.conf[0].item()
# # # # #         if conf < THRESHOLD:
# # # # #             continue

# # # # #         x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # # # #         plate_img = img[y1:y2, x1:x2]

# # # # #         # --- Blur detection ---
# # # # #         gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # # # #         laplacian_var = cv2.Laplacian(gray_plate, cv2.CV_64F).var()

# # # # #         if laplacian_var < BLUR_THRESHOLD:
# # # # #             continue  # Skip hazy plate

# # # # #         # Run TrOCR for clear plates
# # # # #         pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # # #         try:
# # # # #             plate_text = run_trocr(pil_plate)
# # # # #         except Exception:
# # # # #             continue

# # # # #         plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # # # #         if not plate_text:
# # # # #             continue

# # # # #         # Determine status
# # # # #         if plate_text in db_plates:
# # # # #             status = "✅ ALLOWED"
# # # # #             color = (0, 255, 0)
# # # # #         else:
# # # # #             status = "⚠️ ADD TO DATABASE"
# # # # #             color = (0, 255, 255)
# # # # #             st.warning(f"New Plate Detected: {plate_text}")
# # # # #             if st.button(f"Add {plate_text} to Database"):
# # # # #                 save_to_db(plate_text)
# # # # #                 st.success(f"{plate_text} added successfully!")

# # # # #         detected_plates.append((plate_text, status))
# # # # #         cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
# # # # #         cv2.putText(img, plate_text, (x1, y1 - 10),
# # # # #                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

# # # # #     if len(detected_plates) > 0:
# # # # #         st.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), caption="Detected Plates", use_container_width=True)
# # # # #         st.subheader("Detected Plates:")
# # # # #         for p, s in detected_plates:
# # # # #             st.write(f"**{p}** → {s}")
# # # # #     else:
# # # # #         st.info("No clear number plate detected.")

# # # # # with st.expander("📄 Current plate database (click to expand)"):
# # # # #     st.dataframe(pd.DataFrame({"Plate Number": load_db()}))



# # # # # # # # # app.py...ACTUALLL CODEEEE
# # # # # # import os
# # # # # # import re
# # # # # # import tempfile
# # # # # # import pandas as pd
# # # # # # import streamlit as st
# # # # # # import cv2
# # # # # # from ultralytics import YOLO
# # # # # # from transformers import pipeline
# # # # # # from PIL import Image

# # # # # # # ----------------------------
# # # # # # # Helpers
# # # # # # # ----------------------------
# # # # # # CSV_FILE = "plate_database.csv"

# # # # # # def normalize_plate(text: str) -> str:
# # # # # #     """Normalize OCR output & CSV keys: remove non-alnum, uppercase."""
# # # # # #     if text is None:
# # # # # #         return ""
# # # # # #     return re.sub(r'[^A-Z0-9]', '', text.upper())

# # # # # # def load_plate_db():
# # # # # #     """Return dict: {normalized_plate: access('yes'/'no')}"""
# # # # # #     if os.path.exists(CSV_FILE):
# # # # # #         try:
# # # # # #             df = pd.read_csv(CSV_FILE, dtype=str)
# # # # # #             df = df.fillna("")
# # # # # #             return {normalize_plate(row['plate']): str(row['access']).strip().lower()
# # # # # #                     for _, row in df.iterrows()}
# # # # # #         except Exception as e:
# # # # # #             st.error(f"Could not read {CSV_FILE}: {e}")
# # # # # #             return {}
# # # # # #     return {}

# # # # # # def append_plate_to_csv(plate: str, access: str):
# # # # # #     df_new = pd.DataFrame([{"plate": plate, "access": access}])
# # # # # #     header = not os.path.exists(CSV_FILE)
# # # # # #     df_new.to_csv(CSV_FILE, mode="a", header=header, index=False)

# # # # # # def remove_plate_from_csv(plate: str):
# # # # # #     """Remove a plate from the CSV database."""
# # # # # #     if not os.path.exists(CSV_FILE):
# # # # # #         return
# # # # # #     try:
# # # # # #         df = pd.read_csv(CSV_FILE, dtype=str)
# # # # # #         df = df.fillna("")
# # # # # #         norm_plate = normalize_plate(plate)
# # # # # #         df = df[df['plate'].apply(lambda x: normalize_plate(x)) != norm_plate]
# # # # # #         df.to_csv(CSV_FILE, index=False)
# # # # # #     except Exception as e:
# # # # # #         st.error(f"Error while removing plate: {e}")

# # # # # # # ----------------------------
# # # # # # # Streamlit UI state init
# # # # # # # ----------------------------
# # # # # # if "seen_unknowns" not in st.session_state:
# # # # # #     st.session_state.seen_unknowns = set()
# # # # # # if "pending_unknowns" not in st.session_state:
# # # # # #     st.session_state.pending_unknowns = set()
# # # # # # if "detected_running" not in st.session_state:
# # # # # #     st.session_state.detected_running = False
# # # # # # if "last_displayed_frame" not in st.session_state:
# # # # # #     st.session_state.last_displayed_frame = None

# # # # # # # ----------------------------
# # # # # # # Load models
# # # # # # # ----------------------------
# # # # # # st.title("🚗 License Plate Recognition (YOLO + TrOCR + DB)")

# # # # # # @st.cache_resource
# # # # # # def load_yolo():
# # # # # #     return YOLO("D:/car_number_plate/runs/detect/train3/weights/best.pt")

# # # # # # yolo_model = load_yolo()

# # # # # # # TrOCR pipeline
# # # # # # try:
# # # # # #     trocr_pipeline = pipeline("image-to-text", model="microsoft/trocr-base-printed")
# # # # # #     use_trocr = True
# # # # # # except Exception as e:
# # # # # #     st.warning(f"TrOCR load failed. Error: {e}")
# # # # # #     trocr_pipeline = None
# # # # # #     use_trocr = False

# # # # # # # ----------------------------
# # # # # # # Load DB
# # # # # # # ----------------------------
# # # # # # plate_db = load_plate_db()

# # # # # # # Show current database
# # # # # # with st.expander("Current plate database (click to expand)", expanded=False):
# # # # # #     if os.path.exists(CSV_FILE):
# # # # # #         try:
# # # # # #             st.dataframe(pd.read_csv(CSV_FILE))
# # # # # #         except:
# # # # # #             st.write("Could not display CSV.")
# # # # # #     else:
# # # # # #         st.info("No plate_database.csv found yet.")

# # # # # # st.markdown("---")

# # # # # # # ----------------------------
# # # # # # # Video upload
# # # # # # # ----------------------------
# # # # # # uploaded_video = st.file_uploader("Upload a video", type=["mp4", "avi", "mov", "mkv"])
# # # # # # process_button = st.button("Start Processing") if uploaded_video is not None else None
# # # # # # frame_placeholder = st.empty()

# # # # # # if uploaded_video is not None and process_button:
# # # # # #     st.session_state.detected_running = True
# # # # # #     tf = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
# # # # # #     tf.write(uploaded_video.read())
# # # # # #     tf.flush()
# # # # # #     tf.close()
# # # # # #     cap = cv2.VideoCapture(tf.name)

# # # # # #     frame_idx = 0
# # # # # #     max_frames = None

# # # # # #     while cap.isOpened():
# # # # # #         ret, frame = cap.read()
# # # # # #         if not ret:
# # # # # #             break
# # # # # #         frame_idx += 1
# # # # # #         if max_frames and frame_idx > max_frames:
# # # # # #             break

# # # # # #         orig = frame.copy()

# # # # # #         # YOLO detection
# # # # # #         try:
# # # # # #             results = yolo_model(frame)
# # # # # #         except Exception as e:
# # # # # #             st.error(f"YOLO error: {e}")
# # # # # #             break

# # # # # #         for r in results:
# # # # # #             for box in r.boxes.xyxy:
# # # # # #                 x1, y1, x2, y2 = map(int, box[:4])
# # # # # #                 h, w = frame.shape[:2]
# # # # # #                 x1, y1 = max(0, x1), max(0, y1)
# # # # # #                 x2, y2 = min(w - 1, x2), min(h - 1, y2)
# # # # # #                 if x2 <= x1 or y2 <= y1:
# # # # # #                     continue

# # # # # #                 plate_img = frame[y1:y2, x1:x2]
# # # # # #                 if plate_img.size == 0:
# # # # # #                     continue

# # # # # #                 plate_text = "UNKNOWN"
# # # # # #                 if use_trocr and trocr_pipeline is not None:
# # # # # #                     try:
# # # # # #                         pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # # # #                         trocr_result = trocr_pipeline(pil_plate)
# # # # # #                         if trocr_result and isinstance(trocr_result, list) and "generated_text" in trocr_result[0]:
# # # # # #                             plate_text = trocr_result[0]["generated_text"].strip().upper()
# # # # # #                     except Exception:
# # # # # #                         pass

# # # # # #                 norm_plate = normalize_plate(plate_text)

# # # # # #                 # Check DB
# # # # # #                 if norm_plate in plate_db:
# # # # # #                     status = "Allowed" if plate_db[norm_plate] == "yes" else "Not Allowed"
# # # # # #                 else:
# # # # # #                     status = "Unknown"
# # # # # #                     if norm_plate and (norm_plate not in st.session_state.seen_unknowns):
# # # # # #                         st.session_state.pending_unknowns.add(norm_plate)
# # # # # #                         st.session_state.seen_unknowns.add(norm_plate)

# # # # # #                 # Draw label
# # # # # #                 color = (0, 255, 0) if status == "Allowed" else (0, 0, 255)
# # # # # #                 if status == "Unknown":
# # # # # #                     color = (255, 165, 0)

# # # # # #                 label = f"{plate_text} ({status})"
# # # # # #                 cv2.rectangle(orig, (x1, y1), (x2, y2), color, 2)
# # # # # #                 cv2.putText(orig, label, (x1, max(0, y1 - 10)),
# # # # # #                             cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

# # # # # #         frame_placeholder.image(cv2.cvtColor(orig, cv2.COLOR_BGR2RGB), channels="RGB")
# # # # # #         st.session_state.last_displayed_frame = orig

# # # # # #     cap.release()
# # # # # #     st.session_state.detected_running = False
# # # # # #     st.success("✅ Video processing completed!")

# # # # # # # ----------------------------
# # # # # # # Unknown plate UI
# # # # # # # ----------------------------
# # # # # # if st.session_state.pending_unknowns:
# # # # # #     st.markdown("### ⚠️ Unknown plates detected")
# # # # # #     pending_list = list(st.session_state.pending_unknowns)
# # # # # #     for i, norm_plate in enumerate(pending_list):
# # # # # #         display_plate = norm_plate
# # # # # #         with st.expander(f"Unknown plate: {display_plate}", expanded=True):
# # # # # #             corrected = st.text_input(
# # # # # #                 f"Correct plate text (optional) for {display_plate}",
# # # # # #                 value=display_plate,
# # # # # #                 key=f"corr_{norm_plate}_{i}"
# # # # # #             )
# # # # # #             access_choice = st.radio("Grant access?", ("yes", "no"), index=1, key=f"access_{norm_plate}_{i}")
# # # # # #             if st.button("➕ Add to database", key=f"addbtn_{norm_plate}_{i}"):
# # # # # #                 to_save_plate = corrected.strip()
# # # # # #                 if not to_save_plate:
# # # # # #                     st.error("Plate text cannot be empty.")
# # # # # #                 else:
# # # # # #                     append_plate_to_csv(to_save_plate, access_choice)
# # # # # #                     plate_db = load_plate_db()
# # # # # #                     st.success(f"Saved {to_save_plate} as {access_choice}.")
# # # # # #                     st.session_state.pending_unknowns.discard(norm_plate)
# # # # # #                     st.session_state.seen_unknowns.add(normalize_plate(to_save_plate))

# # # # # # # ----------------------------
# # # # # # # Final: Database + remove option
# # # # # # # ----------------------------
# # # # # # st.markdown("---")
# # # # # # st.write("### 📋 Plate Database")

# # # # # # if os.path.exists(CSV_FILE):
# # # # # #     try:
# # # # # #         db_df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
# # # # # #         st.dataframe(db_df)

# # # # # #         with st.expander("⚙️ Manage Database", expanded=False):
# # # # # #             if not db_df.empty:
# # # # # #                 plate_to_remove = st.selectbox("Select a plate to remove:", db_df['plate'].tolist())
# # # # # #                 if st.button("🗑️ Remove selected plate"):
# # # # # #                     remove_plate_from_csv(plate_to_remove)
# # # # # #                     st.success(f"Removed {plate_to_remove} from database.")
# # # # # #                     plate_db = load_plate_db()
# # # # # #             else:
# # # # # #                 st.info("Database is empty.")
# # # # # #     except Exception:
# # # # # #         st.write("Could not render CSV.")
# # # # # # else:
# # # # # #     st.info("Database empty. Add plates from unknown list.")




















# # # # # #2nd gooooodddddd codeeeeeeee
# # # # # import os
# # # # # import re
# # # # # import tempfile
# # # # # import pandas as pd
# # # # # import streamlit as st
# # # # # import cv2
# # # # # from ultralytics import YOLO
# # # # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # # # from PIL import Image
# # # # # import torch

# # # # # # ----------------------------
# # # # # # Helpers
# # # # # # ----------------------------
# # # # # CSV_FILE = "plate_database.csv"

# # # # # def normalize_plate(text: str) -> str:
# # # # #     """Normalize OCR output & CSV keys: remove non-alnum, uppercase."""
# # # # #     if text is None:
# # # # #         return ""
# # # # #     return re.sub(r'[^A-Z0-9]', '', text.upper())

# # # # # def load_plate_db():
# # # # #     """Return dict: {normalized_plate: access('yes'/'no')}"""
# # # # #     if os.path.exists(CSV_FILE):
# # # # #         try:
# # # # #             df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
# # # # #             return {normalize_plate(row['plate']): str(row['access']).strip().lower()
# # # # #                     for _, row in df.iterrows()}
# # # # #         except Exception as e:
# # # # #             st.error(f"Could not read {CSV_FILE}: {e}")
# # # # #             return {}
# # # # #     return {}

# # # # # def append_plate_to_csv(plate: str, access: str):
# # # # #     df_new = pd.DataFrame([{"plate": plate, "access": access}])
# # # # #     header = not os.path.exists(CSV_FILE)
# # # # #     df_new.to_csv(CSV_FILE, mode="a", header=header, index=False)

# # # # # def remove_plate_from_csv(plate: str):
# # # # #     """Remove a plate from the CSV database."""
# # # # #     if not os.path.exists(CSV_FILE):
# # # # #         return
# # # # #     try:
# # # # #         df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
# # # # #         norm_plate = normalize_plate(plate)
# # # # #         df = df[df['plate'].apply(lambda x: normalize_plate(x)) != norm_plate]
# # # # #         df.to_csv(CSV_FILE, index=False)
# # # # #     except Exception as e:
# # # # #         st.error(f"Error while removing plate: {e}")

# # # # # # ----------------------------
# # # # # # Streamlit UI state init
# # # # # # ----------------------------
# # # # # if "seen_unknowns" not in st.session_state:
# # # # #     st.session_state.seen_unknowns = set()
# # # # # if "pause_plate" not in st.session_state:
# # # # #     st.session_state.pause_plate = None
# # # # # if "pending_frame" not in st.session_state:
# # # # #     st.session_state.pending_frame = None
# # # # # if "video_running" not in st.session_state:
# # # # #     st.session_state.video_running = False
# # # # # if "video_file" not in st.session_state:
# # # # #     st.session_state.video_file = None
# # # # # if "cap" not in st.session_state:
# # # # #     st.session_state.cap = None

# # # # # # ----------------------------
# # # # # # Load models
# # # # # # ----------------------------
# # # # # st.title("🚗 License Plate Recognition (YOLO + TrOCR + DB)")

# # # # # @st.cache_resource
# # # # # def load_yolo():
# # # # #     return YOLO("D:/car_number_plate/runs/detect/train3/weights/best.pt")

# # # # # yolo_model = load_yolo()

# # # # # @st.cache_resource
# # # # # def load_trocr():
# # # # #     device = "cuda" if torch.cuda.is_available() else "cpu"

# # # # #     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")

# # # # #     model = VisionEncoderDecoderModel.from_pretrained(
# # # # #         "microsoft/trocr-base-printed",
# # # # #         device_map={"": device},
# # # # #     )

# # # # #     def run_trocr(img: Image.Image) -> str:
# # # # #         pixel_values = processor(images=img, return_tensors="pt").pixel_values.to(device)
# # # # #         generated_ids = model.generate(pixel_values)
# # # # #         return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip().upper()

# # # # #     return run_trocr

# # # # # try:
# # # # #     run_trocr = load_trocr()
# # # # #     use_trocr = True
# # # # # except Exception as e:
# # # # #     st.warning(f"TrOCR load failed. Error: {e}")
# # # # #     run_trocr = None
# # # # #     use_trocr = False

# # # # # # ----------------------------
# # # # # # Load DB
# # # # # # ----------------------------
# # # # # plate_db = load_plate_db()

# # # # # with st.expander("Current plate database (click to expand)", expanded=False):
# # # # #     if os.path.exists(CSV_FILE):
# # # # #         try:
# # # # #             st.dataframe(pd.read_csv(CSV_FILE))
# # # # #         except:
# # # # #             st.write("Could not display CSV.")
# # # # #     else:
# # # # #         st.info("No plate_database.csv found yet.")

# # # # # st.markdown("---")

# # # # # # ----------------------------
# # # # # # Video upload + automatic processing
# # # # # # ----------------------------
# # # # # uploaded_video = st.file_uploader("Upload a video", type=["mp4", "avi", "mov", "mkv"])
# # # # # frame_placeholder = st.empty()

# # # # # if uploaded_video is not None:
# # # # #     # Prepare video temp file only once
# # # # #     if st.session_state.video_file is None:
# # # # #         tf = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
# # # # #         tf.write(uploaded_video.read())
# # # # #         tf.flush()
# # # # #         tf.close()
# # # # #         st.session_state.video_file = tf.name

# # # # #     # Open video capture only once
# # # # #     if st.session_state.cap is None:
# # # # #         st.session_state.cap = cv2.VideoCapture(st.session_state.video_file)
# # # # #         st.session_state.video_running = True

# # # # #     cap = st.session_state.cap

# # # # #     while cap.isOpened() and st.session_state.video_running:
# # # # #         # Pause if unknown plate detected
# # # # #         if st.session_state.pause_plate is not None:
# # # # #             break

# # # # #         ret, frame = cap.read()
# # # # #         if not ret:
# # # # #             break

# # # # #         orig = frame.copy()

# # # # #         # YOLO detection
# # # # #         try:
# # # # #             results = yolo_model(frame)
# # # # #         except Exception as e:
# # # # #             st.error(f"YOLO error: {e}")
# # # # #             break

# # # # #         for r in results:
# # # # #             for box in r.boxes.xyxy:
# # # # #                 x1, y1, x2, y2 = map(int, box[:4])
# # # # #                 h, w = frame.shape[:2]
# # # # #                 x1, y1 = max(0, x1), max(0, y1)
# # # # #                 x2, y2 = min(w - 1, x2), min(h - 1, y2)
# # # # #                 if x2 <= x1 or y2 <= y1:
# # # # #                     continue

# # # # #                 plate_img = frame[y1:y2, x1:x2]
# # # # #                 if plate_img.size == 0:
# # # # #                     continue

# # # # #                 plate_text = "UNKNOWN"
# # # # #                 if use_trocr and run_trocr is not None:
# # # # #                     try:
# # # # #                         pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # # #                         plate_text = run_trocr(pil_plate)
# # # # #                     except Exception:
# # # # #                         pass

# # # # #                 norm_plate = normalize_plate(plate_text)

# # # # #                 if norm_plate in plate_db:
# # # # #                     status = "Allowed" if plate_db[norm_plate] == "yes" else "Not Allowed"
# # # # #                 else:
# # # # #                     status = "Unknown"
# # # # #                     if norm_plate and (norm_plate not in st.session_state.seen_unknowns):
# # # # #                         st.session_state.pause_plate = norm_plate
# # # # #                         st.session_state.pending_frame = orig
# # # # #                         st.session_state.video_running = False
# # # # #                         break

# # # # #                 color = (0, 255, 0) if status == "Allowed" else (0, 0, 255)
# # # # #                 if status == "Unknown":
# # # # #                     color = (255, 165, 0)

# # # # #                 label = f"{plate_text} ({status})"
# # # # #                 cv2.rectangle(orig, (x1, y1), (x2, y2), color, 2)
# # # # #                 cv2.putText(orig, label, (x1, max(0, y1 - 10)),
# # # # #                             cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

# # # # #         frame_placeholder.image(cv2.cvtColor(orig, cv2.COLOR_BGR2RGB), channels="RGB")

# # # # # # ----------------------------
# # # # # # Unknown plate UI
# # # # # # ----------------------------
# # # # # if st.session_state.pause_plate is not None:
# # # # #     st.markdown("### ⚠️ Unknown Plate Detected")
# # # # #     frame_placeholder.image(cv2.cvtColor(st.session_state.pending_frame, cv2.COLOR_BGR2RGB), channels="RGB")

# # # # #     corrected = st.text_input(
# # # # #         f"Correct plate text (optional)",
# # # # #         value=st.session_state.pause_plate,
# # # # #         key="corr_plate"
# # # # #     )
# # # # #     access_choice = st.radio("Grant access?", ("yes", "no"), index=1, key="access_choice")

# # # # #     col1, col2 = st.columns(2)
# # # # #     with col1:
# # # # #         if st.button("➕ Save to Database"):
# # # # #             append_plate_to_csv(corrected.strip(), access_choice)
# # # # #             st.success(f"Saved {corrected} as {access_choice}.")
# # # # #             st.session_state.seen_unknowns.add(normalize_plate(corrected))
# # # # #             st.session_state.pause_plate = None
# # # # #             st.session_state.video_running = True
# # # # #             st.rerun()  # automatic resume
# # # # #     with col2:
# # # # #         if st.button("❌ Cancel"):
# # # # #             st.info("Skipped this plate, resuming video...")
# # # # #             st.session_state.seen_unknowns.add(st.session_state.pause_plate)
# # # # #             st.session_state.pause_plate = None
# # # # #             st.session_state.video_running = True
# # # # #             st.rerun()  # automatic resume

# # # # # # ----------------------------
# # # # # # Final: Database + remove option
# # # # # # ----------------------------
# # # # # st.markdown("---")
# # # # # st.write("### 📋 Plate Database")

# # # # # if os.path.exists(CSV_FILE):
# # # # #     try:
# # # # #         db_df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
# # # # #         st.dataframe(db_df)

# # # # #         with st.expander("⚙️ Manage Database", expanded=False):
# # # # #             if not db_df.empty:
# # # # #                 plate_to_remove = st.selectbox("Select a plate to remove:", db_df['plate'].tolist())
# # # # #                 if st.button("🗑️ Remove selected plate"):
# # # # #                     remove_plate_from_csv(plate_to_remove)
# # # # #                     st.success(f"Removed {plate_to_remove} from database.")
# # # # #                     plate_db = load_plate_db()
# # # # #             else:
# # # # #                 st.info("Database is empty.")
# # # # #     except Exception:
# # # # #         st.write("Could not render CSV.")
# # # # # else:
# # # # #     st.info("Database empty. Add plates from unknown list.")




# # # # import os
# # # # import re
# # # # import tempfile
# # # # import pandas as pd
# # # # import streamlit as st
# # # # import cv2
# # # # from ultralytics import YOLO
# # # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # # from PIL import Image
# # # # import torch

# # # # # ----------------------------
# # # # # Helpers
# # # # # ----------------------------
# # # # CSV_FILE = "plate_database.csv"

# # # # def normalize_plate(text: str) -> str:
# # # #     """Normalize OCR output & CSV keys: remove non-alnum, uppercase."""
# # # #     if text is None:
# # # #         return ""
# # # #     return re.sub(r'[^A-Z0-9]', '', text.upper())

# # # # def load_plate_db():
# # # #     """Return dict: {normalized_plate: access('yes'/'no')}"""
# # # #     if os.path.exists(CSV_FILE):
# # # #         try:
# # # #             df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
# # # #             return {normalize_plate(row['plate']): str(row['access']).strip().lower()
# # # #                     for _, row in df.iterrows()}
# # # #         except Exception as e:
# # # #             st.error(f"Could not read {CSV_FILE}: {e}")
# # # #             return {}
# # # #     return {}

# # # # def append_plate_to_csv(plate: str, access: str):
# # # #     df_new = pd.DataFrame([{"plate": plate, "access": access}])
# # # #     header = not os.path.exists(CSV_FILE)
# # # #     df_new.to_csv(CSV_FILE, mode="a", header=header, index=False)

# # # # def remove_plate_from_csv(plate: str):
# # # #     """Remove a plate from the CSV database."""
# # # #     if not os.path.exists(CSV_FILE):
# # # #         return
# # # #     try:
# # # #         df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
# # # #         norm_plate = normalize_plate(plate)
# # # #         df = df[df['plate'].apply(lambda x: normalize_plate(x)) != norm_plate]
# # # #         df.to_csv(CSV_FILE, index=False)
# # # #     except Exception as e:
# # # #         st.error(f"Error while removing plate: {e}")

# # # # # ----------------------------
# # # # # Streamlit UI state init
# # # # # ----------------------------
# # # # if "seen_unknowns" not in st.session_state:
# # # #     st.session_state.seen_unknowns = set()
# # # # if "pause_plate" not in st.session_state:
# # # #     st.session_state.pause_plate = None
# # # # if "pending_frame" not in st.session_state:
# # # #     st.session_state.pending_frame = None
# # # # if "video_running" not in st.session_state:
# # # #     st.session_state.video_running = False
# # # # if "video_file" not in st.session_state:
# # # #     st.session_state.video_file = None
# # # # if "cap" not in st.session_state:
# # # #     st.session_state.cap = None

# # # # # ----------------------------
# # # # # Load models
# # # # # ----------------------------
# # # # st.title("🚗 License Plate Recognition (YOLO + TrOCR + DB)")

# # # # @st.cache_resource
# # # # def load_yolo():
# # # #     return YOLO("D:/car_number_plate/runs/detect/train3/weights/best.pt")

# # # # yolo_model = load_yolo()

# # # # @st.cache_resource
# # # # def load_trocr():
# # # #     device = "cuda" if torch.cuda.is_available() else "cpu"

# # # #     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")

# # # #     model = VisionEncoderDecoderModel.from_pretrained(
# # # #         "microsoft/trocr-base-printed",
# # # #         device_map={"": device},
# # # #     )

# # # #     def run_trocr(img: Image.Image) -> str:
# # # #         pixel_values = processor(images=img, return_tensors="pt").pixel_values.to(device)
# # # #         generated_ids = model.generate(pixel_values)
# # # #         return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip().upper()

# # # #     return run_trocr

# # # # try:
# # # #     run_trocr = load_trocr()
# # # #     use_trocr = True
# # # # except Exception as e:
# # # #     st.warning(f"TrOCR load failed. Error: {e}")
# # # #     run_trocr = None
# # # #     use_trocr = False

# # # # # ----------------------------
# # # # # Load DB
# # # # # ----------------------------
# # # # plate_db = load_plate_db()

# # # # with st.expander("Current plate database (click to expand)", expanded=False):
# # # #     if os.path.exists(CSV_FILE):
# # # #         try:
# # # #             st.dataframe(pd.read_csv(CSV_FILE))
# # # #         except:
# # # #             st.write("Could not display CSV.")
# # # #     else:
# # # #         st.info("No plate_database.csv found yet.")

# # # # st.markdown("---")

# # # # # ----------------------------
# # # # # Video upload + automatic processing
# # # # # ----------------------------
# # # # uploaded_video = st.file_uploader("Upload a video", type=["mp4", "avi", "mov", "mkv"])
# # # # frame_placeholder = st.empty()

# # # # THRESHOLD = 0.6  # Confidence threshold for TrOCR (0.0-1.0), adjust as needed

# # # # if uploaded_video is not None:
# # # #     # Prepare video temp file only once
# # # #     if st.session_state.video_file is None:
# # # #         tf = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
# # # #         tf.write(uploaded_video.read())
# # # #         tf.flush()
# # # #         tf.close()
# # # #         st.session_state.video_file = tf.name

# # # #     # Open video capture only once
# # # #     if st.session_state.cap is None:
# # # #         st.session_state.cap = cv2.VideoCapture(st.session_state.video_file)
# # # #         st.session_state.video_running = True

# # # #     cap = st.session_state.cap

# # # #     while cap.isOpened() and st.session_state.video_running:
# # # #         # Pause if unknown plate detected
# # # #         if st.session_state.pause_plate is not None:
# # # #             break

# # # #         ret, frame = cap.read()
# # # #         if not ret:
# # # #             break

# # # #         orig = frame.copy()

# # # #         # YOLO detection
# # # #         try:
# # # #             results = yolo_model(frame)
# # # #         except Exception as e:
# # # #             st.error(f"YOLO error: {e}")
# # # #             break

# # # #         for r in results:
# # # #             for box, conf in zip(r.boxes.xyxy, r.boxes.conf):
# # # #                 # Apply confidence threshold for TrOCR
# # # #                 if conf < THRESHOLD:
# # # #                     plate_text = "UNKNOWN"  # skip text extraction
# # # #                 else:
# # # #                     x1, y1, x2, y2 = map(int, box[:4])
# # # #                     h, w = frame.shape[:2]
# # # #                     x1, y1 = max(0, x1), max(0, y1)
# # # #                     x2, y2 = min(w - 1, x2), min(h - 1, y2)
# # # #                     if x2 <= x1 or y2 <= y1:
# # # #                         continue

# # # #                     plate_img = frame[y1:y2, x1:x2]
# # # #                     if plate_img.size == 0:
# # # #                         continue

# # # #                     plate_text = "UNKNOWN"
# # # #                     if use_trocr and run_trocr is not None:
# # # #                         try:
# # # #                             pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # #                             plate_text = run_trocr(pil_plate)
# # # #                         except Exception:
# # # #                             pass

# # # #                 norm_plate = normalize_plate(plate_text)

# # # #                 if norm_plate in plate_db:
# # # #                     status = "Allowed" if plate_db[norm_plate] == "yes" else "Not Allowed"
# # # #                 else:
# # # #                     status = "Unknown"
# # # #                     if norm_plate and (norm_plate not in st.session_state.seen_unknowns):
# # # #                         st.session_state.pause_plate = norm_plate
# # # #                         st.session_state.pending_frame = orig
# # # #                         st.session_state.video_running = False
# # # #                         break

# # # #                 color = (0, 255, 0) if status == "Allowed" else (0, 0, 255)
# # # #                 if status == "Unknown":
# # # #                     color = (255, 165, 0)

# # # #                 x1, y1, x2, y2 = map(int, box[:4])
# # # #                 cv2.rectangle(orig, (x1, y1), (x2, y2), color, 2)
# # # #                 cv2.putText(orig, f"{plate_text} ({status})", (x1, max(0, y1 - 10)),
# # # #                             cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

# # # #         frame_placeholder.image(cv2.cvtColor(orig, cv2.COLOR_BGR2RGB), channels="RGB")

# # # # # ----------------------------
# # # # # Unknown plate UI
# # # # # ----------------------------
# # # # if st.session_state.pause_plate is not None:
# # # #     st.markdown("### ⚠️ Unknown Plate Detected")
# # # #     frame_placeholder.image(cv2.cvtColor(st.session_state.pending_frame, cv2.COLOR_BGR2RGB), channels="RGB")

# # # #     corrected = st.text_input(
# # # #         f"Correct plate text (optional)",
# # # #         value=st.session_state.pause_plate,
# # # #         key="corr_plate"
# # # #     )
# # # #     access_choice = st.radio("Grant access?", ("yes", "no"), index=1, key="access_choice")

# # # #     col1, col2 = st.columns(2)
# # # #     with col1:
# # # #         if st.button("➕ Save to Database"):
# # # #             append_plate_to_csv(corrected.strip(), access_choice)
# # # #             st.success(f"Saved {corrected} as {access_choice}.")
# # # #             st.session_state.seen_unknowns.add(normalize_plate(corrected))
# # # #             st.session_state.pause_plate = None
# # # #             st.session_state.video_running = True
# # # #             st.rerun()  # automatic resume
# # # #     with col2:
# # # #         if st.button("❌ Cancel"):
# # # #             st.info("Skipped this plate, resuming video...")
# # # #             st.session_state.seen_unknowns.add(st.session_state.pause_plate)
# # # #             st.session_state.pause_plate = None
# # # #             st.session_state.video_running = True
# # # #             st.rerun()  # automatic resume

# # # # # ----------------------------
# # # # # Final: Database + remove option
# # # # # ----------------------------
# # # # st.markdown("---")
# # # # st.write("### 📋 Plate Database")

# # # # if os.path.exists(CSV_FILE):
# # # #     try:
# # # #         db_df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
# # # #         st.dataframe(db_df)

# # # #         with st.expander("⚙️ Manage Database", expanded=False):
# # # #             if not db_df.empty:
# # # #                 plate_to_remove = st.selectbox("Select a plate to remove:", db_df['plate'].tolist())
# # # #                 if st.button("🗑️ Remove selected plate"):
# # # #                     remove_plate_from_csv(plate_to_remove)
# # # #                     st.success(f"Removed {plate_to_remove} from database.")
# # # #                     plate_db = load_plate_db()
# # # #             else:
# # # #                 st.info("Database is empty.")
# # # #     except Exception:
# # # #         st.write("Could not render CSV.")
# # # # else:
# # # #     st.info("Database empty. Add plates from unknown list.")














# # # # import os
# # # # import re
# # # # import tempfile
# # # # import pandas as pd
# # # # import streamlit as st
# # # # import cv2
# # # # from ultralytics import YOLO
# # # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # # from PIL import Image
# # # # import torch

# # # # # ----------------------------
# # # # # Config
# # # # # ----------------------------
# # # # DB_FILE = "plate_database.csv"
# # # # MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"  # Your YOLO model file
# # # # THRESHOLD = 0.6
# # # # BLUR_THRESHOLD = 120.0  # Minimum clarity required

# # # # # ----------------------------
# # # # # Create / Load Database
# # # # # ----------------------------
# # # # def load_db():
# # # #     try:
# # # #         df = pd.read_csv(DB_FILE)
# # # #         if "plate" not in df.columns or "access" not in df.columns:
# # # #             df = pd.DataFrame(columns=["plate", "access"])
# # # #             df.to_csv(DB_FILE, index=False)
# # # #         return df
# # # #     except Exception:
# # # #         df = pd.DataFrame(columns=["plate", "access"])
# # # #         df.to_csv(DB_FILE, index=False)
# # # #         return df

# # # # def save_to_db(plate_number, access="yes"):
# # # #     df = load_db()
# # # #     if "plate" not in df.columns:
# # # #         df = pd.DataFrame(columns=["plate", "access"])
# # # #     if plate_number not in df["plate"].values:
# # # #         df = pd.concat([df, pd.DataFrame({"plate": [plate_number], "access": [access]})], ignore_index=True)
# # # #         df.to_csv(DB_FILE, index=False)

# # # # # ----------------------------
# # # # # Load YOLO Model
# # # # # ----------------------------
# # # # yolo_model = YOLO(MODEL_PATH)

# # # # # ----------------------------
# # # # # Load TrOCR Model
# # # # # ----------------------------
# # # # @st.cache_resource
# # # # def load_trocr_model():
# # # #     try:
# # # #         processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# # # #         model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
# # # #         return processor, model
# # # #     except Exception as e:
# # # #         st.error(f"TrOCR load failed: {e}")
# # # #         return None, None

# # # # processor, model = load_trocr_model()

# # # # def run_trocr(pil_img):
# # # #     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
# # # #     with torch.no_grad():
# # # #         generated_ids = model.generate(pixel_values)
# # # #     generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
# # # #     return generated_text.strip()

# # # # # ----------------------------
# # # # # Streamlit UI
# # # # # ----------------------------
# # # # st.title("🚗 Automatic Number Plate Recognition (TrOCR + YOLO + Database)")

# # # # uploaded_file = st.file_uploader("Upload Vehicle Image or Video", type=["jpg", "jpeg", "png", "mp4"])

# # # # if uploaded_file:
# # # #     tfile = tempfile.NamedTemporaryFile(delete=False)
# # # #     tfile.write(uploaded_file.read())
# # # #     tfile.flush()
# # # #     file_path = tfile.name

# # # #     # Detect whether file is image or video
# # # #     if uploaded_file.type.startswith("image"):
# # # #         img = cv2.imread(file_path)
# # # #         if img is None:
# # # #             st.error("❌ Could not read the image. Try another file.")
# # # #             frames = []
# # # #         else:
# # # #             frames = [img]

# # # #     elif uploaded_file.type.startswith("video"):
# # # #         st.info("🎥 Processing video... extracting first frame.")
# # # #         cap = cv2.VideoCapture(file_path)
# # # #         success, frame = cap.read()
# # # #         cap.release()
# # # #         if not success:
# # # #             st.error("❌ Failed to read video file.")
# # # #             frames = []
# # # #         else:
# # # #             frames = [frame]
# # # #     else:
# # # #         st.error("Unsupported file type.")
# # # #         frames = []

# # # #     # ----------------------------
# # # #     # Detection Logic
# # # #     # ----------------------------
# # # #     for img in frames:
# # # #         img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
# # # #         results = yolo_model(img_rgb)
# # # #         df = load_db()
# # # #         detected_plates = []

# # # #         for box in results[0].boxes:
# # # #             conf = box.conf[0].item()
# # # #             if conf < THRESHOLD:
# # # #                 continue

# # # #             x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # # #             plate_img = img[y1:y2, x1:x2]

# # # #             if plate_img.size == 0:
# # # #                 continue

# # # #             # --- Blur detection ---
# # # #             gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # # #             laplacian_var = cv2.Laplacian(gray_plate, cv2.CV_64F).var()

# # # #             if laplacian_var < BLUR_THRESHOLD:
# # # #                 continue

# # # #             # --- Run TrOCR for clear plates ---
# # # #             pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # #             try:
# # # #                 plate_text = run_trocr(pil_plate)
# # # #             except Exception:
# # # #                 continue

# # # #             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # # #             if not plate_text:
# # # #                 continue

# # # #             # Determine status from database
# # # #             access_status = df.loc[df["plate"] == plate_text, "access"].values
# # # #             if len(access_status) > 0 and access_status[0].lower() == "yes":
# # # #                 status = "✅ ALLOWED"
# # # #                 color = (0, 255, 0)
# # # #             else:
# # # #                 status = "⚠️ ADD TO DATABASE"
# # # #                 color = (0, 255, 255)
# # # #                 st.warning(f"New Plate Detected: {plate_text}")
# # # #                 if st.button(f"Add {plate_text} to Database"):
# # # #                     save_to_db(plate_text, access="yes")
# # # #                     st.success(f"{plate_text} added successfully!")

# # # #             detected_plates.append((plate_text, status))
# # # #             cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
# # # #             cv2.putText(img, plate_text, (x1, y1 - 10),
# # # #                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

# # # #         # ----------------------------
# # # #         # Display Results
# # # #         # ----------------------------
# # # #         if len(detected_plates) > 0:
# # # #             st.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB),
# # # #                      caption="Detected Plates", use_container_width=True)
# # # #             st.subheader("Detected Plates:")
# # # #             for p, s in detected_plates:
# # # #                 st.write(f"**{p}** → {s}")
# # # #         else:
# # # #             st.info("No clear number plate detected in this frame.")

# # # # # ----------------------------
# # # # # Show Database
# # # # # ----------------------------
# # # # with st.expander("📄 Current Plate Database (click to expand)"):
# # # #     st.dataframe(load_db())




# # # import os
# # # import re
# # # import tempfile
# # # import pandas as pd
# # # import streamlit as st
# # # import cv2
# # # from ultralytics import YOLO
# # # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # from PIL import Image
# # # import torch

# # # # ----------------------------
# # # # Config
# # # # ----------------------------
# # # DB_FILE = "plate_database.csv"
# # # MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"
# # # THRESHOLD = 0.6
# # # BLUR_THRESHOLD = 120.0  # Minimum clarity required

# # # # ----------------------------
# # # # Database Functions
# # # # ----------------------------
# # # def load_db():
# # #     if os.path.exists(DB_FILE):
# # #         df = pd.read_csv(DB_FILE)
# # #         if "plate" not in df.columns or "access" not in df.columns:
# # #             df = pd.DataFrame(columns=["plate", "access"])
# # #             df.to_csv(DB_FILE, index=False)
# # #         return df
# # #     else:
# # #         df = pd.DataFrame(columns=["plate", "access"])
# # #         df.to_csv(DB_FILE, index=False)
# # #         return df

# # # def save_to_db(plate_number, access="yes"):
# # #     df = load_db()
# # #     if plate_number not in df["plate"].values:
# # #         df = pd.concat([df, pd.DataFrame({"plate": [plate_number], "access": [access]})], ignore_index=True)
# # #         df.to_csv(DB_FILE, index=False)

# # # # ----------------------------
# # # # Load Models
# # # # ----------------------------
# # # yolo_model = YOLO(MODEL_PATH)

# # # @st.cache_resource
# # # def load_trocr_model():
# # #     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# # #     model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
# # #     return processor, model

# # # processor, model = load_trocr_model()

# # # def run_trocr(pil_img):
# # #     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
# # #     with torch.no_grad():
# # #         generated_ids = model.generate(pixel_values)
# # #     return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

# # # # ----------------------------
# # # # Streamlit UI
# # # # ----------------------------
# # # st.title("🚗 Automatic Number Plate Recognition (TrOCR + YOLO + Database)")

# # # uploaded_file = st.file_uploader("Upload Vehicle Image or Video", type=["jpg","jpeg","png","mp4","avi","mov","mkv"])

# # # if uploaded_file:
# # #     tfile = tempfile.NamedTemporaryFile(delete=False)
# # #     tfile.write(uploaded_file.read())
# # #     tfile.flush()
# # #     file_path = tfile.name
# # #     df = load_db()
# # #     detected_plates_set = set()

# # #     # -------- Image Processing --------
# # #     if uploaded_file.type.startswith("image"):
# # #         img = cv2.imread(file_path)
# # #         if img is None:
# # #             st.error("❌ Could not read the image.")
# # #         else:
# # #             frames = [img]

# # #     # -------- Video Processing --------
# # #     elif uploaded_file.type.startswith("video"):
# # #         cap = cv2.VideoCapture(file_path)
# # #         stframe = st.empty()  # placeholder for live video

# # #         frame_skip = 2  # process every 3rd frame
# # #         frame_count = 0

# # #     while cap.isOpened():
# # #         success, frame = cap.read()
# # #         if not success:
# # #             break

# # #         frame_count += 1
# # #         if frame_count % frame_skip != 0:
# # #             continue

# # #         img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
# # #         results = yolo_model(img_rgb)

# # #         for box in results[0].boxes:
# # #             conf = box.conf[0].item()
# # #             if conf < THRESHOLD:
# # #                 continue

# # #             x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # #             plate_img = frame[y1:y2, x1:x2]
# # #             if plate_img.size == 0:
# # #                 continue

# # #             gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # #             if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
# # #                 continue

# # #             pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # #             try:
# # #                 plate_text = run_trocr(pil_plate)
# # #             except Exception:
# # #                 continue

# # #             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # #             if not plate_text:
# # #                 continue

# # #             access_status = df.loc[df["plate"] == plate_text, "access"].values
# # #             if len(access_status) > 0 and access_status[0].lower() == "yes":
# # #                 status = "✅ ALLOWED"
# # #                 color = (0, 255, 0)
# # #             else:
# # #                 status = "⚠️ ADD TO DATABASE"
# # #                 color = (0, 255, 255)
# # #                 save_to_db(plate_text, "yes")

# # #             detected_plates_set.add(f"{plate_text} → {status}")
# # #             cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
# # #             cv2.putText(frame, plate_text, (x1, y1 - 10),
# # #                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

# # #         stframe.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB", use_column_width=True)

# # #     cap.release()
# # #     st.success("✅ Video processing complete!")

# # # #     elif uploaded_file.type.startswith("video"):
# # # #         cap = cv2.VideoCapture(file_path)
# # # #         stframe = st.empty()  # placeholder for live video
# # # #         frames = []

# # # #         while cap.isOpened():
# # # #             success, frame = cap.read()
# # # #             if not success:
# # # #                 break

# # # #             img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
# # # #             results = yolo_model(img_rgb)

# # # #             for box in results[0].boxes:
# # # #                 conf = box.conf[0].item()
# # # #                 if conf < THRESHOLD:
# # # #                     continue

# # # #                 x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # # #                 plate_img = frame[y1:y2, x1:x2]
# # # #                 if plate_img.size == 0:
# # # #                     continue

# # # #                 gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # # #                 if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
# # # #                     continue

# # # #                 pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # #                 try:
# # # #                     plate_text = run_trocr(pil_plate)
# # # #                 except Exception:
# # # #                     continue

# # # #                 plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # # #                 if not plate_text:
# # # #                     continue

# # # #                 access_status = df.loc[df["plate"] == plate_text, "access"].values
# # # #                 if len(access_status) > 0 and access_status[0].lower() == "yes":
# # # #                     status = "✅ ALLOWED"
# # # #                     color = (0, 255, 0)
# # # #                 else:
# # # #                     status = "⚠️ ADD TO DATABASE"
# # # #                     color = (0, 255, 255)
# # # #                     save_to_db(plate_text, "yes")  # auto save new plates

# # # #                 detected_plates_set.add(f"{plate_text} → {status}")
# # # #                 cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
# # # #                 cv2.putText(frame, plate_text, (x1, y1 - 10),
# # # #                             cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

# # # #             stframe.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=True)

# # # #         cap.release()
# # # #         st.success("✅ Video processing complete!")

# # # #     # -------- Detection for Images --------
# # #     else:
# # #         frames = [cv2.imread(file_path)]

# # #     # -------- Process all frames/images for display --------
# # #     for img in frames:
# # #         img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
# # #         results = yolo_model(img_rgb)

# # #         for box in results[0].boxes:
# # #             conf = box.conf[0].item()
# # #             if conf < THRESHOLD:
# # #                 continue

# # #             x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # #             plate_img = img[y1:y2, x1:x2]
# # #             if plate_img.size == 0:
# # #                 continue

# # #             gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # #             if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
# # #                 continue

# # #             pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # #             try:
# # #                 plate_text = run_trocr(pil_plate)
# # #             except Exception:
# # #                 continue

# # #             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # #             if not plate_text:
# # #                 continue

# # #             access_status = df.loc[df["plate"] == plate_text, "access"].values
# # #             if len(access_status) > 0 and access_status[0].lower() == "yes":
# # #                 status = "✅ ALLOWED"
# # #                 color = (0, 255, 0)
# # #             else:
# # #                 status = "⚠️ ADD TO DATABASE"
# # #                 color = (0, 255, 255)
# # #                 save_to_db(plate_text, "yes")

# # #             detected_plates_set.add(f"{plate_text} → {status}")
# # #             cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
# # #             cv2.putText(img, plate_text, (x1, y1 - 10),
# # #                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

# # #         st.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), use_container_width=True)

# # #     st.subheader("Detected Plates:")
# # #     for p in detected_plates_set:
# # #         st.write(p)

# # # # ----------------------------
# # # # Show Database
# # # # ----------------------------
# # # with st.expander("📄 Current Plate Database (click to expand)"):
# # #     st.dataframe(load_db())





# import os
# import re
# import tempfile
# import pandas as pd
# import streamlit as st
# import cv2
# from ultralytics import YOLO
# from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# from PIL import Image
# import torch
# import sqlite3

# # ----------------------------
# # Config
# # ----------------------------
# DB_FILE = "vehicle_access_1.db"
# MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"
# THRESHOLD = 0.6
# BLUR_THRESHOLD = 120.0
# FRAME_SKIP = 50
# RESIZE_MAX = 640

# # ----------------------------
# # SQLite Database Functions
# # ----------------------------
# def init_db():
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS plates (
#             plate TEXT PRIMARY KEY,
#             access TEXT DEFAULT 'no'
#         )
#     """)
#     conn.commit()
#     conn.close()

# def check_plate(plate_number):
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("SELECT access FROM plates WHERE plate = ?", (plate_number,))
#     row = cursor.fetchone()
#     conn.close()
#     if row:
#         return row[0].lower()
#     return None  # Not in DB

# def add_plate(plate_number, access="no"):
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("INSERT OR IGNORE INTO plates (plate, access) VALUES (?, ?)", (plate_number, access))
#     conn.commit()
#     conn.close()

# def update_plate_access(plate_number, access):
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE plates SET access=? WHERE plate=?", (access, plate_number))
#     conn.commit()
#     conn.close()

# def get_all_plates():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT * FROM plates", conn)
#     conn.close()
#     return df

# init_db()

# # ----------------------------
# # Load Models
# # ----------------------------
# yolo_model = YOLO(MODEL_PATH)

# @st.cache_resource
# def load_trocr_model():
#     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
#     model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
#     return processor, model

# processor, model = load_trocr_model()

# def run_trocr(pil_img):
#     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
#     with torch.no_grad():
#         generated_ids = model.generate(pixel_values)
#     return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

# # ----------------------------
# # Plate Detection & OCR
# # ----------------------------
# recognized_cache = {}

# def detect_plates(img):
#     detected_plates_set = set()

#     height, width = img.shape[:2]
#     scale = RESIZE_MAX / max(height, width)
#     img_resized = cv2.resize(img, (int(width*scale), int(height*scale))) if scale < 1 else img.copy()

#     img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
#     results = yolo_model(img_rgb)

#     for box in results[0].boxes:
#         conf = box.conf[0].item()
#         if conf < THRESHOLD:
#             continue

#         x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
#         plate_img = img_resized[y1:y2, x1:x2]
#         if plate_img.size == 0:
#             continue

#         gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
#         if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
#             continue

#         pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
#         cache_key = (x1, y1, x2, y2)
#         plate_text = recognized_cache.get(cache_key)
#         if not plate_text:
#             try:
#                 plate_text = run_trocr(pil_plate)
#             except Exception:
#                 continue
#             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
#             recognized_cache[cache_key] = plate_text

#         if not plate_text:
#             continue

#         access_status = check_plate(plate_text)
#         if access_status == "yes":
#             status = "✅ ALLOWED"
#             color = (0, 255, 0)
#         elif access_status == "no":
#             status = "❌ NOT ALLOWED"
#             color = (0, 0, 255)
#         else:
#             status = "⚠️ NOT REGISTERED"
#             color = (0, 255, 255)
#             add_plate(plate_text, "no")  # Add to DB as default NOT ALLOWED

#         detected_plates_set.add((plate_text, status))

#         if scale < 1.0:
#             x1, y1, x2, y2 = int(x1/scale), int(y1/scale), int(x2/scale), int(y2/scale)

#         cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
#         cv2.putText(img, plate_text, (x1, y1 - 10),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

#     return img, detected_plates_set

# # ----------------------------
# # Streamlit UI
# # ----------------------------
# st.title("🚗 Automatic Number Plate Recognition (TrOCR + YOLO + SQL DB)")

# uploaded_file = st.file_uploader("Upload Vehicle Image or Video", type=["jpg","jpeg","png","mp4","avi","mov","mkv"])
# if uploaded_file:
#     tfile = tempfile.NamedTemporaryFile(delete=False)
#     tfile.write(uploaded_file.read())
#     tfile.flush()
#     file_path = tfile.name
#     detected_plates_total = set()

#     if uploaded_file.type.startswith("image"):
#         img = cv2.imread(file_path)
#         if img is None:
#             st.error("❌ Could not read the image.")
#         else:
#             processed_img, detected_plates = detect_plates(img)
#             st.image(cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB), use_column_width=True)
#             detected_plates_total.update(detected_plates)

#     elif uploaded_file.type.startswith("video"):
#         cap = cv2.VideoCapture(file_path)
#         stframe = st.empty()
#         frame_count = 0

#         while cap.isOpened():
#             success, frame = cap.read()
#             if not success:
#                 break

#             frame_count += 1
#             if frame_count % FRAME_SKIP != 0:
#                 continue

#             processed_frame, detected_plates = detect_plates(frame)
#             stframe.image(cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB), use_column_width=True)
#             detected_plates_total.update(detected_plates)

#         cap.release()
#         st.success("✅ Video processing complete!")

#     if detected_plates_total:
#         st.subheader("Detected Plates:")
#         for plate_text, status in detected_plates_total:
#             col1, col2 = st.columns([2,1])
#             col1.write(f"{plate_text}")
#             col2.write(status)

# # ----------------------------
# # Show Database with Update Buttons
# # ----------------------------
# st.subheader("📄 Current Plate Database")

# df = get_all_plates()
# for index, row in df.iterrows():
#     col1, col2, col3 = st.columns([3,1,2])
#     col1.write(row['plate'])
#     col2.write(row['access'].upper())
#     if col3.button("Toggle Access", key=f"{row['plate']}"):
#         new_access = "no" if row['access'] == "yes" else "yes"
#         update_plate_access(row['plate'], new_access)
#         st.experimental_rerun()










import os
import re
import tempfile
import sqlite3
from datetime import datetime
import pandas as pd

import streamlit as st
import cv2
from ultralytics import YOLO
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from PIL import Image
import torch

# ----------------------------
# Config
# ----------------------------
DB_FILE = "vehicle_access_1.db"
MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"
THRESHOLD = 0.6
BLUR_THRESHOLD = 120.0
FRAME_SKIP = 50
RESIZE_MAX = 640

# ----------------------------
# SQLite functions
# ----------------------------
def check_plate(plate_number):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT access FROM number_plates WHERE plate=?", (plate_number,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return row[0].lower()  # 'yes' or 'no'
    return None  # Not registered

def log_plate(plate_number, status):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO plate_logs (plate, status, timestamp) VALUES (?, ?, ?)",
                   (plate_number, status, timestamp))
    conn.commit()
    conn.close()

def add_plate_to_db(plate_number, access):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO number_plates (plate, access) VALUES (?, ?)",
                   (plate_number, access))
    conn.commit()
    conn.close()

# ----------------------------
# Load Models
# ----------------------------
yolo_model = YOLO(MODEL_PATH)

@st.cache_resource
def load_trocr_model():
    processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
    model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
    return processor, model

processor, model = load_trocr_model()

def run_trocr(pil_img):
    pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
    with torch.no_grad():
        generated_ids = model.generate(pixel_values)
    return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

# ----------------------------
# Plate detection function
# ----------------------------
recognized_cache = {}

def detect_plates(frame):
    detected_set = set()
    height, width = frame.shape[:2]
    scale = RESIZE_MAX / max(height, width)
    img_resized = cv2.resize(frame, (int(width*scale), int(height*scale))) if scale < 1 else frame.copy()

    img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
    results = yolo_model(img_rgb)

    for box in results[0].boxes:
        conf = box.conf[0].item()
        if conf < THRESHOLD:
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        plate_img = img_resized[y1:y2, x1:x2]
        if plate_img.size == 0:
            continue

        gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
        if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
            continue

        pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
        cache_key = (x1, y1, x2, y2)
        plate_text = recognized_cache.get(cache_key)
        if not plate_text:
            try:
                plate_text = run_trocr(pil_plate)
            except Exception:
                continue
            plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
            recognized_cache[cache_key] = plate_text

        if not plate_text:
            continue

        # ----------------------------
        # Check database & prompt user if unknown
        # ----------------------------
        access_status = check_plate(plate_text)
        if access_status is None:
            st.warning(f"Plate `{plate_text}` not found in database.")
            with st.expander(f"Add `{plate_text}` to database?"):
                access_choice = st.radio("Select access:", ["yes", "no"], key=f"access_{plate_text}")
                if st.button(f"Add {plate_text}", key=f"add_{plate_text}"):
                    add_plate_to_db(plate_text, access_choice)
                    st.success(f"✅ Plate `{plate_text}` added with access = {access_choice}")
                    access_status = access_choice  # update status

        # ----------------------------
        # Determine color & status
        # ----------------------------
        if access_status == "yes":
            status = "✅ ALLOWED"
            color = (0, 255, 0)
        elif access_status == "no":
            status = "❌ NOT ALLOWED"
            color = (0, 0, 255)
        else:
            status = "⚠️ NOT REGISTERED"
            color = (0, 255, 255)

        detected_set.add(f"{plate_text} → {status}")
        log_plate(plate_text, status)

        if scale < 1.0:
            x1, y1, x2, y2 = int(x1/scale), int(y1/scale), int(x2/scale), int(y2/scale)

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, plate_text, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    return frame, detected_set

# ----------------------------
# Streamlit UI
# ----------------------------
st.title("🚗 Vehicle Number Plate Recognition + Logging")

uploaded_file = st.file_uploader("Upload Video or Image", type=["mp4","avi","mov","mkv","jpg","png","jpeg"])

if uploaded_file:
    tfile = tempfile.NamedTemporaryFile(delete=False)
    tfile.write(uploaded_file.read())
    tfile.flush()
    file_path = tfile.name

    detected_total = set()

    # -------- Image --------
    if uploaded_file.type.startswith("image"):
        img = cv2.imread(file_path)
        if img is not None:
            processed_img, detected_plates = detect_plates(img)
            st.image(cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB), use_container_width=True)
            detected_total.update(detected_plates)

    # -------- Video --------
    elif uploaded_file.type.startswith("video"):
        cap = cv2.VideoCapture(file_path)
        stframe = st.empty()
        frame_count = 0

        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break

            frame_count += 1
            if frame_count % FRAME_SKIP != 0:
                continue

            processed_frame, detected_plates = detect_plates(frame)
            stframe.image(cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB), use_container_width=True)
            detected_total.update(detected_plates)

        cap.release()
        st.success("✅ Video processing complete!")

    if detected_total:
        st.subheader("Detected Plates and Status:")
        for item in detected_total:
            st.write(item)

# ----------------------------
# Show logs
# ----------------------------
with st.expander("📄 Detection Logs"):
    conn = sqlite3.connect(DB_FILE)
    logs_df = pd.read_sql_query("SELECT * FROM plate_logs ORDER BY timestamp DESC", conn)
    conn.close()
    st.dataframe(logs_df)
