import cv2
import numpy as np
from flask import Flask, Response
import psutil
import time
import csv

app = Flask(__name__)
camera = cv2.VideoCapture(r'.\video.mp4')

net = cv2.dnn.readNet(
    r".\Yolo\yolov3.weights",
    r".\Yolo\yolov3.cfg"
)
with open('.\Yolo\coco.names', 'r') as f:
    classes = [line.strip() for line in f.readlines()]
# Global flag to stop video feed generation
stop_video_feed = False

# Open a CSV file for writing
csv_file = open(r'.\Graph\output_data.csv', 'w', newline='')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(['Timestamp', 'Speed (FPS)', 'Memory (MB)', 'CPU (%)', 'Accuracy'])

def detect_objects(frame):
    height, width = frame.shape[:2]
    blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
    net.setInput(blob)
    outs = net.forward(net.getUnconnectedOutLayersNames())

    class_ids = []
    confidences = []
    boxes = []

    for out in outs:
        for detection in out:
            scores = detection[5:]
            class_id = np.argmax(scores)
            confidence = scores[class_id]

            if confidence > 0.5:  # Filter out weak detections
                center_x = int(detection[0] * width)
                center_y = int(detection[1] * height)
                w = int(detection[2] * width)
                h = int(detection[3] * height)

                x = int(center_x - w / 2)
                y = int(center_y - h / 2)

                class_ids.append(class_id)
                confidences.append(float(confidence))
                boxes.append([x, y, w, h])
    
    indices = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)

    for i in indices:
        i = i[0] if isinstance(i, list) else i  # Check if it's a list
        box = boxes[i]
        x, y, w, h = box
        label = f'{classes[class_ids[i]]}: {confidences[i]:.2f}'
        cv2.rectangle(frame, (x, y, w, h), (0, 255, 0), 2)
        cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    return frame, confidences

def get_system_info():
    # Get system information using psutil
    memory_info = psutil.virtual_memory()
    memory_mb = memory_info.used / (1024 ** 2)  # Convert to MB
    cpu_percent = psutil.cpu_percent(interval=None)

    return memory_mb, cpu_percent

def generate_frames():
    global stop_video_feed
    while not stop_video_feed:
     while True:
        start_time = time.time()

        success, frame = camera.read()
        if not success:
            break

        frame, confidences = detect_objects(frame)

        # Get system information
        memory_mb, cpu_percent = get_system_info()

        # Write data to CSV file
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        csv_writer.writerow([timestamp, 1 / (time.time() - start_time), memory_mb, cpu_percent, avg_confidence])

        # Display the information on the frame
        info_text = f'Speed: {1 / (time.time() - start_time):.2f} FPS | Memory: {memory_mb:.2f} MB | CPU: {cpu_percent:.2f}% | Avg Confidence: {avg_confidence:.2f}'
        cv2.putText(frame, info_text, (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return 'Welcome to the Object Detection App!'

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
@app.route('/stop_video_feed')
def stop_video_feed_route():
    global stop_video_feed
    csv_file.close()
    stop_video_feed = True
    return 'Stopping video feed...'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000,debug=True)
    