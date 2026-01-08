# import os
# from pathlib import Path
# import requests

# # Set folder to save weights
# HOME = Path("D:/car_number_plate")
# weights_dir = HOME / "weights"
# weights_dir.mkdir(parents=True, exist_ok=True)

# # List of weight URLs
# urls = [
#     "https://github.com/WongKinYiu/yolov9/releases/download/v0.1/yolov9-c.pt",
#     "https://github.com/WongKinYiu/yolov9/releases/download/v0.1/yolov9-e.pt",
#     "https://github.com/WongKinYiu/yolov9/releases/download/v0.1/gelan-c.pt",
#     "https://github.com/WongKinYiu/yolov9/releases/download/v0.1/gelan-e.pt",
# ]

# # Download each file
# for url in urls:
#     filename = weights_dir / url.split("/")[-1]
#     if filename.exists():
#         print(f"{filename.name} already exists, skipping.")
#         continue

#     print(f"Downloading {filename.name} ...")
#     response = requests.get(url, stream=True)
#     with open(filename, "wb") as f:
#         for chunk in response.iter_content(chunk_size=1024):
#             if chunk:
#                 f.write(chunk)
#     print(f"Saved {filename.name} to {weights_dir}")



from ultralytics import YOLO

def main():
    # Load the pretrained YOLOv8/YOLOv9 model
    model = YOLO("D:/car_number_plate/weights/yolov8n.pt")  # <-- use official compatible weight

    # Train on your dataset
    model.train(
        data="D:/car_number_plate/ANPR2-8/data.yaml",
        epochs=50,
        imgsz=640,
        batch=4,
        device="0"  # GPU
    )

if __name__ == "__main__":
    main()





