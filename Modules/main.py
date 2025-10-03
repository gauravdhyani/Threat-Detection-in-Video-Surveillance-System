import subprocess
import tkinter as tk
import requests

yolo_process = None
ssd_process = None
threat_process = None
recording_process = None 
live_feed_process = None  
public_button_press_count = 0

def stop():
    requests.get("http://127.0.0.1:5000/stop_video_feed")

def run_yolo():
    global yolo_process
    if yolo_process and yolo_process.poll() is None:
        stop()
    else:
        yolo_process = subprocess.Popen(["python", r".\yolo.py"])

def run_graph():
    subprocess.run(["python", r".\graph.py"])

def run_ssd():
    global ssd_process
    if ssd_process and ssd_process.poll() is None:
        stop()
    else:
        ssd_process = subprocess.Popen(["python", r".\ssd.py"])

def run_threat_detection():
    global threat_process
    if threat_process and threat_process.poll() is None:
        stop()
    else:
        threat_process = subprocess.Popen(["python", r".\Detection.py"])

def run_recording():
    global recording_process
    recording_process = subprocess.Popen(["python", r".\Recording.py"])

def run_live_feed():
    global live_feed_process
    live_feed_process = subprocess.Popen(["python", r".\livefeed.py"])

def stop_process():
    stop()
    subprocess.run(["taskkill", "/F", "/IM", "python.exe"])



def open_video_feed():
    subprocess.run(["python", "-m", "webbrowser", "-t", "http://127.0.0.1:5000/video_feed"])

root = tk.Tk()
root.title("GUI for Options")

button_frame = tk.Frame(root, padx=20, pady=20)
button_frame.pack(expand=True)

btn_yolo = tk.Button(button_frame, text="Test YOLO", command=run_yolo, width=20, height=2)
btn_ssd = tk.Button(button_frame, text="Test SSD", command=run_ssd, width=20, height=2)
btn_run_graph = tk.Button(button_frame, text="Show Graph", command=run_graph, width=20, height=2)
btn_threat_detection = tk.Button(button_frame, text="Threat Detection", command=run_threat_detection, width=20, height=2)
btn_recording = tk.Button(button_frame, text="Start Recording", command=run_recording, width=20, height=2)
btn_live_feed = tk.Button(button_frame, text="Start Live Feed", command=run_live_feed, width=20, height=2)
btn_open_browser = tk.Button(button_frame, text="Open Video Feed", command=open_video_feed, width=20, height=2)
btn_stop = tk.Button(button_frame, text="Stop", command=lambda: stop_process(), width=20, height=2)

btn_yolo.grid(row=0, column=0, pady=10, padx=10)
btn_ssd.grid(row=0, column=1, pady=10, padx=10)
btn_run_graph.grid(row=1, column=0, columnspan=2, pady=10, padx=10)
btn_threat_detection.grid(row=2, column=0, pady=10, padx=10)
btn_recording.grid(row=2, column=1, pady=10, padx=10)
btn_live_feed.grid(row=3, column=0, pady=10, padx=10)
btn_open_browser.grid(row=3, column=1, pady=10, padx=10)
btn_stop.grid(row=5, column=0, columnspan=2, pady=10, padx=10)

root.mainloop()
