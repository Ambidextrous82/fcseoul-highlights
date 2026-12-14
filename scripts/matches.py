"""Official match schedule & score enrichment for FC Seoul (Phase 2 stub).

ESPN does not cover K League 1, so this module provides the clean interface
expected by ``sync.py`` until a K League / Naver Sports schedule adapter is wired up.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class MatchRecord:
    competition: str
    home_team: str
    away_team: str
    home_score: int
    away_score: int
    kickoff: datetime
    status: str = "STATUS_FINAL"


def fetch_espn_matches(*args, **kwargs) -> list[MatchRecord]:
    return []


def fetch_espn_upcoming_kickoffs(*args, **kwargs) -> list[str]:
    return []


def enrich_from_official_matches(
    highlights: list[dict],
    matches: Optional[list[MatchRecord]] = None,
) -> bool:
    return False
