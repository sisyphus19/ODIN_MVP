"""
hazard_detector.py
- Turn time-series features (X-ray flux, proton flux, solar wind) into hazard score [0,1].
- Provides two modes:
  1) rule-based thresholds (fast)
  2) ML-based (LSTM placeholder) — skeleton to plug trained model.
"""

import numpy as np
import pandas as pd

def rule_based_hazard_score(df, xray_col='goes_xray', proton_col='proton_flux'):
    """Simple mapping to hazard score 0..1."""
    # normalize each variable to 0..1 based on practical ranges (user tune)
    x = df[xray_col].fillna(0).values
    p = df[proton_col].fillna(0).values
    # example scaling constants (tune with real data)
    xnorm = np.clip(np.log1p(x)/np.log1p(1e-4), 0, 1)
    pnorm = np.clip(np.log1p(p)/np.log1p(1000), 0, 1)
    score = 0.6*pnorm + 0.4*xnorm
    return score

# ML placeholder: the user can train an LSTM to forecast flux and map alarms -> 1.0
def ml_hazard_predictor(model, feature_series):
    """
    model: a trained PyTorch/Keras model that outputs a probability of hazardous event per timestep.
    feature_series: numpy array shape (T, features)
    returns: hazard score array (T,)
    """
    # This is a wrapper; real code depends on model framework.
    preds = model.predict(feature_series)  # pseudo
    return preds.squeeze()

if __name__ == "__main__":
    print("hazard_detector ready. Use rule_based_hazard_score for fast demos.")
