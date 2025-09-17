"""
streamlit_app.py
Run: streamlit run streamlit_app.py
Provides:
 - replay of historical seed (select timestamp between 2012-2018)
 - continuous hazard plotting
 - candidate generation using physics + generative stub
 - evaluation & NLG logs
"""

import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime
from data_ingest import load_local_omni_csv, fetch_celestrak_tle
from hazard_detector import rule_based_hazard_score
from trajectory_planner import hohmann_delta_v, generate_baseline_transfer
from generative_replanner import sample_candidate_variations
from evaluator import weighted_select
from decision_logger import make_decision_log, save_audit

st.set_page_config(layout="wide")
st.title("ODIN MVP — Hazard-Aware Replanning Demo")

st.sidebar.header("Seed & Data")
seed_ts = st.sidebar.date_input("Choose historical seed date (2012-2018):", value=datetime(2015,3,15))
replay_speed = st.sidebar.slider("Replay speed (sec per step)", 0.1, 2.0, 0.4)

st.sidebar.header("Monitoring")
monitor = st.sidebar.checkbox("Start continuous monitoring", value=False)

# For demo: use synthetic flux generator (like earlier prototype) if no local OMNI provided
from demo_scenarios import synthetic_flux_series
flux = synthetic_flux_series(length_hours=72, seed=int(seed_ts.year + seed_ts.month + seed_ts.day))
hazard_scores = rule_based_hazard_score(pd.DataFrame({'goes_xray': flux, 'proton_flux': flux*1e3}))

# plotting
st.subheader("Solar Hazard Timeline (synthetic demo)")
chart_df = pd.DataFrame({'hour': np.arange(len(flux)), 'flux': flux, 'hazard': hazard_scores})
st.line_chart(chart_df.set_index('hour')[['flux','hazard']])

# monitoring loop (simple)
if monitor:
    placeholder = st.empty()
    depart_hour = 0
    while depart_hour < 24:
        # simulate step
        current_score = hazard_scores[depart_hour]
        placeholder.metric("Current hazard score", f"{current_score:.3f}", delta=None)

        # if hazard score exceeds threshold -> trigger replanning
        if current_score > 0.03:
            st.warning(f"Hazard detected at hour {depart_hour}: score={current_score:.3f} — triggering replanning")

            # baseline Hohmann LEO->GEO
            r1 = 6371e3 + 700e3
            r2 = 6371e3 + 35786e3
            dv1, dv2, t = hohmann_delta_v(r1, r2)
            baseline_eval = {
                "candidate": {"name": "Baseline Hohmann"},
                "dv": dv1 + dv2,
                "time_h": t/3600.0,
                "rad": np.mean(hazard_scores[depart_hour:depart_hour+int(t/3600.0)+1])
            }

            # generative candidates
            gen_cands = sample_candidate_variations(
                {"dv1": dv1, "dv2": dv2, "transfer_time_s": t},
                n_samples=6, noise_scale=1.0
            )

            evals = []
            for g in gen_cands:
                evals.append({
                    "candidate": {"name": g['name']},
                    "dv": g['dv_total'],
                    "time_h": g['time_s']/3600.0,
                    "rad": np.mean(hazard_scores[depart_hour:depart_hour + max(1, int(g['time_s']/3600.0))])
                })

            # select best
            best_idx, scores = weighted_select(evals, weights=(0.5, 0.3, 0.2))
            selected_eval = evals[best_idx]

            # make decision log
            nlg, audit = make_decision_log(
                selected_eval,
                baseline_eval,
                {"scores": scores},
                timestamp=str(datetime.utcnow())
            )

            st.markdown("#### Decision Log (NLG)")
            st.code(nlg)
            save_audit(audit, path="audit_logs")

        time.sleep(replay_speed)
        depart_hour += 1
