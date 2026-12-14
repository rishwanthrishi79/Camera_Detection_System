import sys
import os
import pytest
import numpy as np

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from ml.pipeline import SafetySurveillancePipeline


def test_ai_pipeline_execution():
    pipeline = SafetySurveillancePipeline(fusion_strategy="ATTENTION")
    
    # Create synthetic test frame (720x1280 RGB image)
    test_frame = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    
    result = pipeline.process_frame_sequence(
        frame=test_frame,
        event_id_str="unittest_001"
    )

    assert result is not None
    assert "predicted_class" in result
    assert "confidence" in result
    assert "backbone_weights" in result
    assert "risk_score" in result
    assert "heatmap_path" in result

    # Verify backbone weights sum approximately to 1.0
    weights = result["backbone_weights"]
    total_weight = weights["cnn_weight"] + weights["vit_weight"] + weights["temporal_weight"]
    assert pytest.approx(total_weight, abs=0.05) == 1.0

    # Verify heatmap image file creation
    assert os.path.exists(os.path.join("c:/project/SmartCitySystem", result["heatmap_path"]))
