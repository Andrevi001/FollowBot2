import config
from Point import Point
from Orientation import Orientation
import math
from TargetSelection.PoseOrientationAndDistance import PoseOrientationAndDistance
from Identifier.Identifier import Identifier
import bisect
from Identifier.Verdict import Verdict

class TargetSelector:
    """Class designed to select the tracking target"""

    def __init__(self, identifier1: Identifier, identifier2: Identifier):
        """
        Class constructor
        
        Args:
            identifier1: First Identifier to filter the possible targets
            identifier2: Second Identifier to filter the possible targets
        """
        
        self.__center = Point(0.5, 0.5, 0)
        self.__identifier1 = identifier1
        self.__identifier2 = identifier2
        self.__frames_since_confirm = 0
    
    def enroll(self, samples):
        """
        Used to extract and store identifiying data from the pose that is closest to the center of the frame.
    
        Args:
            samples: List of tuple(list(list(Point)), list(mp.image))
        """
        
        enrollement = []
        for poses, frame in samples:
            min_distance = math.inf
            min_pose = []
            for pose in poses:
                distance_from_center = self._pose_distance_from_center(pose)
                if distance_from_center < min_distance:
                    min_distance = distance_from_center
                    min_pose = pose
            
            enrollement.append((min_pose, frame))
        
        self.__identifier1.enroll(enrollement)
        self.__identifier2.enroll(enrollement)

    def select(self, poses, frame):
        """
        Used to parse the given poses and select the subject of tracking.
        The pose to be tracked will be the one whose similarity score exceeds the given threshold.
        The similarity score is calculated by the identifier.
        If more poses score above the threshold, the one to track will be the one closest to the center of the frame.
        
        Args:
            poses: List of List containing for each pose the corresponding landmarks

        Returns:
            pose: List of landmarks representing the selected pose.
        
        """

        self.__frames_since_confirm += 1

        ordered_by_distance = []
        for pose in poses:
            
            shoulder_l = pose[11]
            shoulder_r = pose[12]
            
            distance_from_center = self._pose_distance_from_center(shoulder_l, shoulder_r)
            orientation = self._pose_orientation(shoulder_l, shoulder_r)
            bisect.insort(ordered_by_distance, PoseOrientationAndDistance(pose, orientation, distance_from_center)) 

        first_filter = []
        for pose_and_distance in ordered_by_distance:
            verdict = self.__identifier1.verify((pose_and_distance.pose, frame))
            if verdict == Verdict.MATCH:
                first_filter.append(pose_and_distance.pose)

        if self.__frames_since_confirm >= config.confirmation_frame_num and len(first_filter) > 0:
            second_filter = []
            for pose in first_filter:
                verdict = self.__identifier2.verify((pose, frame))
                if verdict == Verdict.MATCH:
                    second_filter.append(pose)
        
            if second_filter:
                self.__frames_since_confirm = 0
                return second_filter[0]
            else:
                return None

        if first_filter:
            return first_filter[0]
        else:
            return None

    def _pose_orientation(self, shoulder_l: Point, shoulder_r: Point):
        """
        Used to determine the pose's orientation.
        If the pose is facing forward it will return Orientation.FRONT.
        If the pose is facing backwards it will return Orientation.BACK.
        If the pose is facing left or right it will return Orientation.SIDE.

        Args:
            shoulder_l: Point locating the left shoulder of the pose
            shoulder_r: Point locating the right shoulder of the pose
    
        Returns:
            Orientation object value
        """

        delta_x = shoulder_l.x - shoulder_r.x

        if abs(delta_x) <= 0.10:
            return Orientation.SIDE
        elif delta_x > 0:
            return Orientation.FRONT
        else:
            return Orientation.BACK
                
    def _pose_distance_from_center(self, shoulder_l: Point, shoulder_r: Point):
        """
        Used to calculate the distance between the pose and the center of the frame.
        The calculated distance is in pixels so it depends on the camera resolution (config.width, config.height.)
            
        Args:
            shoulder_l: Point locating the left shoulder of the pose
            shoulder_r: Point locating the right shoulder of the pose

        Returns:
            distance in pixels between pose and the center of the frame.
        """
        
        pose_center = Point((shoulder_r.x + shoulder_l.x)/2, (shoulder_r.y + shoulder_l.y)/2, 0)
        
        return math.dist([pose_center.x * config.width, pose_center.y * config.height], [self.__center.x * config.width, self.__center.y * config.height])