from abc import abstractmethod
from Identifier.Identifier import Identifier
from Point import Point
import mediapipe as mp
import numpy as np

class FaceIdentifier(Identifier):

    @abstractmethod
    def _preprocessing(self, sample: tuple[list[Point], mp.Image]) -> np.ndarray:
        """
        Prepares the given sample for facial identification.
        
            Args:
                sample: Tuple containing pose landmarks and corresponing frame
            
            Returns:
                np.ndarray frame containing the subject's face, with the neccessary specifications.
        """