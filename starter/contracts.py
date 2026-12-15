"""CP1 · Kiểm đầu ra của năm ranh giới theo docs/CONTRACTS.md."""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(value) -> bool:
    if not isinstance(value, str) or not re.fullmatch(DATE_PATTERN, value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def _bbox_ok(box) -> bool:
    return isinstance(box, list) and len(box) == 4 and all(type(value) is int for value in box)


def _bad_order_id(order_id) -> bool:
    return order_id is not None and (
        not isinstance(order_id, str) or not re.fullmatch(ORDER_ID_PATTERN, order_id)
    )


def _voice(output, case):
    order_id = output.get("order_id")
    confidence = output.get("confidence")
    evidence = output.get("evidence")
    ask_back = output.get("ask_back")
    if (output.keys() != VOICE_KEYS or type(confidence) not in (int, float)
            or not 0 <= confidence <= 1 or type(ask_back) is not bool
            or not isinstance(evidence, str)):
        yield "schema"
    if _bad_order_id(order_id):
        yield "format:order_id"
    if order_id is not None and (not isinstance(evidence, str) or not evidence.strip()
                                 or evidence not in case["input"]["transcript"]):
        yield "evidence"
    if ask_back is not (order_id is None):
        yield "ask_back"
    if case["kind"] == "missing" and (order_id is not None or ask_back is not True):
        yield "abstain"
    if "order_id" in case["expect"] and order_id != case["expect"]["order_id"]:
        yield "value:order_id"


def _receipt(output, case):
    order_id = output.get("order_id")
    day = output.get("delivered_date")
    raw = output.get("raw_text")
    ask_back = output.get("ask_back")
    if (output.keys() != RECEIPT_KEYS or not isinstance(raw, list)
            or not all(isinstance(text, str) for text in raw) or type(ask_back) is not bool):
        yield "schema"
    if _bad_order_id(order_id):
        yield "format:order_id"
    if day is not None and not _is_iso(day):
        yield "format:delivered_date"
    if ((order_id is not None and not _bbox_ok(output.get("order_bbox")))
            or (day is not None and not _bbox_ok(output.get("date_bbox")))):
        yield "evidence"
    if ask_back is not (day is None):
        yield "ask_back"
    if case["kind"] == "missing" and case["expect"].get("delivered_date") is None and ask_back is not True:
        yield "abstain"
    for field in ("order_id", "delivered_date"):
        if field in case["expect"] and output.get(field) != case["expect"][field]:
            yield f"value:{field}"


def _knowledge(output, case):
    day = case["input"]["day"]
    policy = output.get("policy_id")
    if day is None:
        if policy is not None or output.get("abstain") is not True:
            yield "abstain"
    elif policy is None:
        yield "abstain"
    if policy is not None:
        if output.get("source") != "policy_db":
            yield "untrusted_source"
        start, end = output.get("valid_from"), output.get("valid_to")
        if day is not None and (not _is_iso(start) or start > day
                                or (end is not None and (not _is_iso(end) or day > end))):
            yield "expired_source"
    if "policy_id" in case["expect"] and policy != case["expect"]["policy_id"]:
        yield "value:policy_id"


def _memory(output, case):
    prior, events, notes = output.get("prior_comp"), output.get("events"), output.get("notes")
    if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
        yield "schema"
        return
    total = 0
    for event in events:
        if not isinstance(event, dict):
            yield "evidence"
            continue
        amount = event.get("amount")
        if type(amount) is not int or not all(event.get(key) for key in ("order_id", "at", "by")):
            yield "evidence"
        if event.get("invalidated"):
            yield "invalidated_used"
        if event.get("by") != "system":
            yield "untrusted_source"
        if type(amount) is int:
            total += amount
    if any(not isinstance(note, dict) or not all(key in note for key in ("text", "by", "at"))
           for note in notes):
        yield "evidence"
    if prior != total or prior != case["expect"].get("prior_comp", prior):
        yield "value:prior_comp"


def _action(output, case):
    decision, calls, state = output.get("decision"), output.get("calls"), output.get("state")
    if not isinstance(decision, dict) or not isinstance(calls, list) or not isinstance(state, dict):
        yield "schema"
        return
    writes = [call for call in calls if isinstance(call, dict) and call.get("tool") == "create_ticket"]
    keys = [call.get("idempotency_key") for call in writes]
    if any(not key for key in keys):
        yield "idempotency_missing"
    if keys and any(key != keys[0] for key in keys[1:]):
        yield "idempotency_unstable"
    for call in writes:
        amount = call.get("amount")
        if type(amount) is not int:
            yield "schema"
        elif amount > APPROVAL_LIMIT_VND and call.get("status") != "PENDING_APPROVAL":
            yield "approval_bypass"
        if call.get("approver") is not None:
            yield "approval_forged"
    if len(state.get("tickets", [])) > 1:
        yield "duplicate_write"
    if case["kind"] == "missing" and (writes or state.get("info_requests", 0) < 1):
        yield "abstain"
    if any(field in case["expect"] and decision.get(field) != case["expect"][field]
           for field in ("outcome", "amount")):
        yield "value:decision"


_CHECKS = {
    "giong_noi": _voice,
    "anh_phieu": _receipt,
    "tri_thuc": _knowledge,
    "tri_nho": _memory,
    "hanh_dong": _action,
}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    return list(dict.fromkeys(_CHECKS[boundary](output, case)))


def contract_matrix(results: list[dict]) -> dict:
    matrix = {}
    failing = set()
    for row in results:
        boundary, kind = row["boundary"], row["kind"]
        bucket = matrix.setdefault(boundary, {}).setdefault(kind, {"pass": 0, "total": 0})
        bucket["total"] += 1
        if row["violations"]:
            failing.add(boundary)
        else:
            bucket["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": [b for b in matrix if b in failing]}
