"""Highlight classification for FC Seoul.

Stage 1 (exclude, applied first):
  - Shorts, training, press, interviews, live, previews, vlogs, youth (U12/U15/U18).
  - Seoul E-Land FC (``서울E``, ``SeoulE``, ``서울 이랜드``, ``K리그2``) so K League 2
    matches from the shared K League channel are never mixed into FC Seoul.

Stage 2 (include):
  - Must reference FC Seoul (``FC서울``, ``서울``, ``FC Seoul``, ``Seoul``) AND
    match a highlight indicator (``vs``/``vs.``, a score, ``HIGHLIGHTS``, or ``하이라이트``).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

EXCLUDE_TITLE_RE = re.compile(
    r"(?:#shorts|\bshorts\b|쇼츠|숏폼"
    r"|\b(?:training|press|interview|live|preview|vlog|youth)\b"
    r"|훈련|기자회견|인터뷰|프리뷰|직캠|예고|브이로그|유스"
    r"|U-?(?:12|15|18)\b"
    r"|서울\s*이랜드|서울\s*E\b|Seoul\s*E-?Land|SeoulE\b"
    r"|K\s*리그\s*2|\bK\s*League\s*2\b)",
    re.IGNORECASE,
)
EXCLUDE_URL_RE = re.compile(r"/shorts/", re.IGNORECASE)

SEOUL_TEAM_RE = re.compile(
    r"(?:FC\s*서울|(?<![가-힣])서울(?![가-힣])|\bFC\s*Seoul\b|\bSeoul\b)",
    re.IGNORECASE,
)

VS_RE = re.compile(r"\bvs\.?(?=\W|$)", re.IGNORECASE)
SEASON_RE = re.compile(r"\b\d{2,4}[-/]\d{2,4}\b")
SCORE_RE = re.compile(r"(?<!\d)([0-9]|1[0-2])\s*-\s*([0-9]|1[0-2])(?!\d)")
KEYWORD_RE = re.compile(r"(?:\bhighlights?\b|하이라이트)", re.IGNORECASE)

# (regex, display label) - first match wins, so order matters.
COMPETITIONS = [
    (re.compile(r"(?:\bACL(?:E|2)?\b|AFC\s*챔피언스|Champions\s*League)", re.IGNORECASE), "ACL"),
    (re.compile(r"(?:코리아\s*컵|\bKorea\s*Cup\b|FA\s*컵)", re.IGNORECASE), "Korea Cup"),
    (re.compile(r"(?:K\s*리그\s*1|\bK\s*League\s*1\b|K\s*리그)", re.IGNORECASE), "K League 1"),
    (re.compile(r"(?:친선|쿠팡플레이\s*시리즈|\bFriendly\b)", re.IGNORECASE), "Friendly"),
]

COUPANG_OFFICIAL_PREFIX_RE = re.compile(r"^\s*\[[^\]]+\]")
COUPANG_EXCLUDE_RE = re.compile(
    r"(?:#shorts|\bshorts\b|쇼츠|숏폼|예고|프리뷰|인터뷰|직캠|다시\s*보시죠|명경기)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Classification:
    is_highlight: bool
    competition: Optional[str] = None
    score_badge: Optional[str] = None


def extract_score(title: str) -> Optional[str]:
    cleaned = SEASON_RE.sub("", title or "")
    m = SCORE_RE.search(cleaned)
    return f"{m.group(1)}-{m.group(2)}" if m else None


def extract_competition(title: str) -> Optional[str]:
    for rx, label in COMPETITIONS:
        if rx.search(title or ""):
            return label
    return None


def is_highlight(title: str, url: str = "", source: str = "kleague") -> bool:
    title = title or ""
    if EXCLUDE_URL_RE.search(url or "") or EXCLUDE_TITLE_RE.search(title):
        return False
    if not SEOUL_TEAM_RE.search(title):
        return False
    if source == "coupang":
        if COUPANG_EXCLUDE_RE.search(title) or not COUPANG_OFFICIAL_PREFIX_RE.search(title):
            return False
        return bool(KEYWORD_RE.search(title))
    return bool(VS_RE.search(title) or extract_score(title) is not None or KEYWORD_RE.search(title))


def classify(title: str, url: str = "", source: str = "kleague") -> Classification:
    if not is_highlight(title, url, source=source):
        return Classification(False)
    return Classification(True, extract_competition(title), extract_score(title))
