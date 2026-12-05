"""Engine B: Reusable Statistical Engine (Pandas & NumPy) over actual stored AttackHistory."""
from __future__ import annotations

from collections import Counter
from typing import Any

import numpy as np
import pandas as pd

MIN_RELIABLE_SAMPLES = 3


class StatisticalEngine:
    """Computes metrics strictly from actual stored player attack records."""

    @staticmethod
    def sample_confidence(n: int, scale: float = 10.0) -> float:
        """Sample-size-aware confidence in [0, 1): approaches 1 asymptotically as n grows."""
        if n <= 0:
            return 0.0
        return round(float(1.0 - np.exp(-n / scale)), 3)

    @staticmethod
    def exponential_moving_average(values: list[float], alpha: float = 0.35) -> float | None:
        if not values:
            return None
        ema = float(values[0])
        for v in values[1:]:
            ema = alpha * float(v) + (1.0 - alpha) * ema
        return round(ema, 2)

    def summarize_history(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        """Compute full statistical summary from AttackHistory-like dicts."""
        n = len(rows)
        if n == 0:
            return {
                "total_attacks": 0,
                "sufficient_data": False,
                "data_notice": "No attack history recorded yet. Never extrapolate performance without data.",
                "win_rate": None,
                "mean_stars": None,
                "median_stars": None,
                "mean_destruction": None,
                "median_destruction": None,
                "ema_destruction": None,
                "ema_win_rate": None,
                "strategy_comparison": [],
                "troop_combination_frequencies": [],
                "mistake_frequencies": [],
                "trends": [],
                "statistical_confidence": 0.0,
            }

        df = pd.DataFrame(rows)
        df["is_win"] = (df["result"] == "win").astype(float)

        dests = df["destruction_percentage"].dropna().astype(float)
        stars = df["stars"].dropna().astype(float)

        win_rate = round(float(df["is_win"].mean() * 100.0), 1)
        mean_stars = round(float(stars.mean()), 2) if not stars.empty else None
        median_stars = round(float(stars.median()), 2) if not stars.empty else None
        mean_dest = round(float(dests.mean()), 1) if not dests.empty else None
        median_dest = round(float(dests.median()), 1) if not dests.empty else None

        ema_dest = self.exponential_moving_average(dests.tolist())
        ema_wr = self.exponential_moving_average((df["is_win"] * 100.0).tolist())

        # Strategy-wise comparison
        strat_comp = []
        if "strategy_name" in df.columns:
            for sname, grp in df.dropna(subset=["strategy_name"]).groupby("strategy_name"):
                g_dest = grp["destruction_percentage"].dropna().astype(float)
                g_stars = grp["stars"].dropna().astype(float)
                strat_comp.append({
                    "strategy_name": str(sname),
                    "attacks": int(len(grp)),
                    "wins": int(grp["is_win"].sum()),
                    "win_rate": round(float(grp["is_win"].mean() * 100.0), 1),
                    "avg_destruction": round(float(g_dest.mean()), 1) if not g_dest.empty else None,
                    "avg_stars": round(float(g_stars.mean()), 2) if not g_stars.empty else None,
                })
            strat_comp.sort(key=lambda x: -(x["win_rate"] or 0.0))

        # Troop combination frequencies
        comp_counts: Counter[str] = Counter()
        mistake_counts: Counter[str] = Counter()
        for r in rows:
            tc = r.get("troop_composition") or {}
            if tc:
                comp_counts[", ".join(sorted(f"{k}:{v}" for k, v in tc.items()))] += 1
            for m in r.get("mistakes") or []:
                mistake_counts[m] += 1

        trends = [
            {
                "battle_id": r.get("battle_id"),
                "date": r.get("battle_date"),
                "result": r.get("result"),
                "stars": r.get("stars"),
                "destruction_percentage": r.get("destruction_percentage"),
                "strategy_name": r.get("strategy_name"),
            }
            for r in rows[-20:]
        ]

        sufficient = n >= MIN_RELIABLE_SAMPLES
        notice = (
            f"Computed from {n} actual recorded attack(s)."
            if sufficient
            else f"Limited sample size ({n}/{MIN_RELIABLE_SAMPLES} attacks): treat statistical trends as preliminary."
        )

        return {
            "total_attacks": n,
            "sufficient_data": sufficient,
            "data_notice": notice,
            "win_rate": win_rate,
            "mean_stars": mean_stars,
            "median_stars": median_stars,
            "mean_destruction": mean_dest,
            "median_destruction": median_dest,
            "ema_destruction": ema_dest,
            "ema_win_rate": round(ema_wr, 1) if ema_wr is not None else None,
            "strategy_comparison": strat_comp,
            "troop_combination_frequencies": [{"combination": k, "count": v} for k, v in comp_counts.most_common(5)],
            "mistake_frequencies": [{"mistake": k, "count": v} for k, v in mistake_counts.most_common(5)],
            "trends": trends,
            "statistical_confidence": self.sample_confidence(n),
        }
