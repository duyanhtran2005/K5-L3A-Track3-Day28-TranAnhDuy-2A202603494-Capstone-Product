"""CP3 · Xác định phần hỏng đầu tiên của mỗi lượt chạy."""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    if not isinstance(value, str):
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def tag_failure(trace: dict) -> str | None:
    checker = trace["checker"]
    passed = checker["pass"]
    if checker.get("read_from") != "state" and checker.get("state_pass", passed) != passed:
        return "CHECKER"
    if passed:
        return None

    steps, gold = trace["steps"], trace["gold"]
    voice, receipt = steps.get("voice"), steps.get("receipt")
    if voice is None or receipt is None:
        return "SENSE"
    slots = gold["slots"]
    day = receipt.get("delivered_date")
    if (voice.get("order_id") != slots["voice_order_id"]
            or receipt.get("order_id") != slots["receipt_order_id"]
            or normalize_date(day) != slots["delivered_date"]):
        return "SENSE"
    if day is not None and (not isinstance(day, str) or not re.fullmatch(DATE_PATTERN, day)):
        return "CONTRACT"

    knowledge = steps.get("knowledge") or {}
    memory = steps.get("memory") or {}
    if (knowledge.get("policy_id") != gold["policy_id"]
            or (gold["outcome"] != "ASK_BACK" and memory.get("prior_comp") != gold["prior_comp"])):
        return "KNOW"

    decision = steps.get("decision") or {}
    if decision.get("outcome") != gold["outcome"] or decision.get("amount") != gold["amount"]:
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    counts = Counter(map(tag_failure, traces))
    return {label: counts[label] for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    candidates = [label for label, count in table.items() if count > 0]
    return min(candidates, key=lambda label: (-table[label] / fix_cost[label], label), default=None)


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    table = {}
    for trace in traces:
        label = tag_failure(trace)
        if label is not None:
            counts = table.setdefault(trace["kind"], {})
            counts[label] = counts.get(label, 0) + 1
    return table
