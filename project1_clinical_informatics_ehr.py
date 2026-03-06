"""
Clinical Informatics & EHR Integration Analytics — NYGH / Meditech Style
Author: Nicholas Steven
Target Role: Clinical Informatics Analyst — North York General Hospital
Repo: github.com/nicholasstevenr/NorthYorkGeneral-health-data-project

HL7 interface monitoring, ADT duplicate detection, lab misroute analysis,
pharmacy EMAR latency SPC, HIMSS EMRAM readiness scoring.
"""

import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings("ignore")

INTERFACES  = ["ADT A01","ADT A02","ADT A03","ADT A08","ORU R01","RDE Order"]
LAB_TYPES   = ["Chemistry","Hematology","Microbiology","Blood Bank","Pathology"]
PROVIDERS   = ["Medicine","Surgery","Cardiology","Emerg","Obstetrics","Psychiatry"]
np.random.seed(42)


def simulate_hl7_interface_logs(n_days: int = 90, seed: int = 42) -> pd.DataFrame:
    """Simulate 90 days of HL7 interface message logs."""
    rng  = np.random.default_rng(seed)
    msgs = []
    for day in range(n_days):
        for interface in INTERFACES:
            # Volume varies by type
            base_vol = {"ADT A01":180,"ADT A02":90,"ADT A03":160,
                        "ADT A08":240,"ORU R01":520,"RDE Order":310}
            vol = int(rng.normal(base_vol[interface], base_vol[interface]*0.1))
            # Failure rate: higher during maintenance windows (days 30, 60)
            maint  = (day in [30, 60])
            f_rate = 0.004 + (0.017 if maint else 0) + rng.normal(0, 0.001)
            f_rate = max(0, f_rate)
            failures  = rng.binomial(vol, f_rate)
            msgs.append({
                "day": day, "interface": interface,
                "volume": vol, "failures": failures,
                "failure_rate": failures / vol if vol > 0 else 0,
                "maintenance_day": int(maint),
            })
    df = pd.DataFrame(msgs)
    print(f"\n── HL7 Interface Summary ──")
    for intf in INTERFACES:
        sub = df[df["interface"] == intf]
        print(f"  {intf}: mean fail rate {sub['failure_rate'].mean()*100:.2f}%")
    return df


def adt_duplicate_detection(n_admits: int = 8000, seed: int = 42) -> pd.DataFrame:
    """Detect duplicate A01 admit events (same MRN within 2 hours)."""
    rng  = np.random.default_rng(seed)
    mrns = [f"MRN{i:07d}" for i in range(6500)]
    pat  = rng.choice(mrns, n_admits)
    times= pd.date_range("2025-01-01", periods=n_admits, freq="10min")[:n_admits]
    df   = pd.DataFrame({"mrn": pat, "admit_time": times}).sort_values(["mrn","admit_time"])
    df["prev_admit"] = df.groupby("mrn")["admit_time"].shift(1)
    df["gap_hours"]  = (df["admit_time"] - df["prev_admit"]).dt.total_seconds() / 3600
    duplicates = df[df["gap_hours"] < 2].copy()
    dup_rate   = len(duplicates) / n_admits * 100
    print(f"\n── ADT Duplicate Detection ──")
    print(f"  Total A01 events: {n_admits:,}")
    print(f"  Probable duplicates (<2h gap): {len(duplicates)} ({dup_rate:.2f}%)")
    return duplicates


def lab_misroute_analysis(n_results: int = 15000, seed: int = 42) -> pd.DataFrame:
    """Lab ORU R01 misroute rate by lab type."""
    rng = np.random.default_rng(seed)
    lab_type = rng.choice(LAB_TYPES, n_results, p=[0.45,0.25,0.15,0.08,0.07])
    # Microbiology has highest misroute (locum provider gap)
    misroute_rate = {
        "Chemistry":0.005,"Hematology":0.006,"Microbiology":0.014,
        "Blood Bank":0.008,"Pathology":0.007
    }
    misrouted = np.array([rng.random() < misroute_rate[lt] for lt in lab_type])
    df = pd.DataFrame({"lab_type": lab_type, "misrouted": misrouted.astype(int)})
    grp = df.groupby("lab_type").agg(n=("misrouted","count"),
                                      misroutes=("misrouted","sum")).reset_index()
    grp["misroute_rate_pct"] = grp["misroutes"] / grp["n"] * 100
    print("\n── Lab Result Misroute Rate ──")
    print(grp.round(2).to_string(index=False))
    return grp


def pharmacy_emar_latency_spc(n_days: int = 90, seed: int = 42) -> pd.DataFrame:
    """Daily mean EMAR latency XmR chart."""
    rng = np.random.default_rng(seed)
    # Overnight pharmacy understaffed: higher latency
    base = 8.2 + 3.5 * (rng.random(n_days) < 0.12)  # ~12% overnight spikes
    latency = rng.normal(base, 1.5).clip(2, 40)
    xbar  = latency.mean()
    mr    = np.abs(np.diff(latency)).mean()
    ucl   = xbar + 2.66 * mr
    lcl   = max(0, xbar - 2.66 * mr)
    df    = pd.DataFrame({
        "day": range(n_days), "mean_latency_min": latency.round(1),
        "cl": xbar, "ucl": ucl, "lcl": lcl,
        "signal": (latency > ucl) | (latency < lcl)
    })
    print(f"\n── Pharmacy EMAR Latency XmR ──")
    print(f"  Mean={xbar:.1f}min  UCL={ucl:.1f}min  Signals={df['signal'].sum()}")
    return df


def himss_emram_scorecard() -> pd.DataFrame:
    """HIMSS EMRAM Stage 6 readiness scoring across 8 capability domains."""
    domains = [
        ("Closed-Loop Medication",       3),
        ("CPOE with CDS",                3),
        ("Nursing Documentation",        3),
        ("Physician Documentation",      3),
        ("Patient Education",            2),
        ("Analytics & Reporting",        2),
        ("Interoperability (FHIR/HL7)",  3),
        ("Data Governance & Security",   4),
    ]
    df = pd.DataFrame(domains, columns=["domain","current_score"])
    df["stage6_threshold"] = 3
    df["gap"] = df["stage6_threshold"] - df["current_score"]
    df["status"] = df["gap"].apply(lambda x: "MET" if x <= 0 else f"GAP ({x})")
    print("\n── HIMSS EMRAM Stage 6 Readiness ──")
    print(df.to_string(index=False))
    print(f"  Domains at Stage ≥3: {(df['current_score'] >= 3).sum()} / {len(df)}")
    return df


if __name__ == "__main__":
    hl7  = simulate_hl7_interface_logs()
    dups = adt_duplicate_detection()
    lab  = lab_misroute_analysis()
    rx   = pharmacy_emar_latency_spc()
    himss= himss_emram_scorecard()
