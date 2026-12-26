from enum import Enum

class Orientation(Enum):
    """
    Enum used to tag a pose's orientation
    """

    FRONT = 1
    BACK = 2
    SIDE = 3