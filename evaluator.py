"""
evaluator.py
- Multi-objective evaluation, normalization, optional Pareto computation using pymoo
"""

import numpy as np

def normalize_metrics(values):
    arr = np.array(values)
    rng = arr.max() - arr.min()
    if rng < 1e-12:
        return np.zeros_like(arr)
    return (arr - arr.min()) / rng

def weighted_select(candidates, weights=(0.5,0.3,0.2)):
    """
    candidates: list of dicts {'dv','time_h','rad'}
    weights: (w_rad, w_dv, w_time) - must sum to 1
    """
    dvs = normalize_metrics([c['dv'] for c in candidates])
    times = normalize_metrics([c['time_h'] for c in candidates])
    rads = normalize_metrics([c['rad'] for c in candidates])
    scores = []
    for i,c in enumerate(candidates):
        score = weights[0]*rads[i] + weights[1]*dvs[i] + weights[2]*times[i]
        scores.append(score)
    best_idx = int(np.argmin(scores))
    return best_idx, scores
