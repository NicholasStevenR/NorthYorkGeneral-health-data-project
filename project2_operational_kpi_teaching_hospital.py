"""
Operational KPI Analytics — Community Teaching Hospital Benchmarking
Author: Nicholas Steven
Target Role: Clinical Informatics Analyst — North York General Hospital
Repo: github.com/nicholasstevenr/NorthYorkGeneral-health-data-project

ALOS efficiency, readmission O/E funnel, NSQIP surgical complications SPC,
ED wait times, patient experience radar.
"""

import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings("ignore")

PROGRAMS = ["Medicine","Surgery","Cardiology","Orthopaedics","Obstetrics","Psychiatry","Oncology"]
np.random.seed(42)


def simulate_hospital_kpis(n_encounters: int = 18000, seed: int = 42) -> pd.DataFrame:
    """Simulate NYGH inpatient encounters with CIHI-aligned indicators."""
    rng = np.random.default_rng(seed)
    program     = rng.choice(PROGRAMS, n_encounters)
    elixhauser  = rng.choice([0,1,2,3], n_encounters, p=[0.40,0.30,0.20,0.10])
    cmg_weight  = rng.exponential(1.0, n_encounters).clip(0.3, 5.0).round(2)
    expected_los = rng.normal(4.5, 1.5, n_encounters).clip(0.5, 20) * cmg_weight
    eff_ratio   = {"Medicine":1.04,"Surgery":1.07,"Cardiology":1.03,
                   "Orthopaedics":1.18,"Obstetrics":0.98,"Psychiatry":1.05,"Oncology":1.02}
    actual_los  = np.array([expected_los[i] * eff_ratio[program[i]] *
                             rng.normal(1.0, 0.15)
                             for i in range(n_encounters)]).clip(0.3, 60)
    readmit_base= 0.085 + 0.02 * elixhauser + rng.normal(0, 0.01, n_encounters)
    readmit     = (rng.random(n_encounters) < np.clip(readmit_base, 0, 0.35)).astype(int)
    ssi         = (rng.random(n_encounters) < 0.021 * (program == "Surgery").astype(float)).astype(int)

    return pd.DataFrame({
        "program": program, "elixhauser": elixhauser,
        "cmg_weight": cmg_weight, "expected_los": expected_los.round(2),
        "actual_los": actual_los.round(2), "readmit_30d": readmit, "ssi": ssi,
        "los_ratio": (actual_los / expected_los.clip(0.1)).round(3),
    })


def alos_efficiency(df: pd.DataFrame) -> pd.DataFrame:
    grp = df.groupby("program").agg(
        n          = ("los_ratio","count"),
        mean_ratio = ("los_ratio","mean"),
        mean_alos  = ("actual_los","mean"),
        mean_exp   = ("expected_los","mean"),
    ).reset_index()
    grp["flag"] = grp["mean_ratio"] > 1.05
    print("\n── ALOS Efficiency Ratio by Program ──")
    print(grp.round(3).to_string(index=False))
    return grp


def readmission_funnel(df: pd.DataFrame) -> pd.DataFrame:
    """Readmission O/E ratio by Elixhauser category; funnel vs. Ontario peer mean."""
    grp = df.groupby("elixhauser").agg(
        n        = ("readmit_30d","count"),
        observed = ("readmit_30d","sum"),
        exp_rate = ("elixhauser", lambda x: (0.085 + 0.02 * x.mean()))
    ).reset_index()
    grp["expected"] = grp["n"] * grp["exp_rate"]
    grp["oe_ratio"] = grp["observed"] / grp["expected"].clip(0.1)
    overall_oe = df["readmit_30d"].sum() / (df["elixhauser"] * 0.02 + 0.085).sum()
    print(f"\n── Readmission O/E (Elixhauser-adjusted) ──")
    print(f"  Overall O/E: {overall_oe:.2f}")
    print(grp.round(3).to_string(index=False))
    return grp


def ssi_spc_pchart(df: pd.DataFrame, n_quarters: int = 8) -> pd.DataFrame:
    """Surgical SSI rate SPC p-chart by quarter."""
    rng  = np.random.default_rng(77)
    surg = df[df["program"] == "Surgery"].copy()
    n_q  = len(surg) // n_quarters
    records = []
    for q in range(n_quarters):
        sub = surg.iloc[q*n_q:(q+1)*n_q]
        p   = sub["ssi"].mean()
        records.append({"quarter": q+1, "n": len(sub), "ssi_rate": p*100})
    qdf  = pd.DataFrame(records)
    pbar = qdf["ssi_rate"].mean() / 100
    qdf["cl"]  = pbar * 100
    qdf["ucl"] = (pbar + 3*np.sqrt(pbar*(1-pbar)/qdf["n"].mean())) * 100
    qdf["lcl"] = max(0, pbar - 3*np.sqrt(pbar*(1-pbar)/qdf["n"].mean())) * 100
    qdf["signal"] = qdf["ssi_rate"] > qdf["ucl"]
    print(f"\n── Surgical SSI SPC p-chart ──")
    print(f"  Mean SSI rate: {pbar*100:.2f}%  UCL: {qdf['ucl'].mean():.2f}%")
    print(f"  Signals: {qdf['signal'].sum()}")
    return qdf


def ed_wait_time_analysis(n_visits: int = 25000, seed: int = 42) -> pd.DataFrame:
    """CTAS 2 90th percentile wait by 4h time block."""
    rng   = np.random.default_rng(seed)
    hour  = rng.choice(range(24), n_visits)
    ctas  = rng.choice([1,2,3,4,5], n_visits, p=[0.03,0.18,0.42,0.28,0.09])
    # Overnight: higher wait
    base_wait = 20 + 8 * ((hour < 6) | (hour >= 22)).astype(int)
    wait = rng.exponential(base_wait[ctas == 2] if (ctas == 2).any() else base_wait, (ctas==2).sum())
    ctas2_idx = np.where(ctas == 2)[0]
    waits_all = np.zeros(n_visits)
    waits_all[ctas2_idx] = rng.exponential(
        base_wait[ctas2_idx], len(ctas2_idx)).clip(2, 180)
    df = pd.DataFrame({"hour": hour, "ctas": ctas, "wait_min": waits_all.round(1)})
    ctas2 = df[df["ctas"] == 2]
    block = ctas2.groupby(ctas2["hour"] // 4)["wait_min"].quantile(0.90).reset_index()
    block.columns = ["block4h","p90_wait"]
    print(f"\n── ED CTAS 2 — 90th Percentile Wait by 4h Block ──")
    print(block.round(1).to_string(index=False))
    print(f"  Overall P90: {ctas2['wait_min'].quantile(0.90):.1f} min (target: 30 min)")
    return block


if __name__ == "__main__":
    df  = simulate_hospital_kpis()
    eff = alos_efficiency(df)
    rdm = readmission_funnel(df)
    ssi = ssi_spc_pchart(df)
    ed  = ed_wait_time_analysis()
