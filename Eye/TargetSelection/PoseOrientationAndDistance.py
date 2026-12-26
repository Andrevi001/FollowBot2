from Point import Point
from TargetSelection.Orientation import Orientation

class PoseOrientationAndDistance:
    def __init__(self, pose: list[Point], orientation: Orientation, distance: float):
        """
        Stores a pose with it's orientation and distance from the center of the frame.
        
        Args:
            pose: List of Point containing pose keypoints
            orientation: pose's orientation
            distance: distance from the TargetSelector's spatial id 
        """
        
        self.__pose = pose
        self.__orientation = orientation
        self.__distance = distance
    
    def __lt__(self, other):
        """
        Comparison function used for sorting.
        
        Args:
            other: PoseDistance, pose to compare to.
        """
        
        return self.__distance < other.__distance
    
    @property
    def pose(self):
        return self.__pose

    @property
    def orientation(self):
        return self.__orientation

    @property
    def distance(self):
        return self.__distance