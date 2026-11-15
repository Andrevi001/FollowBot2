from Identifier.FaceIdentifiers.FaceIdentifier import FaceIdentifier
import config
import cv2
from Identifier.Verdict import Verdict
import numpy as np

class FaceIdentifierSFace(FaceIdentifier):
    def __init__(self):
        """
        Class constructor
        """
        
        self.__recognizer = cv2.FaceRecognizerSF.create(
            model="Models/face_recognition_sface_2021dec.onnx",
            config=""
        )
        self.__embedding = None
    
    def enroll(self, samples):

        embeddings = []
        for sample in samples:
            pose, frame = sample
            aligned_face = self._preprocessing((pose, frame))
            features = self.__recognizer.feature(aligned_face)
            embeddings.append(features)
        
        embeddings = np.array(embeddings)
        
        self.__embedding = np.mean(embeddings, axis=0)
    
    def verify(self, sample):
        if self.__embedding is None:
            return Verdict.NOT_ENROLLED
        
        aligned_subject = self._preprocessing(sample)
        
        if aligned_subject is None:
            return Verdict.NOT_VERIFIABLE
        
        subject_features = self.__recognizer.feature(aligned_subject)
        subject_score = self.__recognizer.match(self.__embedding, subject_features, cv2.FaceRecognizerSF_FR_NORM_L2)
        print(subject_score)
            
        if subject_score <= config.face_id_SFace_max_distance:
            return Verdict.MATCH
        else:
            return Verdict.NO_MATCH
            
    
    def _preprocessing(self, sample):
        
        pose, frame = sample
        
        face_landmarks_pixel = np.array([
            [pose[2].x * config.width, pose[2].y * config.height], 
            [pose[5].x * config.width, pose[5].y * config.height], 
            [pose[0].x * config.width, pose[0].y * config.height], 
            [pose[9].x * config.width, pose[9].y * config.height], 
            [pose[10].x * config.width, pose[10].y * config.height]
        ], dtype=np.float32)
        
        ArcFace_ideal_points = np.array([
            [38.2946, 51.6963],
            [73.5318, 51.5014],
            [56.0252, 71.7366],
            [41.5493, 92.3655],
            [70.7299, 92.2041]
        ], dtype=np.float32)
        
        transformation_matrix, _ = cv2.estimateAffinePartial2D(
            face_landmarks_pixel,
            ArcFace_ideal_points
        )
        
        if transformation_matrix is None:
            return None
        
        aligned_face = cv2.warpAffine(
            frame.numpy_view().copy(),
            transformation_matrix,
            (112, 112)
        )
        
        return aligned_face