from ultralytics import YOLO
from PIL import Image
import requests

model = YOLO('./license.pt')
image = Image.open('./images/download (1).jpg')
result = model.predict(image, conf=0.25)[0]

import supervision as sv

detections = sv.Detections.from_ultralytics(result)

box_annotator = sv.BoxAnnotator()
label_annotator = sv.LabelAnnotator(text_color=sv.Color.BLACK)

annotated_image = image.copy()
annotated_image = box_annotator.annotate(annotated_image, detections=detections)
annotated_image = label_annotator.annotate(annotated_image, detections=detections)

sv.plot_image(annotated_image, size=(10, 10))
