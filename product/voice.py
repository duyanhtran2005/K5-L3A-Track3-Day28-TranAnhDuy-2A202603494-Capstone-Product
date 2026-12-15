"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_ORDER_START = re.compile(r"\b(?:dh[\s-]?([0-9]{3})\b|đê\s+hát\b)", re.I)
_SPOKEN_TOKEN = re.compile(r"\s+([^\W_]+)")


def _spoken_digits(transcript: str, start: int) -> tuple[str, int]:
    end = start
    digits = []
    while token := _SPOKEN_TOKEN.match(transcript, end):
        word = token[1].lower()
        if word in WORD2DIGIT:
            digits.append(WORD2DIGIT[word])
        elif word not in FILLERS:
            break
        end = token.end()
        if len(digits) == 3:
            break
    return "".join(digits), end


def parse(transcript: str) -> dict:
    """Dùng mã đầy đủ cuối cùng và giữ nguyên cụm từ làm bằng chứng."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    for match in _ORDER_START.finditer(transcript):
        digits, end, confidence = match[1], match.end(), 0.95
        if digits is None:
            digits, end = _spoken_digits(transcript, end)
            confidence = 0.8
        if len(digits) == 3:
            out.update(order_id=f"DH-{digits}", confidence=confidence,
                       evidence=transcript[match.start():end], ask_back=False)
    return out
