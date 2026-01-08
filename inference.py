# # # from ultralytics import YOLO
# # # import easyocr
# # # import cv2
# # # import pandas as pd
# # # from pathlib import Path

# # # # -------------------------------
# # # # Paths
# # # # -------------------------------
# # # TRAINED_WEIGHTS = "D:/car_number_plate/runs/detect/train3/weights/best.pt"  # <-- change this to your trained weights path
# # # TEST_FOLDER = Path("D:/car_number_plate/ANPR2-8/test/images")
# # # OUTPUT_FOLDER = Path("runs/ocr_results")
# # # OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# # # # -------------------------------
# # # # Load YOLO model
# # # # -------------------------------
# # # model = YOLO(TRAINED_WEIGHTS)

# # # # -------------------------------
# # # # Initialize EasyOCR
# # # # -------------------------------
# # # reader = easyocr.Reader(['en'])

# # # # -------------------------------
# # # # Run inference + OCR
# # # # -------------------------------
# # # all_results = []

# # # for img_path in TEST_FOLDER.glob("*.*"):
# # #     if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
# # #         continue

# # #     # Run YOLO inference
# # #     results = model.predict(source=str(img_path), save=False)

# # #     # Read image for drawing
# # #     img = cv2.imread(str(img_path))

# # #     for det in results:
# # #         boxes = det.boxes.xyxy.cpu().numpy()  # bounding boxes [x1, y1, x2, y2]

# # #         for (x1, y1, x2, y2) in boxes:
# # #             # Crop the license plate
# # #             plate_crop = img[int(y1):int(y2), int(x1):int(x2)]

# # #             # Run OCR
# # #             ocr_result = reader.readtext(plate_crop)
# # #             if ocr_result:
# # #                 text, prob = ocr_result[0][1], ocr_result[0][2]
# # #                 print(f"{img_path.name} - Detected Plate: {text}, Confidence: {prob:.2f}")

# # #                 # Save result to list
# # #                 all_results.append([img_path.name, text, prob])

# # #                 # Draw bounding box + text
# # #                 cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
# # #                 cv2.putText(img, text, (int(x1), int(y1)-10),
# # #                             cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,0,0), 2)

# # #     # Save annotated image
# # #     cv2.imwrite(str(OUTPUT_FOLDER / img_path.name), img)

# # # # -------------------------------
# # # # Save OCR results to CSV
# # # # -------------------------------
# # # if all_results:
# # #     df = pd.DataFrame(all_results, columns=["image_name", "detected_plate", "confidence"])
# # #     df.to_csv(OUTPUT_FOLDER / "ocr_results.csv", index=False)
# # #     print(f"\n[INFO] Saved OCR results to {OUTPUT_FOLDER / 'ocr_results.csv'}")












# # from ultralytics import YOLO
# # import easyocr
# # import cv2
# # import pandas as pd
# # from pathlib import Path
# # import re

# # # -------------------------------
# # # Paths
# # # -------------------------------
# # TRAINED_WEIGHTS = "D:/car_number_plate/runs/detect/train3/weights/best.pt" # <-- Change this
# # TEST_FOLDER = Path("D:/car_number_plate/ANPR2-8/test/images")
# # OUTPUT_FOLDER = Path("runs/ocr_results")
# # OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# # # -------------------------------
# # # Load YOLO model
# # # -------------------------------
# # model = YOLO(TRAINED_WEIGHTS)

# # # -------------------------------
# # # Initialize EasyOCR
# # # -------------------------------
# # reader = easyocr.Reader(['en'])

# # # -------------------------------
# # # Run inference + OCR
# # # -------------------------------
# # all_results = []

# # for img_path in TEST_FOLDER.glob("*.*"):
# #     if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
# #         continue

# #     # Run YOLO inference
# #     results = model.predict(source=str(img_path), save=False)

# #     # Read image for drawing
# #     img = cv2.imread(str(img_path))

# #     for det in results:
# #         boxes = det.boxes.xyxy.cpu().numpy()  # bounding boxes [x1, y1, x2, y2]

# #         for (x1, y1, x2, y2) in boxes:
# #             # Crop the license plate
# #             plate_crop = img[int(y1):int(y2), int(x1):int(x2)]

# #             # -------------------------------
# #             # OCR Preprocessing
# #             # -------------------------------
# #             gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
# #             thresh = cv2.adaptiveThreshold(
# #                 gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
# #                 cv2.THRESH_BINARY, 11, 2
# #             )
# #             thresh = cv2.resize(thresh, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

# #             # Run OCR
# #             ocr_result = reader.readtext(thresh)
# #             if ocr_result:
# #                 text, prob = ocr_result[0][1], ocr_result[0][2]
# #                 # Keep only uppercase letters + numbers
# #                 text = re.sub(r'[^A-Z0-9]', '', text.upper())
# #                 print(f"{img_path.name} - Detected Plate: {text}, Confidence: {prob:.2f}")

# #                 # Save result
# #                 all_results.append([img_path.name, text, prob])

# #                 # Draw bounding box + text
# #                 cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
# #                 cv2.putText(img, text, (int(x1), int(y1)-10),
# #                             cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

# #     # Save annotated image
# #     cv2.imwrite(str(OUTPUT_FOLDER / img_path.name), img)

# # # -------------------------------
# # # Save OCR results to CSV
# # # -------------------------------
# # if all_results:
# #     df = pd.DataFrame(all_results, columns=["image_name", "detected_plate", "confidence"])
# #     df.to_csv(OUTPUT_FOLDER / "ocr_results.csv", index=False)
# #     print(f"\n[INFO] Saved OCR results to {OUTPUT_FOLDER / 'ocr_results.csv'}")







# from ultralytics import YOLO
# import easyocr
# import cv2
# import pandas as pd
# from pathlib import Path
# import os
# import re

# # -------------------------------
# # Paths
# # -------------------------------
# TRAINED_WEIGHTS = "D:/car_number_plate/runs/detect/train3/weights/best.pt"  # <-- change to your trained weights
# TEST_FOLDER = Path("D:/car_number_plate/ANPR2-8/test/images")
# OUTPUT_FOLDER = Path("runs/ocr_results")
# OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
# DEBUG_FOLDER = Path("runs/debug_crops")
# DEBUG_FOLDER.mkdir(parents=True, exist_ok=True)

# # -------------------------------
# # Load YOLO model
# # -------------------------------
# model = YOLO(TRAINED_WEIGHTS)

# # -------------------------------
# # Initialize EasyOCR
# # -------------------------------
# reader = easyocr.Reader(['en'])

# # -------------------------------
# # Common OCR misreads correction
# # -------------------------------
# corrections = {
#     '0': 'O',  # zero -> O
#     '1': 'I',  # one -> I
#     '5': 'S',  # five -> S
#     '2': 'Z',  # two -> Z
#     '8': 'B',  # eight -> B
#     '6': 'G'   # six -> G
# }

# def correct_text(text):
#     text = text.upper()
#     return ''.join([corrections.get(c, c) for c in text if c.isalnum()])

# # -------------------------------
# # Run inference + OCR
# # -------------------------------
# all_results = []

# for img_path in TEST_FOLDER.glob("*.*"):
#     if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
#         continue

#     # Run YOLO inference
#     results = model.predict(source=str(img_path), save=False)

#     # Read image for drawing
#     img = cv2.imread(str(img_path))

#     for det in results:
#         boxes = det.boxes.xyxy.cpu().numpy()  # bounding boxes [x1, y1, x2, y2]

#         for i, (x1, y1, x2, y2) in enumerate(boxes):
#             # Crop the license plate
#             plate_crop = img[int(y1):int(y2), int(x1):int(x2)]

#             # Preprocess crop for OCR
#             gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
#             gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
#             _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

#             # Optional: save debug crop
#             cv2.imwrite(str(DEBUG_FOLDER / f"{img_path.stem}_{i}.png"), thresh)

#             # Run OCR
#             ocr_result = reader.readtext(thresh)
#             if ocr_result:
#                 ocr_text = ocr_result[0][1]
#                 ocr_prob = ocr_result[0][2]

#                 # Correct common misreads
#                 ocr_text = correct_text(ocr_text)

#                 print(f"{img_path.name} - Detected Plate: {ocr_text}, Confidence: {ocr_prob:.2f}")
#                 all_results.append([img_path.name, ocr_text, ocr_prob])

#                 # Draw bounding box + text
#                 cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
#                 cv2.putText(img, ocr_text, (int(x1), int(y1)-10),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,0,0), 2)

#     # Save annotated image
#     cv2.imwrite(str(OUTPUT_FOLDER / img_path.name), img)

# # -------------------------------
# # Save OCR results to CSV
# # -------------------------------
# if all_results:
#     df = pd.DataFrame(all_results, columns=["image_name", "detected_plate", "confidence"])
#     df.to_csv(OUTPUT_FOLDER / "ocr_results.csv", index=False)
#     print(f"\n[INFO] Saved OCR results to {OUTPUT_FOLDER / 'ocr_results.csv'}")








from ultralytics import YOLO
import easyocr
import cv2
import pandas as pd
from pathlib import Path
import numpy as np

# -------------------------------
# Paths
# -------------------------------
TRAINED_WEIGHTS = "D:/car_number_plate/runs/detect/train3/weights/best.pt"  # change to your trained weights
TEST_FOLDER = Path("D:/car_number_plate/ANPR2-8/test/images")
OUTPUT_FOLDER = Path("runs/ocr_results")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
DEBUG_FOLDER = Path("runs/debug_crops")
DEBUG_FOLDER.mkdir(parents=True, exist_ok=True)

# -------------------------------
# Load YOLO model
# -------------------------------
model = YOLO(TRAINED_WEIGHTS)

# -------------------------------
# Initialize EasyOCR
# -------------------------------
reader = easyocr.Reader(['en'])

# -------------------------------
# Common OCR misreads correction
# -------------------------------
corrections = {
    '0': 'O',
    '1': 'I',
    '5': 'S',
    '2': 'Z',
    '8': 'B',
    '6': 'G'
}

def correct_text(text):
    text = text.upper()
    return ''.join([corrections.get(c, c) for c in text if c.isalnum()])

# -------------------------------
# Image preprocessing for OCR
# -------------------------------
def preprocess_plate(crop):
    # Grayscale
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    
    # CLAHE for contrast enhancement
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    gray = clahe.apply(gray)
    
    # Resize to make text larger
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    
    # Thresholding
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Morphological operations (remove noise, enhance characters)
    kernel = np.ones((2,2), np.uint8)
    morph = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    
    return morph

# -------------------------------
# Run inference + OCR
# -------------------------------
all_results = []

for img_path in TEST_FOLDER.glob("*.*"):
    if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
        continue

    results = model.predict(source=str(img_path), save=False)
    img = cv2.imread(str(img_path))

    for det in results:
        boxes = det.boxes.xyxy.cpu().numpy()

        for i, (x1, y1, x2, y2) in enumerate(boxes):
            plate_crop = img[int(y1):int(y2), int(x1):int(x2)]
            processed_crop = preprocess_plate(plate_crop)

            # Save debug crop
            cv2.imwrite(str(DEBUG_FOLDER / f"{img_path.stem}_{i}.png"), processed_crop)

            ocr_result = reader.readtext(processed_crop)
            if ocr_result:
                ocr_text = correct_text(ocr_result[0][1])
                ocr_prob = ocr_result[0][2]

                print(f"{img_path.name} - Detected Plate: {ocr_text}, Confidence: {ocr_prob:.2f}")
                all_results.append([img_path.name, ocr_text, ocr_prob])

                cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                cv2.putText(img, ocr_text, (int(x1), int(y1)-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,0,0), 2)

    cv2.imwrite(str(OUTPUT_FOLDER / img_path.name), img)

# Save results to CSV
if all_results:
    df = pd.DataFrame(all_results, columns=["image_name", "detected_plate", "confidence"])
    df.to_csv(OUTPUT_FOLDER / "ocr_results.csv", index=False)
    print(f"\n[INFO] Saved OCR results to {OUTPUT_FOLDER / 'ocr_results.csv'}")
