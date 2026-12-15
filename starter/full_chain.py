"""CP2 · Chỉ số trọn chuỗi, tính theo docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    by_case = defaultdict(list)
    for trace in traces:
        by_case[trace["case_id"]].append(trace["checker"]["pass"])
    return dict(by_case)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    n = sum(map(len, by_case.values()))
    return sum(map(sum, by_case.values())) / n if n else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    return sum(map(all, by_case.values())) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if not n:
        return 0.0, 1.0
    p = successes / n
    z_squared = z * z
    denominator = 1 + z_squared / n
    center = (p + z_squared / (2 * n)) / denominator
    radius = z * math.sqrt((p * (1 - p) + z_squared / (4 * n)) / n) / denominator
    return max(0.0, center - radius), min(1.0, center + radius)


def cost_per_solved(total_cost: float, solved: int) -> float:
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    rank = max(1, math.ceil(q / 100 * len(values)))
    return sorted(values)[rank - 1]


def summarize_runs(traces: list[dict]) -> dict:
    by_case = runs_by_case(traces)
    case_pass = {case_id: all(by_case[case_id]) for case_id in sorted(by_case)}
    kinds = {trace["case_id"]: trace["kind"] for trace in traces}
    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        cases = [passed for case_id, passed in case_pass.items() if kinds[case_id] == kind]
        by_kind[kind] = {
            "cases": len(cases),
            "pass_hat_k": round(sum(cases) / len(cases), 4) if cases else 0.0,
        }
    cost = sum(trace["cost_vnd"] for trace in traces)
    latencies = [trace["latency_ms"] for trace in traces]
    ci = wilson_interval(sum(case_pass.values()), len(case_pass))
    return {
        "n_cases": len(by_case),
        "k": max(map(len, by_case.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(bound, 4) for bound in ci],
        "total_cost_vnd": round(cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(cost, sum(map(sum, by_case.values()))), 4),
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_pass,
    }
