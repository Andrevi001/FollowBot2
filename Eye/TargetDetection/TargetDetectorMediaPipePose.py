from TargetDetection.TargetDetector import TargetDetector
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from Point import Point
import numpy as np
import threading

class TargetDetectorMediaPipePose(TargetDetector):
    """Class for asynchronous target detection using MediaPipe PoseLandmarker."""

    MEDIAPIPE_INDICES = [
         0, 5, 2, 7,
         8,11,12,13,
        14,15,16,23,
        24,25,26,27,
        28
    ]

    def __init__(self):
        """Class constructor"""

        self.__new_targets = []
        self.__detection_frame = None
        self.__new_data = False
        self.__lock = threading.Lock()
        self.__timestamp = 0
        base_options = python.BaseOptions(model_asset_path='Models/pose/MediaPipe/pose_landmarker_lite.task')

        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.LIVE_STREAM,
            num_poses=3,
            result_callback=self._internal_callback
        )

        self.detector = vision.PoseLandmarker.create_from_options(options)

    def detect_async(self, frame):
        
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)

        self.detector.detect_async(mp_image, self.__timestamp)
        self.__timestamp = self.__timestamp + 1


    def _internal_callback(self, result, output_image, _timestamp_ms):
        """
        Used as an internal callback for the asynchronous detection, required by self.detector

        Args:
            result: detection results, pose_landmarks and pose_world_landmarks.
            output_image: the original frame on which the target detection was processed.
            _timestamp_ms: time stamp in ms of the original frame.        
        """

        targets = []

        if result.pose_landmarks:
            for person_landmarks in result.pose_landmarks:
                pose = []
                for kps in person_landmarks:
                    pose.append(Point(kps.x, kps.y, kps.visibility))

                targets.append(pose)

        with self.__lock:
            self.__new_targets = self._standard_list_of_point(targets)
            self.__new_data = True
            self.__detection_frame = output_image.numpy_view()

    def get_targets(self):
        
        with self.__lock:
            is_new = self.__new_data
            self.__new_data = False
            return self.__new_targets, self.__detection_frame, is_new

    def close(self):

        self.detector.close()
    
    def _standard_list_of_point(self, targets: list[list[Point]]):
        """
        Used to map the 33 MediaPipePose pose landmarks to the 17 standard points described by TargetDetector
        """
        
        standard_poses = []
        for target in targets:
            pose = [target[index] for index in TargetDetectorMediaPipePose.MEDIAPIPE_INDICES]
            standard_poses.append(pose)
        
        return standard_poses
