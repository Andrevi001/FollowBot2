from Identifier.FaceIdentifiers.FaceIdentifierTraditional import FaceIdentifierTraditional
import cv2
import numpy as np
from Identifier.Verdict import Verdict
import config


class FaceIdentifierLBPH(FaceIdentifierTraditional):
    def __init__(self, id_size):
        """
        Class constructor
        """

        super().__init__(id_size)
        self.__enrolled = False
        self.__identifier = cv2.face.LBPHFaceRecognizer_create(
            radius=1,
            neighbors=8,
            grid_x=4,
            grid_y=4
        )
        
    def enroll(self, samples):
        
        gray_frames = []
        
        for sample in samples:

            gray_and_resized = self._preprocessing(sample)
            
            if gray_and_resized is not None:
                gray_frames.append(gray_and_resized)
        
        labels = np.zeros(len(gray_frames), dtype=np.int32)
        
        self.__identifier.train(gray_frames, labels)
        
        self.__enrolled = True
    
    def verify(self, sample):
        if not self.__enrolled:
            return Verdict.NOT_ENROLLED
        
        gray_and_resized = self._preprocessing(sample)

        if gray_and_resized is None:
            return Verdict.NOT_VERIFIABLE
        
        label, distance = self.__identifier.predict(gray_and_resized)
        
        max_distance = 4 * self.__identifier.getGridX() * self.__identifier.getGridY()
        similarity = 1 - distance/max_distance
        print(similarity)
        
        if similarity >= config.face_id_LBPH_threshold:
            return Verdict.MATCH
        else:
            return Verdict.NO_MATCH    