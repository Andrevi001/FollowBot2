from Identifier.FaceIdentifiers.FaceIdentifier import FaceIdentifier
from ImageManipulationUtils import ImageManipulationUtils
import cv2
from TargetDetection.KeypointsIndex import KeypointsIndex

class FaceIdentifierTraditional(FaceIdentifier):

    def __init__(self, id_size):
        """
        Class contructor

        Args:
            id_size : length of the side of the square identification region.
                      The length is expressed in pixels.
                      The region is centered around the subjects nose.   
        """
        self.__id_size = id_size

    def _preprocessing(self, sample):
        
        pose, frame = sample
        
        nose = pose[KeypointsIndex.NOSE_INDEX.value]
        ear_l = pose[KeypointsIndex.LEFT_EAR.value]
        ear_r = pose[KeypointsIndex.RIGHT_EAR.value]
            
        padding = 30
        ear_to_ear_distance = ImageManipulationUtils._calculate_distance_pixels(ear_l, ear_r)
            
        cropped_frame = ImageManipulationUtils._crop_around(frame, nose, round(padding + ear_to_ear_distance))

        if cropped_frame is None:
            return None
            
        gray_frame = cv2.cvtColor(cropped_frame, cv2.COLOR_BGR2GRAY)        
        height, width = gray_frame.shape

        gray_and_resized = gray_frame

        if height >= self.__id_size and width >= self.__id_size:
            gray_and_resized = cv2.resize(gray_frame, (self.__id_size, self.__id_size), interpolation=cv2.INTER_AREA)
        else:
            gray_and_resized = cv2.resize(gray_frame, (self.__id_size, self.__id_size), interpolation=cv2.INTER_LINEAR)
            
        return gray_and_resized 
