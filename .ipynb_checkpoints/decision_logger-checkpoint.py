from jinja2 import Template
import json
import os

# Jinja2 template
TEMPLATE = Template("""
Decision time: {{ timestamp }}
Selected: {{ candidate.name }}
Δv_total (m/s): {{ "%.2f" % dv }} (Δv %% vs baseline: {{ "%+.1f" % dv_pct }})
Transfer time (h): {{ "%.2f" % time_h }} (Δt %% vs baseline: {{ "%+.1f" % time_pct }})
Radiation exposure (norm): {{ "%.3f" % rad }} (reduction vs baseline: {{ "%+.1f" % rad_red }})
Rationale: {{ rationale }}

Metrics table:
{{ metrics }}
""")


def make_decision_log(eval_entry, baseline_entry, metrics, timestamp):
    candidate = eval_entry["candidate"]
    dv = eval_entry["dv"]
    time_h = eval_entry["time_h"]
    rad = eval_entry.get("rad", eval_entry.get("radiation", 0.0))  # handle both

    base_dv = baseline_entry["dv"]
    base_time = baseline_entry["time_h"]
    base_rad = baseline_entry.get("rad", baseline_entry.get("radiation", 0.0))

    dv_pct = 100.0 * (dv - base_dv) / (base_dv or 1e-9)
    time_pct = 100.0 * (time_h - base_time) / (base_time or 1e-9)
    rad_red = 100.0 * (1.0 - rad / (base_rad or rad or 1e-9))

    rationale = "ODIN prioritized radiation safety, balancing Δv and time."

    txt = TEMPLATE.render(
        timestamp=timestamp,
        candidate=candidate,
        dv=dv,                 # <-- now passed
        time_h=time_h,         # <-- now passed
        dv_pct=dv_pct,
        time_pct=time_pct,
        rad=rad,
        rad_red=rad_red,
        rationale=rationale,
        metrics=metrics
    )

    audit = {
        "timestamp": timestamp,
        "candidate": candidate,
        "dv": dv,
        "time_h": time_h,
        "radiation": rad,
        "dv_pct": dv_pct,
        "time_pct": time_pct,
        "rad_reduction_pct": rad_red,
        "rationale": rationale
    }

    return txt, audit


def save_audit(audit, path="audit_logs"):
    """Save the audit dictionary as a JSON file inside audit_logs/."""
    os.makedirs(path, exist_ok=True)
    fname = os.path.join(path, f"audit_{audit['timestamp'].replace(':','-')}.json")
    with open(fname, "w") as f:
        json.dump(audit, f, indent=2)
    return fname
