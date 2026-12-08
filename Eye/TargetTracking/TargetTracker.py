import config
from Point import Point
from TargetTracking.PID import PID
from TargetDetection.KeypointsIndex import KeypointsIndex

class TargetTracker():
    """Class designed for continuous tracking of the target."""

    def __init__(self):
        """
        Class constructor
        """
        self.pid_pan = PID(0.15, 0.04, 0.14)
        self.pid_tilt = PID(0.117, 0.03, 0.12)
        self.deadZone = 0.04

    def processTarget(self, target):
        """
        Used to calculate distance and position Pan&Tilt PID for the target.
        This also returns secondary information such as center of targeting and two Point for the target.
        The two returned points locate the two shoulders.

        Args:
            target: List of pose keypoints for the target.

        Returns:
            tuple: (trackingInfo, secondaryInfo)
            - trackingInfo: next Pan&Tilt values for the target.
            - secondaryInfo: contains secodary information, center and the two Point for the target.
        """

        trackingInfo = None
        secondaryInfo = None

        if target is None:
            return trackingInfo, secondaryInfo

        shoulder_l = target[KeypointsIndex.LEFT_SHOULDER.value]
        shoulder_r = target[KeypointsIndex.RIGHT_SHOULDER.value]

        error_x = 0
        error_y = 0
        center = ()

        neck_base = Point((shoulder_r.x + shoulder_l.x) / 2.0, (shoulder_r.y + shoulder_l.y) / 2.0, (shoulder_r.visibility + shoulder_l.visibility) / 2.0)

        error_x = neck_base.x - 0.5
        error_y = neck_base.y - 0.6
        center = (int(neck_base.x * config.width), int(neck_base.y * config.height))
            
        pan = 0
        if abs(error_x) > self.deadZone: 
            pan = int(round(self.pid_pan.calculatePID(error_x) * 53))    

        tilt = 0
        if abs(error_y) > self.deadZone:
            tilt = int(round(self.pid_tilt.calculatePID(error_y) * 42))

        trackingInfo = (pan, tilt)
        secondaryInfo = (center, shoulder_r, shoulder_l)

        return trackingInfo, secondaryInfo
