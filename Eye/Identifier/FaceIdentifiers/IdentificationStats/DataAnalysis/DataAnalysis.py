from abc import ABC, abstractmethod
from collections.abc import Iterable
from .AnalysisResult import AnalysisResult

class DataAnalysis(ABC):

    @abstractmethod
    def analyze(self, enroled_values: Iterable[str], not_enrolled_values: Iterable[str]) -> AnalysisResult:
        """
        Analyzes the given dataset.

        Args:
            enroled_values: data relative to know subject
            not_enrolled_values: data relative to an unknown subject.
        Returns:
            AnalysisResult: containing analysis data.
        """
        ...