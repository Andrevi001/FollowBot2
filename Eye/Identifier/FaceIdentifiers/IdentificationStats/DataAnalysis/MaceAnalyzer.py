from .DataAnalysis import DataAnalysis
from .AnalysisResult import AnalysisResult

class MaceAnalyzer(DataAnalysis):
    
    def analyze(self,  enroled_values, not_enrolled_values):
        true_positive_cnt = 0
        false_negative_cnt = 0
        for value in enroled_values:
            if value == "True":
                true_positive_cnt = true_positive_cnt + 1
            else:
                false_negative_cnt = false_negative_cnt + 1

        false_positive_cnt = 0
        true_negative_cnt = 0
        for value in not_enrolled_values:
            if value == "True":
                false_positive_cnt = false_positive_cnt + 1
            else:
                true_negative_cnt = true_negative_cnt + 1

        true_positive_rate = true_positive_cnt / (true_positive_cnt + false_negative_cnt)
        false_positive_rate = false_positive_cnt / (false_positive_cnt + true_negative_cnt)
        accuracy = (true_positive_cnt + true_negative_cnt) / (len(enroled_values) + len(not_enrolled_values))
        precision = true_positive_cnt / (true_positive_cnt + false_positive_cnt)
        avg_TP_score = None
        avg_FP_score = None

        result = AnalysisResult(
            true_positive_rate,
            false_positive_rate,
            accuracy,
            precision,
            avg_TP_score,
            avg_FP_score
        )
        
        return result