"""CP4 · So có cặp hai lần chạy trên cùng manifest."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    table = {"both_pass": 0, "both_fail": 0, "fixed": 0, "broken": 0}
    verdicts = {
        (True, True): "both_pass",
        (False, False): "both_fail",
        (False, True): "fixed",
        (True, False): "broken",
    }
    for case_id in before.keys() & after.keys():
        table[verdicts[before[case_id], after[case_id]]] += 1
    return table


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    n = fixed + broken
    tail = sum(comb(n, i) for i in range(min(fixed, broken) + 1))
    return min(1.0, 2 * tail / (1 << n))


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    return sha_before.strip() == sha_after.strip() == frozen_sha.strip()


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    prior_cases = before["case_pass_hat_k"]
    current_cases = after["case_pass_hat_k"]
    paired = paired_table(prior_cases, current_cases)
    prior_cost = before["cost_per_solved_vnd"]
    current_cost = after["cost_per_solved_vnd"]
    cost_delta = 0.0 if prior_cost == current_cost else current_cost - prior_cost
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": mcnemar_exact_p(paired["fixed"], paired["broken"]),
        "delta_pass_hat_k": round(after["pass_hat_k"] - before["pass_hat_k"], 4),
        "delta_cost_per_solved_vnd": round(cost_delta, 4),
        "regressed_cases": sorted(case_id for case_id in prior_cases.keys() & current_cases.keys()
                                  if prior_cases[case_id] and not current_cases[case_id]),
    }
