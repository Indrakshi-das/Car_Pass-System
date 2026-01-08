# # import streamlit as st
# # import cv2
# # import numpy as np
# # from ultralytics import YOLO
# # import easyocr
# # from PIL import Image

# # # ----------------------
# # # Load YOLO model
# # # ----------------------
# # model = YOLO("D:/car_number_plate/runs/detect/train3/weights/best.pt")  # tumi train kore ja peyecho oitai use hobe
# # reader = easyocr.Reader(['en'])  # OCR engine

# # # Corrections dictionary for common OCR misreads
# # corrections = {
# #     '0': 'O',
# #     '1': 'I',
# #     '5': 'S',
# #     '2': 'Z',
# #     '8': 'B',
# #     '6': 'G'
# # }

# # def correct_text(text):
# #     text = text.upper()
# #     return ''.join([corrections.get(c, c) for c in text if c.isalnum()])

# # def preprocess_plate(plate_img):
# #     gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
# #     # Contrast enhance
# #     gray = cv2.equalizeHist(gray)
# #     # Threshold
# #     _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
# #     # Morphological ops
# #     kernel = np.ones((3,3), np.uint8)
# #     morph = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
# #     return morph

# # st.title("🚗 License Plate Recognition (YOLO + OCR)")

# # uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])

# # if uploaded_file is not None:
# #     # Read image
# #     image = np.array(Image.open(uploaded_file).convert("RGB"))
# #     orig = image.copy()

# #     # Run YOLO detection
# #     results = model(image)

# #     plate_number = "Not Detected"
# #     for r in results:
# #         for box in r.boxes.xyxy:  # bounding boxes
# #             x1, y1, x2, y2 = map(int, box[:4])
# #             plate_img = image[y1:y2, x1:x2]

# #             # Preprocess for OCR
# #             processed = preprocess_plate(plate_img)

# #             # OCR
# #             ocr_result = reader.readtext(processed)
# #             if ocr_result:
# #                 raw_text = "".join([res[1] for res in ocr_result])
# #                 plate_number = correct_text(raw_text)

# #                 # Draw on original image
# #                 cv2.rectangle(orig, (x1, y1), (x2, y2), (0, 255, 0), 2)
# #                 cv2.putText(orig, plate_number, (x1, y1 - 10),
# #                             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

# #     # Show results
# #     st.image(orig, caption=f"Detected Plate Number: {plate_number}", channels="RGB")
# #     st.success(f"📌 License Plate: {plate_number}")















# import streamlit as st
# import cv2
# import numpy as np
# from ultralytics import YOLO
# import easyocr
# from PIL import Image

# # ----------------------
# # Load YOLO model
# # ----------------------
# model = YOLO("D:/car_number_plate/runs/detect/train3/weights/best.pt")  # trained weights
# reader = easyocr.Reader(['en'])  # OCR engine

# def preprocess_plate(plate_img):
#     gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
#     # Contrast enhance
#     gray = cv2.equalizeHist(gray)
#     # Threshold
#     _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
#     # Morphological ops
#     kernel = np.ones((3,3), np.uint8)
#     morph = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
#     return morph

# st.title("🚗 License Plate Recognition (YOLO + OCR)")

# uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])

# if uploaded_file is not None:
#     # Read image
#     image = np.array(Image.open(uploaded_file).convert("RGB"))
#     orig = image.copy()

#     # Run YOLO detection
#     results = model(image)

#     plate_number = "Not Detected"
#     for r in results:
#         for box in r.boxes.xyxy:  # bounding boxes
#             x1, y1, x2, y2 = map(int, box[:4])
#             plate_img = image[y1:y2, x1:x2]

#             # Preprocess for OCR
#             processed = preprocess_plate(plate_img)

#             # OCR
#             ocr_result = reader.readtext(processed)
#             if ocr_result:
#                 raw_text = "".join([res[1] for res in ocr_result])
#                 plate_number = raw_text.upper()

#                 # Draw on original image
#                 cv2.rectangle(orig, (x1, y1), (x2, y2), (0, 255, 0), 2)
#                 cv2.putText(orig, plate_number, (x1, y1 - 10),
#                             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

#     # Show results
#     st.image(orig, caption=f"Detected Plate Number: {plate_number}", channels="RGB")
#     st.success(f"📌 License Plate: {plate_number}")

#besttttt for imageeeeessssss
# import streamlit as st
# import cv2
# import numpy as np
# from ultralytics import YOLO
# from transformers import pipeline
# from PIL import Image

# # ----------------------------
# # Load YOLO model
# # ----------------------------
# model = YOLO("D:/car_number_plate/runs/detect/train3/weights/best.pt")  # your trained YOLOv9 weights

# # ----------------------------
# # Load TrOCR as pipeline
# # ----------------------------
# try:
#     trocr_pipeline = pipeline("image-to-text", model="microsoft/trocr-base-printed")
#     use_trocr = True
# except Exception as e:
#     st.error(f"⚠️ Could not load TrOCR model: {e}")
#     use_trocr = False

# st.title("🚗 License Plate Recognition (YOLO + TrOCR)")

# # ----------------------------
# # Streamlit App Logic
# # ----------------------------
# uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])

# if uploaded_file and use_trocr:
#     image = np.array(Image.open(uploaded_file).convert("RGB"))
#     orig = image.copy()

#     # Step 1: YOLO detection
#     results = model(image)

#     plate_number = "Not Detected"
#     for r in results:
#         for box in r.boxes.xyxy:
#             x1, y1, x2, y2 = map(int, box[:4])
#             plate_img = image[y1:y2, x1:x2]

#             # Convert plate crop to PIL for TrOCR
#             pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))

#             # Step 2: OCR with TrOCR
#             trocr_result = trocr_pipeline(pil_plate)
#             if trocr_result and "generated_text" in trocr_result[0]:
#                 plate_number = trocr_result[0]["generated_text"].strip().upper()

#             # Draw results
#             cv2.rectangle(orig, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(orig, plate_number, (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

#     st.image(orig, caption=f"Detected Plate Number: {plate_number}", channels="RGB")
#     st.success(f"📌 License Plate: {plate_number}")












import streamlit as st
import cv2
import numpy as np
from ultralytics import YOLO
from transformers import pipeline
from PIL import Image

# ----------------------------
# Load YOLO model
# ----------------------------
model = YOLO("D:/car_number_plate/runs/detect/train3/weights/best.pt")  # your trained YOLOv9 weights

# ----------------------------
# Load TrOCR as pipeline
# ----------------------------
try:
    trocr_pipeline = pipeline("image-to-text", model="microsoft/trocr-base-printed")
    use_trocr = True
except Exception as e:
    st.error(f"⚠️ Could not load TrOCR model: {e}")
    use_trocr = False

st.title("🚗 License Plate Recognition (YOLO + TrOCR) - Video")

# ----------------------------
# Upload a video
# ----------------------------
uploaded_video = st.file_uploader("Upload a video", type=["mp4", "avi", "mov", "mkv"])

if uploaded_video and use_trocr:
    # Save uploaded video temporarily
    tfile = "temp_video.mp4"
    with open(tfile, "wb") as f:
        f.write(uploaded_video.read())

    # Open video with OpenCV
    cap = cv2.VideoCapture(tfile)
    stframe = st.empty()  # Streamlit placeholder for frames

    plate_number = "Not Detected"

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        orig = frame.copy()

        # Step 1: YOLO detection
        results = model(frame)

        for r in results:
            for box in r.boxes.xyxy:
                x1, y1, x2, y2 = map(int, box[:4])
                plate_img = frame[y1:y2, x1:x2]

                if plate_img.size > 0:  # avoid empty crops
                    pil_plate = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))

                    # Step 2: OCR with TrOCR
                    trocr_result = trocr_pipeline(pil_plate)
                    if trocr_result and "generated_text" in trocr_result[0]:
                        plate_number = trocr_result[0]["generated_text"].strip().upper()

                    # Draw results
                    cv2.rectangle(orig, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(orig, plate_number, (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # Show frame in Streamlit
        stframe.image(cv2.cvtColor(orig, cv2.COLOR_BGR2RGB), channels="RGB")

    cap.release()
    st.success("✅ Video processing completed!")
