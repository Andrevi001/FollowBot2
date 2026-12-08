from TargetDetection.TargetDetector import TargetDetector
from ultralytics import YOLO
from Point import Point
import config
import threading


class TargetDetectorYOLO(TargetDetector):
    
    def __init__(self):
        self.__detector = YOLO("Models/your_model.onnx", task="pose")
        self.__is_new = False
        self.__targets = []
        self.__detection_frame = None
        self.__next_frame = None
        self.__lock = threading.Lock()
        
        self.__thread = threading.Thread(target=self._internal_detect, daemon=True)
        self.__running = True
        self.__thread.start()
        
    
    def detect_async(self, frame):
        with self.__lock:
            self.__next_frame = frame
            
            
    def _internal_detect(self):
        """
        Used to continuously process incoming frames.
        """
        
        while self.__running:
            frame_to_be_detected = None
            with self.__lock:
                frame_to_be_detected = self.__next_frame
        
            results = None
            if frame_to_be_detected is not None:
                results = self.__detector.predict(source=frame_to_be_detected, verbose=False)
            
                result = results[0].keypoints.data.cpu().numpy()
        
                targets = []
                if result is not None and len(result) > 0:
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
            self.__thread.join()