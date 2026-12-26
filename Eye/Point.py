class Point:
    """Class that defines a 2D point and it's visibilty"""

    def __init__(self, x: float, y: float, visibility: float):
        """
        class constructor
        
        Args:
            x: x axis value, must be between 0 and 1
            y: y axis value, must be between 0 and 1
            visibility: visibility score, must be between 0 and 1
        """
        
        self.__x = x
        self.__y = y
        self.__visibility = visibility

    @property
    def x(self):
        return self.__x

    @property
    def y(self):
        return self.__y

    @property
    def visibility(self):
        return self.__visibility