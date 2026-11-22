from dataclasses import dataclass

@dataclass
class AnalysisResult:
    true_positive_rate: float
    false_positive_rate: float
    accuracy: float
    precision: float
    avg_TP_score: float | None
    avg_FP_score: float | None

    def __str__(self):
        return (
            f"AnalysisResult:\n"
            f"  True Positive Rate: {self.true_positive_rate:.3f}\n"
            f"  False Positive Rate: {self.false_positive_rate:.3f}\n"
            f"  Accuracy: {self.accuracy:.3f}\n"
            f"  Precision: {self.precision:.3f}\n"
            f"  Average TP Score: {self.avg_TP_score}\n"
            f"  Average FP Score: {self.avg_FP_score}"
        )