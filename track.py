from ultralytics import YOLO
import supervision as sv
import cv2
import numpy as np
import easyocr

# Initialize EasyOCR reader
reader = easyocr.Reader(['en'], gpu=False)  # Set gpu=True if available

# Load YOLO model
model = YOLO('./license.pt')

# Video settings
video_path = "./2103099-hd_1920_1080_30fps.mp4"
cap = cv2.VideoCapture(video_path)
DISPLAY_WIDTH, DISPLAY_HEIGHT = 1280, 720

# Initialize annotators with custom settings
box_annotator = sv.BoxAnnotator(
    thickness=2,
    color=sv.Color(0, 255, 0)  # Green boxes
)

label_annotator = sv.LabelAnnotator(
    text_color=sv.Color(0, 0, 0),  # Black text
    text_scale=0.7,
    text_thickness=2,
    text_padding=5,
    text_position=sv.Position.TOP_LEFT  # Text above box
)

def preprocess_plate(plate_img):
    """Enhance license plate image for OCR"""
    gray = cv2.cvtColor(plate_img, cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced = clahe.apply(gray)
    _, thresh = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return cv2.medianBlur(thresh, 3)

def recognize_plate_text(plate_img):
    """Extract text from license plate"""
    try:
        processed = preprocess_plate(plate_img)
        scaled = cv2.resize(processed, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        results = reader.readtext(scaled, batch_size=1, text_threshold=0.7)
        
        clean_text = []
        for (_, text, prob) in results:
            if prob > 0.5:
                filtered = ''.join(e for e in text if e.isalnum())
                if len(filtered) >= 3:
                    clean_text.append(filtered.upper())
        return " ".join(clean_text) if clean_text else None
    except Exception:
        return None

frame_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame_count += 1
    
    # Process every 3rd frame for performance
    if frame_count % 3 != 0:
        continue
    
    # Detect license plates
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = model.predict(rgb_frame, conf=0.25, verbose=False)[0]
    detections = sv.Detections.from_ultralytics(results)
    
    # Recognize text for each plate
    labels = []
    valid_indices = []
    for i, bbox in enumerate(detections.xyxy):
        x1, y1, x2, y2 = map(int, bbox)
        plate_roi = rgb_frame[y1:y2, x1:x2]
        
        if plate_roi.size == 0:
            continue
            
        text = recognize_plate_text(plate_roi)
        if text:
            labels.append(text)
            valid_indices.append(i)
    
    # Filter detections to only those with recognized text
    filtered_detections = detections[valid_indices]
    
    # Annotate frame with boxes and text
    annotated_frame = rgb_frame.copy()
    annotated_frame = box_annotator.annotate(annotated_frame, filtered_detections)
    
    if len(labels) > 0:
        annotated_frame = label_annotator.annotate(annotated_frame, filtered_detections, labels)
    
    # Convert and resize for display
    display_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_RGB2BGR)
    display_frame = cv2.resize(display_frame, (DISPLAY_WIDTH, DISPLAY_HEIGHT))
    
    # Show frame info
    cv2.putText(display_frame, f"Frame: {frame_count}", (10, 30), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.putText(display_frame, f"Plates: {len(filtered_detections)}", (10, 60), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    cv2.imshow('License Plate Recognition', display_frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
