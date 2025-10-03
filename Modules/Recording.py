import cv2
import argparse
import time
import os
import datetime

recording_started = False
start_time = None
video_writer = None
output_filename = None

def start_recording(frame, label):
    global recording_started, start_time, video_writer, output_filename

    recording_started = True
    start_time = time.time()
    label_str = label.replace(" ", "_").lower()
    output_filename = f"{label_str}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.avi"
    video_writer = cv2.VideoWriter(os.path.join("output", output_filename),
                                   cv2.VideoWriter_fourcc(*'XVID'), 20.0,
                                   (frame.shape[1], frame.shape[0]))
    print(f"Recording started. Detected: {label}. Saving as {output_filename}")

def stop_recording():
    global recording_started, video_writer

    recording_started = False
    video_writer.release()

def record_video(frame,label):
    if not recording_started:
        start_recording(frame, label)
    video_writer.write(frame)

def detection_loop(net):
    global recording_started, start_time, video_writer, output_filename

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error reading frame from the video capture.")
            break

        frame_resized = cv2.resize(frame, (300, 300))

        try:
            blob = cv2.dnn.blobFromImage(frame_resized, 0.007843, (300, 300), (127.5, 127.5, 127.5), False)
            net.setInput(blob)
            detections = net.forward()
        except Exception as e:
            print(f"Error during forward pass: {e}")
            break

        cols = frame_resized.shape[1]
        rows = frame_resized.shape[0]

        threat_detected = False

        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            if confidence > args.thr:
                class_id = int(detections[0, 0, i, 1])
               # Object location 
                xLeftBottom = int(detections[0, 0, i, 3] * cols) 
                yLeftBottom = int(detections[0, 0, i, 4] * rows)
                xRightTop   = int(detections[0, 0, i, 5] * cols)
                yRightTop   = int(detections[0, 0, i, 6] * rows)
            
                # Factor for scale to original size of frame
                heightFactor = frame.shape[0]/300.0  
                widthFactor = frame.shape[1]/300.0 
                # Scale object detection to frame
                xLeftBottom = int(widthFactor * xLeftBottom) 
                yLeftBottom = int(heightFactor * yLeftBottom)
                xRightTop   = int(widthFactor * xRightTop)
                yRightTop   = int(heightFactor * yRightTop)
                # Draw location of object  
                cv2.rectangle(frame, (xLeftBottom, yLeftBottom), (xRightTop, yRightTop),
                          (0, 255, 0))
                if class_id in classNames:
                    label2 = classNames[class_id]

                    if label2 == 'bicycle' or label2 == 'bus' or label2 == 'car' or label2 == 'motorbike' or label2 == 'person':
                        threat_detected = True
                        detected_label = label2

        if threat_detected:
            record_video(frame,label2)
        elif recording_started and time.time() - start_time > 30:
            stop_recording()
            print(f"Recording stopped. Saved as {output_filename}")

        cv2.namedWindow("frame", cv2.WINDOW_NORMAL)
        cv2.imshow("frame", frame)
        if cv2.waitKey(5) >= 0:
            break

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Script to run MobileNet-SSD object detection network ')
    parser.add_argument("--video", help="path to video file. If empty, camera's stream will be used")
    parser.add_argument("--prototxt", default=r".\Ssd\MobileNetSSD_deploy.prototxt")
    parser.add_argument("--weights", default=r".\Ssd\MobileNetSSD_deploy.caffemodel")
    parser.add_argument("--thr", default=0.75, type=float, help="confidence threshold to filter out weak detections")
    args = parser.parse_args()
    net = cv2.dnn.readNetFromCaffe(args.prototxt, args.weights)

    # Labels of Network.
    classNames = {0: 'background',
                  1: 'aeroplane', 2: 'bicycle', 3: 'bird', 4: 'boat',
                  5: 'bottle', 6: 'bus', 7: 'car', 8: 'cat', 9: 'chair',
                  10: 'cow', 11: 'diningtable', 12: 'dog', 13: 'horse',
                  14: 'motorbike', 15: 'person', 16: 'pottedplant',
                  17: 'sheep', 18: 'sofa', 19: 'train', 20: 'tvmonitor'}

    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error reading frame from the video capture.")
            break

        detection_loop(net)

        if cv2.waitKey(5) >= 0:
            break

    cap.release()
    cv2.destroyAllWindows()
