from ultralytics import YOLO
import supervision as sv
import cv2
import numpy as np

# Load YOLO model
model = YOLO('./license.pt')

# Video input
video_path = "./2103099-hd_1920_1080_30fps.mp4"
cap = cv2.VideoCapture(video_path)

# Display settings (adjust as needed)
DISPLAY_WIDTH = 1280  # Output window width
DISPLAY_HEIGHT = 720  # Output window height

# Performance optimization settings
CONFIDENCE_THRESHOLD = 0.25
FRAME_SKIP = 2  # Process every 3rd frame (set to 0 to process all frames)

# Annotators setup
box_annotator = sv.BoxAnnotator()
label_annotator = sv.LabelAnnotator(text_color=sv.Color.BLACK)

# Frame counter
frame_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame_count += 1
    
    # Skip frames if needed for performance
    if FRAME_SKIP > 0 and frame_count % (FRAME_SKIP + 1) != 0:
        continue
    
    # Get original resolution
    original_height, original_width = frame.shape[:2]
    
    # Convert to RGB for inference
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Run YOLO inference (on full resolution)
    results = model.predict(
        rgb_frame,
        conf=CONFIDENCE_THRESHOLD,
        verbose=False,
        imgsz=original_height  # Use original height for best accuracy
    )[0]
    
    # Convert to Supervision detections
    detections = sv.Detections.from_ultralytics(results)
    
    # Annotate original frame (full resolution)
    annotated_frame = rgb_frame.copy()
    annotated_frame = box_annotator.annotate(annotated_frame, detections)
    annotated_frame = label_annotator.annotate(annotated_frame, detections)
    
    # Convert back to BGR and resize for display
    display_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_RGB2BGR)
    display_frame = cv2.resize(display_frame, (DISPLAY_WIDTH, DISPLAY_HEIGHT))
    
    # Show FPS and resolution info
    cv2.putText(display_frame, 
               f"Original: {original_width}x{original_height} | Display: {DISPLAY_WIDTH}x{DISPLAY_HEIGHT}",
               (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Display the result
    cv2.imshow('License Plate Detection', display_frame)
    
    # Exit on 'q' key
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
