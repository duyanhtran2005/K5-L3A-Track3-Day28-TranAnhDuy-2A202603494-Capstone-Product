"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(r"Ngày giao:\s*(\S+)")


def _parse_date(raw: str) -> str | None:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md)."""
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [block["text"] for block in blocks], "ask_back": False}
    for block in blocks:
        text = block["text"]
        order = _ID.search(text)
        if order and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = order[1], list(block["bbox"])
        delivery = _DATE.search(text)
        if delivery and out["delivered_date"] is None:
            day = _parse_date(delivery[1])
            if day is not None:
                out["delivered_date"], out["date_bbox"] = day, list(block["bbox"])
    out["ask_back"] = out["delivered_date"] is None
    return out
