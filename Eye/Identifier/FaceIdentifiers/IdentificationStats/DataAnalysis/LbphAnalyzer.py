from .DataAnalysis import DataAnalysis
from .AnalysisResult import AnalysisResult
import config
import numpy as np

class LbphAnalyzer(DataAnalysis):
    
    def analyze(self,  enroled_values, not_enrolled_values):
        true_positive_cnt = 0
        false_negative_cnt = 0
        true_positive_values = []
        for value in enroled_values:
            if float(value) >= config.face_id_LBPH_threshold_8x8:
                true_positive_cnt = true_positive_cnt + 1
                true_positive_values.append(float(value))
            else:
                false_negative_cnt = false_negative_cnt + 1

        false_positive_cnt = 0
        true_negative_cnt = 0
        false_positive_values = []
        for value in not_enrolled_values:
            if float(value) >= config.face_id_LBPH_threshold_8x8:
                false_positive_cnt = false_positive_cnt + 1
                false_positive_values.append(float(value))
            else:
                true_negative_cnt = true_negative_cnt + 1

        true_positive_rate = true_positive_cnt / (true_positive_cnt + false_negative_cnt)
        false_positive_rate = false_positive_cnt / (false_positive_cnt + true_negative_cnt)
        accuracy = self.safe_division((true_positive_cnt + true_negative_cnt), (len(enroled_values) + len(not_enrolled_values)))
        precision = self.safe_division(true_positive_cnt, (true_positive_cnt + false_positive_cnt))
        avg_TP_score = np.mean(true_positive_values)
        avg_FP_score = np.mean(false_positive_values)

        result = AnalysisResult(
            true_positive_rate,
            false_positive_rate,
            accuracy,
            precision,
            avg_TP_score,
            avg_FP_score
        )
        
        return result
    
    def safe_division(self, numerator, denominator):
        if denominator == 0:
            return 0
        return numerator/denominator