from TargetDetection.TargetDetector import TargetDetector
from ultralytics import YOLO
from Point import Point
import config
import threading
import numpy as np
import time

class TargetDetectorYOLO(TargetDetector):
    
    def __init__(self):
        start = time.perf_counter() * 1000
        self.__detector = YOLO("Models/pose/YOLO/yolov8n-pose.onnx", task="pose")
        self.__is_new = False
        self.__targets = []
        self.__detection_frame = None
        self.__next_frame = None
        self.__lock = threading.Lock()

        init_frame = np.zeros(
            (config.height, config.width, 3),
            dtype=np.uint8
        )

        self.__detector.predict(
            source=init_frame,
            verbose=False
        )

        print(f"init: {time.perf_counter()*1000 - start}")
        
        self.__thread = threading.Thread(target=self._internal_detect, daemon=True)
        self.__running = True
        self.__new_frame_event = threading.Event()
        self.__thread.start()
        
    def detect_async(self, frame):
        with self.__lock:
            self.__next_frame = frame
        
        self.__new_frame_event.set()
        
            
            
    def _internal_detect(self):
        """
        Used to continuously process incoming frames.
        """
        while self.__running:

            self.__new_frame_event.wait()

            frame_to_be_detected = None
            with self.__lock:
                if self.__next_frame is not None:
                    frame_to_be_detected = self.__next_frame.copy()
                    self.__next_frame = None
                    self.__new_frame_event.clear()
        
            results = None

            if frame_to_be_detected is not None:
                start = time.perf_counter() * 1000
                results = self.__detector.predict(source=frame_to_be_detected, verbose=False)
                print(f"infer: {time.perf_counter()*1000 - start}")
            
                result = results[0].keypoints
        
                targets = []
                if result is not None and result.data.shape[0] > 0:
                    result = result.data.cpu().numpy()
                    for pose in result:
                        landmarks = []
                        for landmark in pose:
                            x = landmark[0] / config.width
                            y = landmark[1] / config.height
                            
                            point = Point(x, y, landmark[2])
                    
                            landmarks.append(point)
            
                        targets.append(landmarks)
                        

                with self.__lock:
                    self.__targets = targets
                    self.__detection_frame = frame_to_be_detected
                    self.__is_new = True
            
    def get_targets(self):
        
        new_frame = None
        targets = None
        detection_frame = None
        with self.__lock:
            new_frame = self.__is_new
            targets = self.__targets
            detection_frame = self.__detection_frame
            self.__is_new = False
        
        return new_frame, targets, detection_frame 
    
    def close(self):
        if self.__running:
            self.__running = False
            self.__new_frame_event.set()
            self.__thread.join()