from abc import ABC, abstractmethod
from Point import Point
import numpy as np

class TargetDetector(ABC):
    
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
        the landmarks indicated in TargetDetection.KeypointsIndex with the specified index.
            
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