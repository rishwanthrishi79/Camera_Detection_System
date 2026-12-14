from typing import Dict, Any, Tuple


class RiskScoringEngine:
    """
    Configurable Dynamic Risk Scoring Engine
    Calculates 0-100 normalized risk score based on multi-factor event parameters.
    """
    SEVERITY_WEIGHTS = {
        "NORMAL": 0,
        "LOITERING": 20,
        "CROWD_FORMATION": 35,
        "ABANDONED_OBJECT": 45,
        "INTRUSION": 60,
        "FALL_DETECTION": 65,
        "TRAFFIC_INCIDENT": 70,
        "VIOLENCE": 85,
        "FIGHTING": 90
    }

    def __init__(
        self,
        confidence_weight: float = 0.25,
        duration_weight: float = 0.15,
        crowd_factor_weight: float = 0.15,
        zone_sensitivity_weight: float = 0.15
    ):
        self.confidence_weight = confidence_weight
        self.duration_weight = duration_weight
        self.crowd_factor_weight = crowd_factor_weight
        self.zone_sensitivity_weight = zone_sensitivity_weight

    def calculate_risk_score(
        self,
        event_type: str,
        confidence: float,
        duration_seconds: float = 0.0,
        person_count: int = 1,
        zone_sensitivity: float = 1.0
    ) -> Tuple[int, str]:
        """
        Returns (risk_score_0_100, severity_classification)
        """
        base_severity = self.SEVERITY_WEIGHTS.get(event_type.upper(), 30)

        # 1. AI Confidence Factor (0 - 25 pts)
        conf_score = min(25.0, confidence * 25.0)

        # 2. Event Duration Factor (0 - 15 pts)
        dur_score = min(15.0, (duration_seconds / 60.0) * 5.0)

        # 3. Crowd Multiplier Factor (0 - 15 pts)
        crowd_score = min(15.0, (person_count / 10.0) * 15.0)

        # 4. Zone Sensitivity Factor (0 - 15 pts)
        zone_score = min(15.0, (zone_sensitivity - 1.0) * 15.0)

        # Total Raw Score
        raw_score = (base_severity * 0.40) + conf_score + dur_score + crowd_score + zone_score
        final_score = int(max(0, min(100, round(raw_score))))

        # Classify Severity Level
        if final_score <= 25:
            severity_level = "LOW"
        elif final_score <= 50:
            severity_level = "MEDIUM"
        elif final_score <= 75:
            severity_level = "HIGH"
        else:
            severity_level = "CRITICAL"

        return final_score, severity_level


risk_engine = RiskScoringEngine()
