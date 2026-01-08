# import cv2
# import re
# import socket
# import struct
# import pickle
# from PIL import Image
# import torch
# from ultralytics import YOLO
# from transformers import TrOCRProcessor, VisionEncoderDecoderModel

# # ============================
# # Config
# # ============================
# MODEL_PATH = "D:/car_number_plate/runs/detect/train3/weights/best.pt"
# THRESHOLD = 0.6
# BLUR_THRESHOLD = 120.0
# RESIZE_MAX = 640

# # ============================
# # Load YOLO model
# # ============================
# yolo_model = YOLO(MODEL_PATH)

# # ============================
# # Load TrOCR
# # ============================
# processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# trocr_model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")

# def run_trocr(pil_img):
#     pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values
#     with torch.no_grad():
#         generated_ids = trocr_model.generate(pixel_values)
#     text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()
#     text = re.sub(r"[^A-Z0-9]", "", text.upper())
#     return text

# # ============================
# # Plate Detection
# # ============================
# def detect_plate_number(frame):
#     h, w = frame.shape[:2]
#     scale = RESIZE_MAX / max(h, w)
#     img_resized = cv2.resize(frame, (int(w * scale), int(h * scale))) if scale < 1 else frame.copy()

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

#         gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
#         if cv2.Laplacian(gray, cv2.CV_64F).var() < BLUR_THRESHOLD:
#             continue

#         pil_img = Image.fromarray(cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB))
#         plate_text = run_trocr(pil_img)

#         if plate_text:
#             if scale < 1:
#                 x1 = int(x1 / scale)
#                 y1 = int(y1 / scale)
#                 x2 = int(x2 / scale)
#                 y2 = int(y2 / scale)

#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
#             cv2.putText(frame, plate_text, (x1, y1-10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)
#             return frame, plate_text

#     return frame, None


# # ============================
# # SERVER RECEIVER
# # ============================
# def main():
#     HOST = "192.168.90.91"   # Your PC IP
#     PORT = 9999

#     s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#     s.bind((HOST, PORT))
#     s.listen(1)

#     print("📥 Waiting for client camera...")
#     conn, addr = s.accept()
#     print(f"📡 Connected to client:", addr)

#     data = b""
#     payload_size = struct.calcsize("Q")

#     while True:
#         while len(data) < payload_size:
#             packet = conn.recv(4096)
#             if not packet:
#                 break
#             data += packet

#         packed_msg_size = data[:payload_size]
#         data = data[payload_size:]
#         msg_size = struct.unpack("Q", packed_msg_size)[0]

#         while len(data) < msg_size:
#             data += conn.recv(4096)

#         frame_data = data[:msg_size]
#         data = data[msg_size:]

#         frame = pickle.loads(frame_data)

#         processed, plate = detect_plate_number(frame)

#         if plate:
#             print("Detected Plate:", plate)

#         cv2.imshow("Live IP Camera Detection", processed)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     conn.close()
#     cv2.destroyAllWindows()


# if __name__ == "__main__":
#     main()



