from abc import ABC, abstractmethod
from Point import Point
import numpy as np

class TargetDetector(ABC):

    LEFT_SHOULDER_INDEX = 5
    RIGHT_SHOULDER_INDEX = 6
    
    @abstractmethod
    def detect_async(self, frame) -> None:
        """
        Used to start an asynchronous target detection on the given frame
        
        Args:
            frame: numpy.array on which to process the target detection.
        """
    
    @abstractmethod
    def get_targets(self) -> tuple[list[list[Point]], np.ndarray, bool]:
        """
        Used to obtain the targets pose information.

        Each pose is represented by a list of Point objects containing
        the following landmarks, in COCO-17 format:

            0: nose
            1: eye_left
            2: eye_right
            3: ear_left
            4: ear_right
            5: shoulder_left
            6: shoulder_right
            7: elbow_left
            8: elbow_right
            9: wrist_left
            10: wrist_right
            11: hip_left
            12: hip_right
            13: knee_left
            14: knee_right
            15: ankle_left
            16: ankle_right
            
        Point coordinates must be normalized between 0 and 1.

        Returns:
            A tuple containing:
                - bool: indicates whether the returned data is from a new detection.
                - List[List[Point]]: detected poses and their landmarks.
                - numpy.array: frame on which the detection was executed.
        """
        ...

    @abstractmethod
    def close(self) -> None:
        """
        Used to safely close this instance of the class
        """
        ...