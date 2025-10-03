import cv2
import numpy as np
from flask import Flask, Response
import psutil
import time
import csv

app = Flask(__name__)
camera = cv2.VideoCapture(r'.\video.mp4')

net = cv2.dnn.readNetFromCaffe(r".\Ssd\MobileNetSSD_deploy.prototxt", r".\Ssd\MobileNetSSD_deploy.caffemodel")
with open(r'.\Ssd\mobilenet_classes.txt', 'r') as f:
    classes = [line.strip() for line in f.readlines()]

csv_filename = 'data.csv'
csv_file = open(r'.\Graph\output_data.csv', 'w', newline='')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(['Timestamp', 'Speed (FPS)', 'Memory (MB)', 'CPU (%)', 'Accuracy'])

# Global flag to stop video feed generation
stop_video_feed = False


def get_system_info():
    memory_info = psutil.virtual_memory()
    memory_mb = memory_info.used / (1024 ** 2)
    cpu_percent = psutil.cpu_percent(interval=None)

    return memory_mb, cpu_percent


def detect_objects(frame, start_time, memory_mb, cpu_percent):
    height, width = frame.shape[:2]
    blob = cv2.dnn.blobFromImage(frame, 0.007843, (300, 300), 127.5)
    net.setInput(blob)
    detections = net.forward()

    for i in range(detections.shape[2]):
        confidence = detections[0, 0, i, 2]
        if confidence > 0.5:
            class_id = int(detections[0, 0, i, 1])
            label = f'{classes[class_id]}: {confidence:.2f}'

            box = detections[0, 0, i, 3:7] * np.array([width, height, width, height])
            (x, y, w, h) = box.astype("int")

            cv2.rectangle(frame, (x, y), (w, h), (0, 255, 0), 2)
            cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            csv_row = [time.strftime('%Y-%m-%d %H:%M:%S'), 1 / (time.time() - start_time), memory_mb, cpu_percent,
                       confidence]

            csv_writer.writerow(csv_row)

    return frame


def generate_frames():
    global stop_video_feed
    while not stop_video_feed:
        start_time = time.time()

        success, frame = camera.read()
        if not success:
            break

        memory_mb, cpu_percent = get_system_info()

        frame = detect_objects(frame, start_time, memory_mb, cpu_percent)

        info_text = f'Speed: {1 / (time.time() - start_time):.2f} FPS | Memory: {memory_mb:.2f} MB | CPU: {cpu_percent:.2f}%'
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
    stop_video_feed = True
    csv_file.close()
    return 'Stopping video feed...'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000,debug=True)