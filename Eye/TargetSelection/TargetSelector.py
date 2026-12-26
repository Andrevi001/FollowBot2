import config
from Point import Point
import math
from ImageManipulationUtils import ImageManipulationUtils
from TargetSelection.PoseOrientationAndDistance import PoseOrientationAndDistance
from TargetSelection.Orientation import Orientation
from Identifier.Identifier import Identifier
from TargetDetection.KeypointsIndex import KeypointsIndex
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
        
        self.__identifier1 = identifier1
        self.__identifier2 = identifier2
        self.__spatial_id = None 
        self.__collision_detected = False
    
    def enroll(self, samples):
        """
        Used to extract and store identifying data from the pose that is closest to the center of the frame.
    
        Args:
            samples: List of tuple(list(list(Point)), list(mp.image))
        """
        
        enrollment = []
        pose = None
        center = Point(0.5, 0.5, 0)
        for poses, frame in samples:
            min_distance = math.inf
            min_pose = []
            for pose in poses:
                neck_base = self._extract_neck_base(pose)
                distance_from_center = ImageManipulationUtils._calculate_distance_norm(neck_base, center)
                if distance_from_center < min_distance:
                    min_distance = distance_from_center
                    min_pose = pose
            
            enrollment.append((min_pose, frame))
            pose = min_pose
        
        self.__identifier1.enroll(enrollment)
        self.__identifier2.enroll(enrollment)
        
        self.__spatial_id = self._extract_neck_base(pose)

    def select(self, poses, frame):
        """
        Used to select the tracking target.
        If there's no possibility of collision the given target will be the pose that is closest to the self._spatial_id.
        In the event of a collision the target will be reidentified using first self.__identifier1 and second self.__identifier2.
        If the identification fails it will return None.
        If used before a successful enrollment, it will return None.
        
        Args:
            poses: List of List containing for each pose the corresponding landmarks

        Returns:
            pose: List of landmarks representing the selected pose.
        
        """
        
        if self.__spatial_id is None or not poses:
            return None

        ordered_by_distance = []
        for pose in poses:
            
            shoulder_l = pose[KeypointsIndex.LEFT_SHOULDER.value]
            shoulder_r = pose[KeypointsIndex.RIGHT_SHOULDER.value]
            neck_base = self._extract_neck_base(pose)
            
            distance_from_id = ImageManipulationUtils._calculate_distance_norm(self.__spatial_id, neck_base)
            orientation = self._pose_orientation(shoulder_l, shoulder_r)
            bisect.insort(ordered_by_distance, PoseOrientationAndDistance(pose, orientation, distance_from_id))

        if self.__collision_detected:
            print("COLLISION")

        if not self.__collision_detected:
            if len(ordered_by_distance) > 1:
                closest_pose = ordered_by_distance[0].pose
                second_closest_pose = ordered_by_distance[1].pose

                if not self._check_collision(closest_pose, second_closest_pose):
                    return closest_pose
            elif ordered_by_distance:
                self.__spatial_id = self._extract_neck_base(ordered_by_distance[0].pose)
                return ordered_by_distance[0].pose

        
        first_filter = []
        for pose_and_data in ordered_by_distance:
            verdict = self.__identifier1.verify((pose_and_data.pose, frame))
            if verdict == Verdict.MATCH:
                first_filter.append(pose_and_data)
        
        if len(first_filter) == 0:
            return None
        
        second_filter = []
        for pose_and_data in first_filter:
            if pose_and_data.orientation != Orientation.BACK:
                verdict = self.__identifier2.verify((pose_and_data.pose, frame))
                if verdict == Verdict.MATCH:
                    second_filter.append(pose_and_data)
        
        if len(second_filter) == 1:
            target = second_filter[0].pose
            
            self.__spatial_id = self._extract_neck_base(target)
            self.__collision_detected = False

            print("___OK___")
            return target
        else:
            return None
        
    def _extract_neck_base(self, pose: list[Point]):
            shoulder_l = pose[KeypointsIndex.LEFT_SHOULDER.value]
            shoulder_r = pose[KeypointsIndex.RIGHT_SHOULDER.value]
            
            return Point((shoulder_r.x + shoulder_l.x) / 2.0, (shoulder_r.y + shoulder_l.y) / 2.0, (shoulder_r.visibility + shoulder_l.visibility) / 2.0)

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

    def _check_collision(self, closest_pose: list[Point], second_closest_pose: list[Point]):
        """
        Used to check if a collision has happened.

        A collision is verified when the two poses that are closest __spatial_id are overlapping.

        Returns:
            True, if a collision was detected, False otherwise.

        Modifies:
            self.__collision_detected.
        """
    
        shoulder_l_closest = closest_pose[KeypointsIndex.LEFT_SHOULDER.value]
        shoulder_r_closest = closest_pose[KeypointsIndex.RIGHT_SHOULDER.value]

        shoulder_l_second = second_closest_pose[KeypointsIndex.LEFT_SHOULDER.value]
        shoulder_r_second = second_closest_pose[KeypointsIndex.RIGHT_SHOULDER.value]


        neck_base_first = self._extract_neck_base(closest_pose)
                
        shoulder_l_neck_distance = ImageManipulationUtils._calculate_distance_norm(shoulder_l_closest, neck_base_first)
        shoulder_r_neck_distance = ImageManipulationUtils._calculate_distance_norm(shoulder_r_closest, neck_base_first)
        safe_range = max(shoulder_l_neck_distance, shoulder_r_neck_distance)
                
        distance_between_neck_shoulder_l = ImageManipulationUtils._calculate_distance_norm(neck_base_first, shoulder_l_second)
        distance_between_neck_shoulder_r = ImageManipulationUtils._calculate_distance_norm(neck_base_first, shoulder_r_second)

        if distance_between_neck_shoulder_l <= safe_range or distance_between_neck_shoulder_r <= safe_range:
            self.__collision_detected = True
            return True
        
        return False