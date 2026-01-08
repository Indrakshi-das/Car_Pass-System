# # # # # # import os
# # # # # # from pathlib import Path
# # # # # # import requests

# # # # # # # Set folder to save weights
# # # # # # HOME = Path("D:/car_number_plate")
# # # # # # weights_dir = HOME / "weights"
# # # # # # weights_dir.mkdir(parents=True, exist_ok=True)

# # # # # # # List of weight URLs
# # # # # # urls = [
# # # # # #     "https://github.com/WongKinYiu/yolov9/releases/download/v0.1/yolov9-c.pt",
# # # # # #     "https://github.com/WongKinYiu/yolov9/releases/download/v0.1/yolov9-e.pt",
# # # # # #     "https://github.com/WongKinYiu/yolov9/releases/download/v0.1/gelan-c.pt",
# # # # # #     "https://github.com/WongKinYiu/yolov9/releases/download/v0.1/gelan-e.pt",
# # # # # # ]

# # # # # # # Download each file
# # # # # # for url in urls:
# # # # # #     filename = weights_dir / url.split("/")[-1]
# # # # # #     if filename.exists():
# # # # # #         print(f"{filename.name} already exists, skipping.")
# # # # # #         continue

# # # # # #     print(f"Downloading {filename.name} ...")
# # # # # #     response = requests.get(url, stream=True)
# # # # # #     with open(filename, "wb") as f:
# # # # # #         for chunk in response.iter_content(chunk_size=1024):
# # # # # #             if chunk:
# # # # # #                 f.write(chunk)
# # # # # #     print(f"Saved {filename.name} to {weights_dir}")




# # # # # import os
# # # # # import re
# # # # # import tempfile
# # # # # import pandas as pd
# # # # # import streamlit as st
# # # # # import cv2
# # # # # import sqlite3
# # # # # from datetime import datetime
# # # # # from ultralytics import YOLO
# # # # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # # # from PIL import Image
# # # # # import torch
# # # # # import time

# # # # # # ----------------------------
# # # # # # Config
# # # # # # ----------------------------
# # # # # DB_FILE = "plate_database.db"
# # # # # MODEL_PATH = "yolov8n.pt"
# # # # # THRESHOLD = 0.6
# # # # # BLUR_THRESHOLD = 120.0  # Minimum clarity required
# # # # # FRAME_SKIP = 5  # process every Nth frame to save time

# # # # # # ----------------------------
# # # # # # SQLite Database Setup
# # # # # # ----------------------------
# # # # # def init_db():
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     c = conn.cursor()
# # # # #     c.execute("""
# # # # #         CREATE TABLE IF NOT EXISTS allowed_plates (
# # # # #             plate_number TEXT PRIMARY KEY
# # # # #         )
# # # # #     """)
# # # # #     c.execute("""
# # # # #         CREATE TABLE IF NOT EXISTS detection_logs (
# # # # #             id INTEGER PRIMARY KEY AUTOINCREMENT,
# # # # #             plate_number TEXT,
# # # # #             status TEXT,
# # # # #             timestamp TEXT
# # # # #         )
# # # # #     """)
# # # # #     conn.commit()
# # # # #     conn.close()

# # # # # def load_allowed_plates():
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     df = pd.read_sql_query("SELECT * FROM allowed_plates", conn)
# # # # #     conn.close()
# # # # #     return df

# # # # # def save_allowed_plate(plate_number):
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     c = conn.cursor()
# # # # #     c.execute("INSERT OR IGNORE INTO allowed_plates (plate_number) VALUES (?)", (plate_number,))
# # # # #     conn.commit()
# # # # #     conn.close()

# # # # # def is_plate_allowed(plate_number):
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     c = conn.cursor()
# # # # #     c.execute("SELECT 1 FROM allowed_plates WHERE plate_number=?", (plate_number,))
# # # # #     result = c.fetchone()
# # # # #     conn.close()
# # # # #     return result is not None

# # # # # def log_detection(plate_number, status):
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     c = conn.cursor()
# # # # #     c.execute(
# # # # #         "INSERT INTO detection_logs (plate_number, status, timestamp) VALUES (?, ?, ?)",
# # # # #         (plate_number, status, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
# # # # #     )
# # # # #     conn.commit()
# # # # #     conn.close()

# # # # # def load_logs():
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     df = pd.read_sql_query("SELECT * FROM detection_logs ORDER BY id DESC", conn)
# # # # #     conn.close()
# # # # #     return df

# # # # # # Initialize DB
# # # # # init_db()

# # # # # # ----------------------------
# # # # # # Load Models
# # # # # # ----------------------------
# # # # # yolo_model = YOLO(MODEL_PATH)

# # # # # @st.cache_resource
# # # # # def load_trocr_model():
# # # # #     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# # # # #     model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
# # # # #     return processor, model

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
# # # # # st.title("🎥 Automatic Number Plate Recognition from Video (TrOCR + SQLite DB)")

# # # # # uploaded_video = st.file_uploader("Upload Vehicle Video", type=["mp4", "avi", "mov", "mkv"])

# # # # # if uploaded_video:
# # # # #     tfile = tempfile.NamedTemporaryFile(delete=False)
# # # # #     tfile.write(uploaded_video.read())

# # # # #     st.info("🔍 Processing video... please wait.")
# # # # #     cap = cv2.VideoCapture(tfile.name)

# # # # #     frame_count = 0
# # # # #     detected_plates = set()
# # # # #     output_frames = []

# # # # #     while cap.isOpened():
# # # # #         ret, frame = cap.read()
# # # # #         if not ret:
# # # # #             break
# # # # #         frame_count += 1

# # # # #         # Process every Nth frame
# # # # #         if frame_count % FRAME_SKIP != 0:
# # # # #             continue

# # # # #         results = yolo_model(frame)
# # # # #         for box in results[0].boxes:
# # # # #             conf = box.conf[0].item()
# # # # #             if conf < THRESHOLD:
# # # # #                 continue

# # # # #             x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # # # #             plate_img = frame[y1:y2, x1:x2]

# # # # #             # --- Blur detection ---
# # # # #             gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # # # #             laplacian_var = cv2.Laplacian(gray_plate, cv2.CV_64F).var()
# # # # #             if laplacian_var < BLUR_THRESHOLD:
# # # # #                 continue  # skip hazy plate

# # # # #             # --- OCR recognition ---
# # # # #             pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # # #             try:
# # # # #                 plate_text = run_trocr(pil_plate)
# # # # #             except Exception:
# # # # #                 continue

# # # # #             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # # # #             if not plate_text:
# # # # #                 continue

# # # # #             # --- Check database ---
# # # # #             if is_plate_allowed(plate_text):
# # # # #                 status = "✅ ALLOWED"
# # # # #                 color = (0, 255, 0)
# # # # #             else:
# # # # #                 status = "⚠️ ADD TO DATABASE"
# # # # #                 color = (0, 255, 255)
# # # # #                 if plate_text not in detected_plates:
# # # # #                     st.warning(f"New Plate Detected: {plate_text}")
# # # # #                     if st.button(f"Add {plate_text} to Database"):
# # # # #                         save_allowed_plate(plate_text)
# # # # #                         st.success(f"{plate_text} added successfully!")

# # # # #             log_detection(plate_text, status)
# # # # #             detected_plates.add(plate_text)

# # # # #             # Draw on frame
# # # # #             cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
# # # # #             cv2.putText(frame, plate_text, (x1, y1 - 10),
# # # # #                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

# # # # #         # Resize for display
# # # # #         disp = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
# # # # #         output_frames.append(disp)

# # # # #     cap.release()

# # # # #     st.success(f"✅ Processing completed! Total unique plates detected: {len(detected_plates)}")

# # # # #     # Display first frame as preview
# # # # #     if output_frames:
# # # # #         st.image(output_frames[0], caption="Processed Video Frame (Preview)", use_container_width=True)

# # # # #     st.subheader("Detected Plates:")
# # # # #     for p in detected_plates:
# # # # #         st.write(f"**{p}**")

# # # # # # ----------------------------
# # # # # # Show Database and Logs
# # # # # # ----------------------------
# # # # # with st.expander("📄 Allowed Plates (SQLite DB)"):
# # # # #     st.dataframe(load_allowed_plates(), use_container_width=True)

# # # # # with st.expander("🕒 Detection Logs (SQLite DB)"):
# # # # #     st.dataframe(load_logs(), use_container_width=True)

# # # # #perfecttt code

# # # # import os
# # # # import re
# # # # import tempfile
# # # # import sqlite3
# # # # from datetime import datetime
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
# # # # DB_FILE = "vehicle_access_1.db"  # Your fresh DB
# # # # MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"
# # # # THRESHOLD = 0.6
# # # # BLUR_THRESHOLD = 120.0
# # # # FRAME_SKIP = 50
# # # # RESIZE_MAX = 640

# # # # # ----------------------------
# # # # # SQLite functions
# # # # # ----------------------------
# # # # def check_plate(plate_number):
# # # #     conn = sqlite3.connect(DB_FILE)
# # # #     cursor = conn.cursor()
# # # #     cursor.execute("SELECT access FROM number_plates WHERE plate=?", (plate_number,))
# # # #     row = cursor.fetchone()
# # # #     conn.close()
# # # #     if row:
# # # #         return row[0].lower()  # 'yes' or 'no'
# # # #     return None  # Not registered

# # # # def log_plate(plate_number, status):
# # # #     timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
# # # #     conn = sqlite3.connect(DB_FILE)
# # # #     cursor = conn.cursor()
# # # #     cursor.execute("INSERT INTO plate_logs (plate, status, timestamp) VALUES (?, ?, ?)",
# # # #                    (plate_number, status, timestamp))
# # # #     conn.commit()
# # # #     conn.close()

# # # # # ----------------------------
# # # # # Load Models
# # # # # ----------------------------
# # # # yolo_model = YOLO(MODEL_PATH)

# # # # @st.cache_resource
# # # # def load_trocr_model():
# # # #     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# # # #     model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
# # # #     return processor, model

# # # # processor, model = load_trocr_model()

# # # # def run_trocr(pil_img):
# # # #     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
# # # #     with torch.no_grad():
# # # #         generated_ids = model.generate(pixel_values)
# # # #     return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

# # # # # ----------------------------
# # # # # Plate detection function
# # # # # ----------------------------
# # # # recognized_cache = {}

# # # # def detect_plates(frame):
# # # #     detected_set = set()
# # # #     height, width = frame.shape[:2]
# # # #     scale = RESIZE_MAX / max(height, width)
# # # #     img_resized = cv2.resize(frame, (int(width*scale), int(height*scale))) if scale < 1 else frame.copy()

# # # #     img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
# # # #     results = yolo_model(img_rgb)

# # # #     for box in results[0].boxes:
# # # #         conf = box.conf[0].item()
# # # #         if conf < THRESHOLD:
# # # #             continue

# # # #         x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # # #         plate_img = img_resized[y1:y2, x1:x2]
# # # #         if plate_img.size == 0:
# # # #             continue

# # # #         gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # # #         if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
# # # #             continue

# # # #         pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # #         cache_key = (x1, y1, x2, y2)
# # # #         plate_text = recognized_cache.get(cache_key)
# # # #         if not plate_text:
# # # #             try:
# # # #                 plate_text = run_trocr(pil_plate)
# # # #             except Exception:
# # # #                 continue
# # # #             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # # #             recognized_cache[cache_key] = plate_text

# # # #         if not plate_text:
# # # #             continue

# # # #         access_status = check_plate(plate_text)
# # # #         if access_status == "yes":
# # # #             status = "✅ ALLOWED"
# # # #             color = (0, 255, 0)
# # # #         elif access_status == "no":
# # # #             status = "❌ NOT ALLOWED"
# # # #             color = (0, 0, 255)
# # # #         else:
# # # #             status = "⚠️ NOT REGISTERED"
# # # #             color = (0, 255, 255)

# # # #         detected_set.add(f"{plate_text} → {status}")
# # # #         log_plate(plate_text, status)

# # # #         if scale < 1.0:
# # # #             x1, y1, x2, y2 = int(x1/scale), int(y1/scale), int(x2/scale), int(y2/scale)

# # # #         cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
# # # #         cv2.putText(frame, plate_text, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

# # # #     return frame, detected_set

# # # # # ----------------------------
# # # # # Streamlit UI
# # # # # ----------------------------
# # # # st.title("🚗 Vehicle Number Plate Recognition + Logging")

# # # # uploaded_file = st.file_uploader("Upload Video or Image", type=["mp4","avi","mov","mkv","jpg","png","jpeg"])

# # # # if uploaded_file:
# # # #     tfile = tempfile.NamedTemporaryFile(delete=False)
# # # #     tfile.write(uploaded_file.read())
# # # #     tfile.flush()
# # # #     file_path = tfile.name

# # # #     detected_total = set()

# # # #     # -------- Image --------
# # # #     if uploaded_file.type.startswith("image"):
# # # #         img = cv2.imread(file_path)
# # # #         if img is not None:
# # # #             processed_img, detected_plates = detect_plates(img)
# # # #             # st.image(cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB), use_column_width=True)
# # # #             st.image(cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB), use_container_width=True)

# # # #             detected_total.update(detected_plates)

# # # #     # -------- Video --------
# # # #     elif uploaded_file.type.startswith("video"):
# # # #         cap = cv2.VideoCapture(file_path)
# # # #         stframe = st.empty()
# # # #         frame_count = 0

# # # #         while cap.isOpened():
# # # #             success, frame = cap.read()
# # # #             if not success:
# # # #                 break

# # # #             frame_count += 1
# # # #             if frame_count % FRAME_SKIP != 0:
# # # #                 continue

# # # #             processed_frame, detected_plates = detect_plates(frame)
# # # #             # stframe.image(cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB), use_column_width=True)
# # # #             stframe.image(cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB), use_container_width=True)

# # # #             detected_total.update(detected_plates)

# # # #         cap.release()
# # # #         st.success("✅ Video processing complete!")

# # # #     if detected_total:
# # # #         st.subheader("Detected Plates and Status:")
# # # #         for item in detected_total:
# # # #             st.write(item)

# # # # # ----------------------------
# # # # # Show logs
# # # # # ----------------------------
# # # # with st.expander("📄 Detection Logs"):
# # # #     conn = sqlite3.connect(DB_FILE)
# # # #     logs_df = pd.read_sql_query("SELECT * FROM plate_logs ORDER BY timestamp DESC", conn)
# # # #     conn.close()
# # # #     st.dataframe(logs_df)












# # # # # import os
# # # # # import re
# # # # # import tempfile
# # # # # import sqlite3
# # # # # from datetime import datetime, timedelta
# # # # # import pandas as pd

# # # # # import streamlit as st
# # # # # import cv2
# # # # # from ultralytics import YOLO
# # # # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # # # from PIL import Image
# # # # # import torch

# # # # # # ----------------------------
# # # # # # Config
# # # # # # ----------------------------
# # # # # DB_FILE = "vehicle_access_1.db"
# # # # # MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"
# # # # # THRESHOLD = 0.6
# # # # # BLUR_THRESHOLD = 120.0
# # # # # FRAME_SKIP = 50
# # # # # RESIZE_MAX = 640
# # # # # COOLDOWN_MINUTES = 1  # detect same plate only once per minute

# # # # # # ----------------------------
# # # # # # SQLite functions
# # # # # # ----------------------------
# # # # # def check_plate(plate_number):
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     cursor = conn.cursor()
# # # # #     cursor.execute("SELECT access FROM number_plates WHERE plate=?", (plate_number,))
# # # # #     row = cursor.fetchone()
# # # # #     conn.close()
# # # # #     if row:
# # # # #         return row[0].lower()  # 'yes' or 'no'
# # # # #     return None

# # # # # def log_plate(plate_number, status):
# # # # #     timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     cursor = conn.cursor()
# # # # #     cursor.execute("INSERT INTO plate_logs (plate, status, timestamp) VALUES (?, ?, ?)",
# # # # #                    (plate_number, status, timestamp))
# # # # #     conn.commit()
# # # # #     conn.close()

# # # # # # ----------------------------
# # # # # # Load Models
# # # # # # ----------------------------
# # # # # yolo_model = YOLO(MODEL_PATH)

# # # # # @st.cache_resource
# # # # # def load_trocr_model():
# # # # #     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# # # # #     model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
# # # # #     return processor, model

# # # # # processor, model = load_trocr_model()

# # # # # def run_trocr(pil_img):
# # # # #     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
# # # # #     with torch.no_grad():
# # # # #         generated_ids = model.generate(pixel_values)
# # # # #     return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

# # # # # # ----------------------------
# # # # # # Plate detection
# # # # # # ----------------------------
# # # # # recognized_cache = {}
# # # # # last_detected_time = {}  # cooldown tracker

# # # # # def detect_plates(frame):
# # # # #     detected_set = set()
# # # # #     height, width = frame.shape[:2]
# # # # #     scale = RESIZE_MAX / max(height, width)
# # # # #     img_resized = cv2.resize(frame, (int(width*scale), int(height*scale))) if scale < 1 else frame.copy()

# # # # #     img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
# # # # #     results = yolo_model(img_rgb)

# # # # #     for box in results[0].boxes:
# # # # #         conf = box.conf[0].item()
# # # # #         if conf < THRESHOLD:
# # # # #             continue

# # # # #         x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # # # #         plate_img = img_resized[y1:y2, x1:x2]
# # # # #         if plate_img.size == 0:
# # # # #             continue

# # # # #         gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # # # #         if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
# # # # #             continue

# # # # #         pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # # #         cache_key = (x1, y1, x2, y2)
# # # # #         plate_text = recognized_cache.get(cache_key)
# # # # #         if not plate_text:
# # # # #             try:
# # # # #                 plate_text = run_trocr(pil_plate)
# # # # #             except Exception:
# # # # #                 continue
# # # # #             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # # # #             recognized_cache[cache_key] = plate_text

# # # # #         if not plate_text:
# # # # #             continue

# # # # #         # cooldown check
# # # # #         now = datetime.now()
# # # # #         last_time = last_detected_time.get(plate_text)
# # # # #         if last_time and now - last_time < timedelta(minutes=COOLDOWN_MINUTES):
# # # # #             continue  # skip repeated detection within cooldown window
# # # # #         last_detected_time[plate_text] = now

# # # # #         access_status = check_plate(plate_text)
# # # # #         if access_status == "yes":
# # # # #             status = "✅ ALLOWED"
# # # # #             color = (0, 255, 0)
# # # # #         elif access_status == "no":
# # # # #             status = "❌ NOT ALLOWED"
# # # # #             color = (0, 0, 255)
# # # # #         else:
# # # # #             status = "⚠️ NOT REGISTERED"
# # # # #             color = (0, 255, 255)

# # # # #         detected_set.add(f"{plate_text} → {status}")
# # # # #         log_plate(plate_text, status)

# # # # #         if scale < 1.0:
# # # # #             x1, y1, x2, y2 = int(x1/scale), int(y1/scale), int(x2/scale), int(y2/scale)

# # # # #         cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
# # # # #         cv2.putText(frame, plate_text, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

# # # # #     return frame, detected_set

# # # # # # ----------------------------
# # # # # # Streamlit UI
# # # # # # ----------------------------
# # # # # st.title("🚗 Vehicle Number Plate Recognition + Logging (1-min Cooldown)")

# # # # # uploaded_file = st.file_uploader("Upload Video or Image", type=["mp4","avi","mov","mkv","jpg","png","jpeg"])

# # # # # if uploaded_file:
# # # # #     tfile = tempfile.NamedTemporaryFile(delete=False)
# # # # #     tfile.write(uploaded_file.read())
# # # # #     tfile.flush()
# # # # #     file_path = tfile.name

# # # # #     detected_total = set()

# # # # #     # -------- Image --------
# # # # #     if uploaded_file.type.startswith("image"):
# # # # #         img = cv2.imread(file_path)
# # # # #         if img is not None:
# # # # #             processed_img, detected_plates = detect_plates(img)
# # # # #             st.image(cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB), use_container_width=True)
# # # # #             detected_total.update(detected_plates)

# # # # #     # -------- Video --------
# # # # #     elif uploaded_file.type.startswith("video"):
# # # # #         cap = cv2.VideoCapture(file_path)
# # # # #         stframe = st.empty()
# # # # #         frame_count = 0

# # # # #         while cap.isOpened():
# # # # #             success, frame = cap.read()
# # # # #             if not success:
# # # # #                 break

# # # # #             frame_count += 1
# # # # #             if frame_count % FRAME_SKIP != 0:
# # # # #                 continue

# # # # #             processed_frame, detected_plates = detect_plates(frame)
# # # # #             stframe.image(cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB), use_container_width=True)
# # # # #             detected_total.update(detected_plates)

# # # # #         cap.release()
# # # # #         st.success("✅ Video processing complete!")

# # # # #     if detected_total:
# # # # #         st.subheader("Detected Plates and Status:")
# # # # #         for item in detected_total:
# # # # #             st.write(item)

# # # # # # ----------------------------
# # # # # # Show logs
# # # # # # ----------------------------
# # # # # with st.expander("📄 Detection Logs"):
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     logs_df = pd.read_sql_query("SELECT * FROM plate_logs ORDER BY timestamp DESC", conn)
# # # # #     conn.close()
# # # # #     st.dataframe(logs_df)











# # # # # import os
# # # # # import re
# # # # # import tempfile
# # # # # import sqlite3
# # # # # from datetime import datetime, timedelta
# # # # # import pandas as pd

# # # # # import streamlit as st
# # # # # import cv2
# # # # # from ultralytics import YOLO
# # # # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # # # from PIL import Image
# # # # # import torch
# # # # # import numpy as np

# # # # # # ----------------------------
# # # # # # Config
# # # # # # ----------------------------
# # # # # DB_FILE = "vehicle_access_1.db"
# # # # # MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"
# # # # # THRESHOLD = 0.6
# # # # # BLUR_THRESHOLD = 120.0
# # # # # FRAME_SKIP = 50
# # # # # RESIZE_MAX = 640
# # # # # COOLDOWN_MINUTES = 1  # detect same plate only once per minute

# # # # # # ----------------------------
# # # # # # SQLite functions
# # # # # # ----------------------------
# # # # # def check_plate(plate_number):
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     cursor = conn.cursor()
# # # # #     cursor.execute("SELECT access FROM number_plates WHERE plate=?", (plate_number,))
# # # # #     row = cursor.fetchone()
# # # # #     conn.close()
# # # # #     if row:
# # # # #         return row[0].lower()  # 'yes' or 'no'
# # # # #     return None

# # # # # def log_plate(plate_number, status):
# # # # #     timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     cursor = conn.cursor()
# # # # #     cursor.execute(
# # # # #         "INSERT INTO plate_logs (plate, status, timestamp) VALUES (?, ?, ?)",
# # # # #         (plate_number, status, timestamp),
# # # # #     )
# # # # #     conn.commit()
# # # # #     conn.close()

# # # # # # ----------------------------
# # # # # # Load Models
# # # # # # ----------------------------
# # # # # yolo_model = YOLO(MODEL_PATH)

# # # # # @st.cache_resource
# # # # # def load_trocr_model():
# # # # #     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# # # # #     model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
# # # # #     return processor, model

# # # # # processor, model = load_trocr_model()

# # # # # def run_trocr(pil_img):
# # # # #     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
# # # # #     with torch.no_grad():
# # # # #         generated_ids = model.generate(pixel_values)
# # # # #     return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

# # # # # # ----------------------------
# # # # # # Plate detection
# # # # # # ----------------------------
# # # # # recognized_cache = {}
# # # # # last_detected_time = {}  # cooldown tracker

# # # # # def detect_plates(frame):
# # # # #     detected_set = set()
# # # # #     height, width = frame.shape[:2]
# # # # #     scale = RESIZE_MAX / max(height, width)
# # # # #     img_resized = (
# # # # #         cv2.resize(frame, (int(width * scale), int(height * scale)))
# # # # #         if scale < 1
# # # # #         else frame.copy()
# # # # #     )

# # # # #     img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
# # # # #     results = yolo_model(img_rgb)

# # # # #     for box in results[0].boxes:
# # # # #         conf = box.conf[0].item()
# # # # #         if conf < THRESHOLD:
# # # # #             continue

# # # # #         x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # # # #         plate_img = img_resized[y1:y2, x1:x2]
# # # # #         if plate_img.size == 0:
# # # # #             continue

# # # # #         gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # # # #         if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
# # # # #             continue

# # # # #         pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # # #         cache_key = (x1, y1, x2, y2)
# # # # #         plate_text = recognized_cache.get(cache_key)
# # # # #         if not plate_text:
# # # # #             try:
# # # # #                 plate_text = run_trocr(pil_plate)
# # # # #             except Exception:
# # # # #                 continue
# # # # #             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # # # #             recognized_cache[cache_key] = plate_text

# # # # #         if not plate_text:
# # # # #             continue

# # # # #         # cooldown check
# # # # #         now = datetime.now()
# # # # #         last_time = last_detected_time.get(plate_text)
# # # # #         if last_time and now - last_time < timedelta(minutes=COOLDOWN_MINUTES):
# # # # #             continue  # skip repeated detection within cooldown window
# # # # #         last_detected_time[plate_text] = now

# # # # #         # Check access in DB
# # # # #         access_status = check_plate(plate_text)
# # # # #         if access_status == "yes":
# # # # #             status_text = "ALLOWED ✅"
# # # # #             color = (0, 255, 0)
# # # # #         elif access_status == "no":
# # # # #             status_text = "NOT ALLOWED ❌"
# # # # #             color = (0, 0, 255)
# # # # #         else:
# # # # #             status_text = "NOT REGISTERED ⚠️"
# # # # #             color = (0, 255, 255)

# # # # #         detected_set.add(f"{plate_text} → {status_text}")
# # # # #         log_plate(plate_text, status_text)

# # # # #         # Adjust for original scale
# # # # #         if scale < 1.0:
# # # # #             x1, y1, x2, y2 = (
# # # # #                 int(x1 / scale),
# # # # #                 int(y1 / scale),
# # # # #                 int(x2 / scale),
# # # # #                 int(y2 / scale),
# # # # #             )

# # # # #         # Draw rectangle
# # # # #         cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

# # # # #         # Draw background for text (for visibility)
# # # # #         (tw, th), _ = cv2.getTextSize(plate_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
# # # # #         cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 5, y1), color, -1)
# # # # #         cv2.putText(
# # # # #             frame, plate_text, (x1 + 2, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2
# # # # #         )

# # # # #         # Draw status below bounding box
# # # # #         (sw, sh), _ = cv2.getTextSize(status_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
# # # # #         cv2.rectangle(frame, (x1, y2), (x1 + sw + 5, y2 + sh + 10), color, -1)
# # # # #         cv2.putText(
# # # # #             frame,
# # # # #             status_text,
# # # # #             (x1 + 2, y2 + sh),
# # # # #             cv2.FONT_HERSHEY_SIMPLEX,
# # # # #             0.8,
# # # # #             (0, 0, 0),
# # # # #             2,
# # # # #         )

# # # # #     return frame, detected_set

# # # # # # ----------------------------
# # # # # # Streamlit UI
# # # # # # ----------------------------
# # # # # st.title("🚗 Vehicle Number Plate Recognition + Access Status (Live Display)")

# # # # # uploaded_file = st.file_uploader(
# # # # #     "Upload Video or Image", type=["mp4", "avi", "mov", "mkv", "jpg", "png", "jpeg"]
# # # # # )

# # # # # if uploaded_file:
# # # # #     tfile = tempfile.NamedTemporaryFile(delete=False)
# # # # #     tfile.write(uploaded_file.read())
# # # # #     tfile.flush()
# # # # #     file_path = tfile.name

# # # # #     detected_total = set()

# # # # #     # -------- Image --------
# # # # #     if uploaded_file.type.startswith("image"):
# # # # #         img = cv2.imread(file_path)
# # # # #         if img is not None:
# # # # #             processed_img, detected_plates = detect_plates(img)
# # # # #             st.image(cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB), use_container_width=True)
# # # # #             detected_total.update(detected_plates)

# # # # #     # -------- Video --------
# # # # #     elif uploaded_file.type.startswith("video"):
# # # # #         cap = cv2.VideoCapture(file_path)
# # # # #         stframe = st.empty()
# # # # #         frame_count = 0

# # # # #         while cap.isOpened():
# # # # #             success, frame = cap.read()
# # # # #             if not success:
# # # # #                 break

# # # # #             frame_count += 1
# # # # #             if frame_count % FRAME_SKIP != 0:
# # # # #                 continue

# # # # #             processed_frame, detected_plates = detect_plates(frame)
# # # # #             stframe.image(cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB), use_container_width=True)
# # # # #             detected_total.update(detected_plates)

# # # # #         cap.release()
# # # # #         st.success("✅ Video processing complete!")

# # # # #     if detected_total:
# # # # #         st.subheader("Detected Plates and Status:")
# # # # #         for item in detected_total:
# # # # #             st.write(item)

# # # # # # ----------------------------
# # # # # # Show logs
# # # # # # ----------------------------
# # # # # with st.expander("📄 Detection Logs"):
# # # # #     conn = sqlite3.connect(DB_FILE)
# # # # #     logs_df = pd.read_sql_query(
# # # # #         "SELECT * FROM plate_logs ORDER BY timestamp DESC", conn
# # # # #     )
# # # # #     conn.close()
# # # # #     st.dataframe(logs_df)


# # # # actuallll perfect code

# # # # import os
# # # # import re
# # # # import tempfile
# # # # import sqlite3
# # # # from datetime import datetime, timedelta
# # # # import pandas as pd

# # # # import streamlit as st
# # # # import cv2
# # # # from ultralytics import YOLO
# # # # from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# # # # from PIL import Image
# # # # import torch
# # # # import numpy as np

# # # # # ----------------------------
# # # # # Config
# # # # # ----------------------------
# # # # DB_FILE = "vehicle_access_1.db"
# # # # MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"
# # # # THRESHOLD = 0.6
# # # # BLUR_THRESHOLD = 120.0
# # # # FRAME_SKIP = 50
# # # # RESIZE_MAX = 640
# # # # COOLDOWN_MINUTES = 1  # detect same plate only once per minute

# # # # # ----------------------------
# # # # # SQLite functions
# # # # # ----------------------------
# # # # def check_plate(plate_number):
# # # #     conn = sqlite3.connect(DB_FILE)
# # # #     cursor = conn.cursor()
# # # #     cursor.execute("SELECT access FROM number_plates WHERE plate=?", (plate_number,))
# # # #     row = cursor.fetchone()
# # # #     conn.close()
# # # #     if row:
# # # #         return row[0].lower()  # 'yes' or 'no'
# # # #     return None

# # # # def log_plate(plate_number, status):
# # # #     timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
# # # #     conn = sqlite3.connect(DB_FILE)
# # # #     cursor = conn.cursor()
# # # #     cursor.execute(
# # # #         "INSERT INTO plate_logs (plate, status, timestamp) VALUES (?, ?, ?)",
# # # #         (plate_number, status, timestamp),
# # # #     )
# # # #     conn.commit()
# # # #     conn.close()

# # # # # ----------------------------
# # # # # Load Models
# # # # # ----------------------------
# # # # yolo_model = YOLO(MODEL_PATH)

# # # # @st.cache_resource
# # # # def load_trocr_model():
# # # #     processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# # # #     model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")
# # # #     return processor, model

# # # # processor, model = load_trocr_model()

# # # # def run_trocr(pil_img):
# # # #     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
# # # #     with torch.no_grad():
# # # #         generated_ids = model.generate(pixel_values)
# # # #     return processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

# # # # # ----------------------------
# # # # # Plate detection
# # # # # ----------------------------
# # # # recognized_cache = {}
# # # # last_detected_time = {}  # cooldown tracker

# # # # def detect_plates(frame):
# # # #     detected_set = set()
# # # #     height, width = frame.shape[:2]
# # # #     scale = RESIZE_MAX / max(height, width)
# # # #     img_resized = (
# # # #         cv2.resize(frame, (int(width * scale), int(height * scale)))
# # # #         if scale < 1
# # # #         else frame.copy()
# # # #     )

# # # #     img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
# # # #     results = yolo_model(img_rgb)

# # # #     for box in results[0].boxes:
# # # #         conf = box.conf[0].item()
# # # #         if conf < THRESHOLD:
# # # #             continue

# # # #         x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
# # # #         plate_img = img_resized[y1:y2, x1:x2]
# # # #         if plate_img.size == 0:
# # # #             continue

# # # #         gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# # # #         if cv2.Laplacian(gray_plate, cv2.CV_64F).var() < BLUR_THRESHOLD:
# # # #             continue

# # # #         pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
# # # #         cache_key = (x1, y1, x2, y2)
# # # #         plate_text = recognized_cache.get(cache_key)
# # # #         if not plate_text:
# # # #             try:
# # # #                 plate_text = run_trocr(pil_plate)
# # # #             except Exception:
# # # #                 continue
# # # #             plate_text = re.sub(r"[^A-Z0-9]", "", plate_text.upper())
# # # #             recognized_cache[cache_key] = plate_text

# # # #         if not plate_text:
# # # #             continue

# # # #         # cooldown check
# # # #         now = datetime.now()
# # # #         last_time = last_detected_time.get(plate_text)
# # # #         if last_time and now - last_time < timedelta(minutes=COOLDOWN_MINUTES):
# # # #             continue
# # # #         last_detected_time[plate_text] = now

# # # #         # Check access in DB
# # # #         access_status = check_plate(plate_text)
# # # #         if access_status == "yes":
# # # #             status_text = "ALLOWED"
# # # #             color = (0, 255, 0)
# # # #         elif access_status == "no":
# # # #             status_text = "NOT ALLOWED"
# # # #             color = (0, 0, 255)
# # # #         else:
# # # #             status_text = "NOT REGISTERED"
# # # #             color = (0, 255, 255)

# # # #         detected_set.add(f"{plate_text} → {status_text}")
# # # #         log_plate(plate_text, status_text)

# # # #         # Adjust for original scale
# # # #         if scale < 1.0:
# # # #             x1, y1, x2, y2 = (
# # # #                 int(x1 / scale),
# # # #                 int(y1 / scale),
# # # #                 int(x2 / scale),
# # # #                 int(y2 / scale),
# # # #             )

# # # #         # Draw rectangle
# # # #         cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

# # # #         # Draw background for plate text
# # # #         (tw, th), _ = cv2.getTextSize(plate_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
# # # #         cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 5, y1), color, -1)
# # # #         cv2.putText(
# # # #             frame, plate_text, (x1 + 2, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2
# # # #         )

# # # #         # Draw background + status text
# # # #         (sw, sh), _ = cv2.getTextSize(status_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
# # # #         cv2.rectangle(frame, (x1, y2), (x1 + sw + 5, y2 + sh + 10), color, -1)
# # # #         cv2.putText(
# # # #             frame,
# # # #             status_text,
# # # #             (x1 + 2, y2 + sh),
# # # #             cv2.FONT_HERSHEY_SIMPLEX,
# # # #             0.8,
# # # #             (0, 0, 0),
# # # #             2,
# # # #         )

# # # #     return frame, detected_set

# # # # # ----------------------------
# # # # # Streamlit UI
# # # # # ----------------------------
# # # # st.title("🚗 Vehicle Number Plate Recognition + Access Status (Live Display)")

# # # # uploaded_file = st.file_uploader(
# # # #     "Upload Video or Image", type=["mp4", "avi", "mov", "mkv", "jpg", "png", "jpeg"]
# # # # )

# # # # if uploaded_file:
# # # #     tfile = tempfile.NamedTemporaryFile(delete=False)
# # # #     tfile.write(uploaded_file.read())
# # # #     tfile.flush()
# # # #     file_path = tfile.name

# # # #     detected_total = set()

# # # #     # -------- Image --------
# # # #     if uploaded_file.type.startswith("image"):
# # # #         img = cv2.imread(file_path)
# # # #         if img is not None:
# # # #             processed_img, detected_plates = detect_plates(img)
# # # #             st.image(cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB), use_container_width=True)
# # # #             detected_total.update(detected_plates)

# # # #     # -------- Video --------
# # # #     elif uploaded_file.type.startswith("video"):
# # # #         cap = cv2.VideoCapture(file_path)
# # # #         stframe = st.empty()
# # # #         frame_count = 0

# # # #         while cap.isOpened():
# # # #             success, frame = cap.read()
# # # #             if not success:
# # # #                 break

# # # #             frame_count += 1
# # # #             if frame_count % FRAME_SKIP != 0:
# # # #                 continue

# # # #             processed_frame, detected_plates = detect_plates(frame)
# # # #             stframe.image(cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB), use_container_width=True)
# # # #             detected_total.update(detected_plates)

# # # #         cap.release()
# # # #         st.success("✅ Video processing complete!")

# # # #     if detected_total:
# # # #         st.subheader("Detected Plates and Status:")
# # # #         for item in detected_total:
# # # #             st.write(item)

# # # # # ----------------------------
# # # # # Show logs
# # # # # ----------------------------
# # # # with st.expander("📄 Detection Logs"):
# # # #     conn = sqlite3.connect(DB_FILE)
# # # #     logs_df = pd.read_sql_query(
# # # #         "SELECT * FROM plate_logs ORDER BY timestamp DESC", conn
# # # #     )
# # # #     conn.close()
# # # #     st.dataframe(logs_df)




# # import cv2
# # import asyncio
# # import json
# # import struct
# # import pickle
# # import socket
# # from fastapi import FastAPI, WebSocket
# # from websockets.exceptions import ConnectionClosed

# # # --- Import your ML detection ---
# # # from main import detect_plate_number
# # from detection_model import detect_plate_number


# # app = FastAPI()

# # # Camera server (এখানে client_camera.py connect হবে)
# # HOST = "0.0.0.0"     # all network allowed
# # PORT = 9999          # client camera stream port

# # # This will store last processed frame
# # latest_frame = None


# # # =============================
# # #  FRAME RECEIVER (TCP SOCKET)
# # # =============================
# # async def frame_receiver():
# #     global latest_frame

# #     server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# #     server_socket.bind((HOST, PORT))
# #     server_socket.listen(1)

# #     print(f"📥 Waiting for camera client on port {PORT}...")
# #     conn, addr = server_socket.accept()
# #     print("📡 Camera Connected:", addr)

# #     data = b""
# #     payload_size = struct.calcsize("Q")

# #     while True:
# #         # Receive frame size
# #         while len(data) < payload_size:
# #             packet = conn.recv(4096)
# #             if not packet:
# #                 break
# #             data += packet

# #         packed_msg_size = data[:payload_size]
# #         data = data[payload_size:]
# #         msg_size = struct.unpack("Q", packed_msg_size)[0]

# #         # Receive frame data
# #         while len(data) < msg_size:
# #             data += conn.recv(4096)

# #         frame_data = data[:msg_size]
# #         data = data[msg_size:]

# #         # Deserialize frame
# #         frame = pickle.loads(frame_data)

# #         # Process with YOLO
# #         processed, plate = detect_plate_number(frame)

# #         # Save processed frame
# #         latest_frame = (processed, plate)

# #         await asyncio.sleep(0.01)


# # # Start background receiving task
# # @app.on_event("startup")
# # async def start_background_tasks():
# #     asyncio.create_task(frame_receiver())


# # # =============================
# # #  WEBSOCKET → FRONTEND
# # # =============================
# # @app.websocket("/ws")
# # async def video_stream(ws: WebSocket):

# #     await ws.accept()
# #     print("Frontend connected")

# #     try:
# #         while True:
# #             if latest_frame is None:
# #                 await asyncio.sleep(0.05)
# #                 continue

# #             frame, plate = latest_frame

# #             # Send plate text JSON
# #             if plate:
# #                 await ws.send_text(json.dumps({"plate": plate}))

# #             # Send processed frame
# #             ret, buffer = cv2.imencode(".jpg", frame)
# #             await ws.send_bytes(buffer.tobytes())

# #             await asyncio.sleep(0.03)

# #     except (ConnectionClosed, Exception):
# #         print("Frontend Disconnected")



# # import cv2
# # import asyncio
# # import json
# # import struct
# # import pickle
# # import socket
# # from fastapi import FastAPI, WebSocket
# # from fastapi.middleware.cors import CORSMiddleware
# # from detection_model import detect_plate_number   # YOLO detection

# # app = FastAPI()

# # # CORS FIX
# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["*"],   # ALL frontend allowed
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )

# # HOST = "0.0.0.0"  
# # PORT = 9999        
# # latest_frame = None   # Store last frame

# # # ==========================
# # # 📥 FRAME RECEIVER (TCP)
# # # ==========================
# # async def frame_receiver():
# #     global latest_frame
# #     server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# #     server_socket.bind((HOST, PORT))
# #     server_socket.listen(1)

# #     print(f"📥 Waiting for camera client on port {PORT}...")
# #     conn, addr = server_socket.accept()
# #     print("📡 Camera Connected:", addr)

# #     data = b""
# #     payload_size = struct.calcsize("Q")

# #     while True:
# #         while len(data) < payload_size:
# #             packet = conn.recv(4096)
# #             if not packet:
# #                 break
# #             data += packet

# #         packed_msg_size = data[:payload_size]
# #         data = data[payload_size:]
# #         msg_size = struct.unpack("Q", packed_msg_size)[0]

# #         while len(data) < msg_size:
# #             data += conn.recv(4096)

# #         frame_data = data[:msg_size]
# #         data = data[msg_size:]

# #         frame = pickle.loads(frame_data)

# #         processed, plate = detect_plate_number(frame)  # YOLO Detection
# #         latest_frame = (processed, plate)

# #         await asyncio.sleep(0.01)


# # @app.on_event("startup")
# # async def start_tasks():
# #     asyncio.create_task(frame_receiver())

# # # ==========================
# # # 🔄 SEND TO FRONTEND (WS)
# # # ==========================
# # @app.websocket("/ws")
# # async def ws_stream(ws: WebSocket):
# #     await ws.accept()
# #     print("Frontend connected")

# #     try:
# #         while True:
# #             if latest_frame is None:
# #                 await asyncio.sleep(0.05)
# #                 continue

# #             frame, plate = latest_frame

# #             # 1️⃣ send PLATE first (JSON text)
# #             await ws.send_text(json.dumps({"plate": plate}))

# #             # 2️⃣ send IMAGE frame
# #             ret, buffer = cv2.imencode(".jpg", frame)
# #             await ws.send_bytes(buffer.tobytes())

# #             await asyncio.sleep(0.03)

# #     except Exception:
# #         print("❌ Frontend disconnected")



# import cv2
# import asyncio
# import json
# import struct
# import pickle
# import socket
# import base64
# from fastapi import FastAPI, WebSocket
# from fastapi.middleware.cors import CORSMiddleware
# from detection_model import detect_plate_number  # Your YOLO detection



# app = FastAPI()

# RTSP_URl = ("https://192.168.60.33:8080/video")

# # camera = cv2.VideoCapture(RTSP_URl , cv2.CAP_FFMPEG)



# # CORS setup
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# HOST = "0.0.0.0"
# PORT = 9999
# latest_frame = None  # Stores the last processed frame


# # ==========================
# # 📥 FRAME RECEIVER (TCP)
# # ==========================
# async def frame_receiver():
#     global latest_frame
#     server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#     server_socket.bind((HOST, PORT))
#     server_socket.listen(1)
#     print(f"📥 Waiting for camera client on port {PORT}...")

#     conn, addr = server_socket.accept()
#     print("📡 Camera Connected:", addr)

#     data = b""
#     payload_size = struct.calcsize("Q")

#     while True:
#         # Receive message size
#         while len(data) < payload_size:
#             packet = conn.recv(4096)
#             if not packet:
#                 break
#             data += packet

#         if len(data) < payload_size:
#             continue

#         packed_msg_size = data[:payload_size]
#         data = data[payload_size:]
#         msg_size = struct.unpack("Q", packed_msg_size)[0]

#         # Receive the full frame
#         while len(data) < msg_size:
#             data += conn.recv(4096)

#         frame_data = data[:msg_size]
#         data = data[msg_size:]

#         frame = pickle.loads(frame_data)
#         processed_frame, plate = detect_plate_number(frame)
#         latest_frame = (processed_frame, plate)

#         await asyncio.sleep(0.01)


# @app.on_event("startup")
# async def start_tasks():
#     asyncio.create_task(frame_receiver())


# # ==========================
# # 🔄 SEND TO FRONTEND (WebSocket)
# # ==========================
# @app.websocket("/ws")
# async def ws_stream(ws: WebSocket):
#     await ws.accept()
#     print("Frontend connected")

#     try:
#         while True:
#             if latest_frame is None:
#                 await asyncio.sleep(0.05)
#                 continue

#             frame, plate = latest_frame

#             # Encode frame as JPEG
#             ret, buffer = cv2.imencode(".jpg", frame)
#             jpg_as_text = base64.b64encode(buffer).decode("utf-8")

#             # Send JSON with plate + image
#             await ws.send_text(json.dumps({
#                 "plate": plate,
#                 "image": jpg_as_text
#             }))

#             await asyncio.sleep(0.03)

#     except Exception as e:
#         print("❌ Frontend disconnected:", e)




# # import cv2
# # import asyncio
# # import json
# # import base64
# # from fastapi import FastAPI, WebSocket
# # from fastapi.middleware.cors import CORSMiddleware
# # from detection_model import detect_plate_number  # Your YOLO detection

# # app = FastAPI()

# # # CORS setup
# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["*"],
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )

# # # RTSP camera URL
# # RTSP_URL = "rtsp://192.168.60.33:8080/video"

# # # Global variable to store latest frame
# # latest_frame = None

# # # ==========================
# # # 📥 FRAME CAPTURE & PROCESS
# # # ==========================
# # async def capture_frames():
# #     global latest_frame
# #     cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

# #     if not cap.isOpened():
# #         print("❌ Cannot open RTSP stream")
# #         return

# #     while True:
# #         ret, frame = cap.read()
# #         if not ret:
# #             print("⚠️ Failed to read frame")
# #             await asyncio.sleep(0.1)
# #             continue

# #         # Process frame (plate detection)
# #         processed_frame, plate = detect_plate_number(frame)
# #         latest_frame = (processed_frame, plate)

# #         await asyncio.sleep(0.03)  # ~30 FPS


# # @app.on_event("startup")
# # async def start_capture():
# #     asyncio.create_task(capture_frames())


# # # ==========================
# # # 🔄 WEBSOCKET STREAM
# # # ==========================
# # @app.websocket("/ws")
# # async def ws_stream(ws: WebSocket):
# #     await ws.accept()
# #     print("Frontend connected")

# #     try:
# #         while True:
# #             if latest_frame is None:
# #                 await asyncio.sleep(0.05)
# #                 continue

# #             frame, plate = latest_frame

# #             # Encode frame as JPEG
# #             ret, buffer = cv2.imencode(".jpg", frame)
# #             jpg_as_text = base64.b64encode(buffer).decode("utf-8")

# #             # Send JSON with plate + image
# #             await ws.send_text(json.dumps({
# #                 "plate": plate,
# #                 "image": jpg_as_text
# #             }))

# #             await asyncio.sleep(0.03)

# #     except Exception as e:
# #         print("❌ Frontend disconnected:", e)



import asyncio
import socket
import struct
import pickle
import json
import base64
import cv2
from fastapi import FastAPI, WebSocket 
from fastapi.middleware.cors import CORSMiddleware
from Car_Pass.Backend.detection_model import detect_plate_number  # Your YOLO + OCR
from Car_Pass.Backend.router import CheckCar

app = FastAPI()

# -----------------------------
# CORS Setup
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# TCP Settings
# -----------------------------
HOST = "0.0.0.0"
PORT = 9999
latest_frame = None  # Stores last processed frame + plate


# ==============================
# Async TCP Frame Receiver
# ==============================
async def handle_client(reader, writer):
    global latest_frame
    payload_size = struct.calcsize("Q")
    data = b""

    try:
        while True:
            # Read size of incoming frame
            while len(data) < payload_size:
                packet = await reader.read(4096)
                if not packet:
                    return  # client disconnected
                data += packet

            packed_msg_size = data[:payload_size]
            data = data[payload_size:]
            msg_size = struct.unpack("Q", packed_msg_size)[0]

            # Read full frame
            while len(data) < msg_size:
                packet = await reader.read(4096)
                if not packet:
                    return
                data += packet

            frame_data = data[:msg_size]
            data = data[msg_size:]

            # Deserialize and detect
            frame = pickle.loads(frame_data)
            processed_frame, plate = detect_plate_number(frame)
            latest_frame = (processed_frame, plate)

            await asyncio.sleep(0)  # yield control

    except Exception as e:
        print("❌ Client disconnected or error:", e)
    finally:
        writer.close()
        await writer.wait_closed()


async def start_tcp_server():
    server = await asyncio.start_server(handle_client, HOST, PORT)
    print(f"📥 TCP Server listening on {HOST}:{PORT}")
    async with server:
        await server.serve_forever()


# Start TCP server on FastAPI startup
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(start_tcp_server())


# ==============================
# WebSocket Stream
# ==============================
@app.websocket("/ws")
async def ws_stream(ws: WebSocket):
    await ws.accept()
    print("🌐 Frontend connected")

    try:
        while True:
            if latest_frame is None:
                await asyncio.sleep(0.05)
                continue

            frame, plate = latest_frame

            ret, buffer = cv2.imencode(".jpg", frame)
            jpg_as_text = base64.b64encode(buffer).decode("utf-8")

            await ws.send_text(json.dumps({
                "plate": plate,
                "image": jpg_as_text
            }))

            await asyncio.sleep(0.03)

    except Exception as e:
        print("❌ WebSocket disconnected:", e)



app.include_router(CheckCar.router1)