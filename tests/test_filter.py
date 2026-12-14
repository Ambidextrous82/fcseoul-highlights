"""Unit tests for FC Seoul highlight classification."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from filter import classify, extract_competition, extract_score, is_highlight


def test_accepts_fc_seoul_kleague_highlights():
    title = "[30분 하이라이트] 하나은행 K리그1 2026 38R 강원 vs 서울 | Gangwon vs Seoul (26.12.06)"
    c = classify(title, source="kleague")
    assert c.is_highlight is True
    assert c.competition == "K League 1"


def test_accepts_acl_seoul_highlights():
    title = "[AFC Champions League] Kobe vs. Seoul 2-Minute Highlights"
    c = classify(title, source="kleague")
    assert c.is_highlight is True
    assert c.competition == "ACL"


def test_accepts_korea_cup_and_score():
    title = "[코리아컵] FC서울 2-1 전북 현대 하이라이트"
    c = classify(title, source="kleague")
    assert c.is_highlight is True
    assert c.competition == "Korea Cup"
    assert c.score_badge == "2-1"


def test_excludes_seoul_eland_and_kleague2():
    titles = [
        "[30분 하이라이트] 하나은행 K리그2 2026 플레이오프 서울E vs 대구 | SeoulE vs Daegu (26.12.05)",
        "[하이라이트/KBS] 하나은행 K리그 2026 승강 PO 2차전 광주 vs 서울E | Gwangju vs SeoulE (26.12.12)",
        "[K League 2] Seoul E-Land vs Busan Highlights",
        "서울 이랜드 FC vs 성남 하이라이트",
    ]
    for title in titles:
        assert is_highlight(title, source="kleague") is False, f"Should exclude: {title}"


def test_excludes_other_teams_on_kleague_channel():
    titles = [
        "[30분 하이라이트] 하나은행 K리그1 2026 38R 대전 vs 울산 | Daejeon vs Ulsan (26.12.06)",
        "[30분 하이라이트] 하나은행 K리그1 2026 38R 전북 vs 인천 | Jeonbuk vs Incheon (26.12.06)",
    ]
    for title in titles:
        assert is_highlight(title, source="kleague") is False, f"Should exclude: {title}"


def test_excludes_shorts_training_and_youth():
    assert is_highlight("[FC서울] 훈련 하이라이트", source="kleague") is False
    assert is_highlight("[FC서울U12] NO.9 최강 하이라이트", source="kleague") is False
    assert is_highlight("FC서울 vs 수원 하이라이트 #shorts", source="kleague") is False
    assert is_highlight("FC서울 vs 수원", url="https://www.youtube.com/shorts/abc", source="kleague") is False


def test_coupang_requires_official_prefix_and_highlight_keyword():
    assert is_highlight("[2026 K리그1] 1R 제주 vs 서울 2분 하이라이트", source="coupang") is True
    assert is_highlight("제주 vs 서울 2분 하이라이트", source="coupang") is False
    assert is_highlight("[K리그1] 서울 직캠 모음", source="coupang") is False


def test_extract_score_ignores_seasons():
    assert extract_score("2025-26 K리그1 서울 3-1 대전") == "3-1"
    assert extract_score("2026-27 시즌 프리뷰") is None
    assert extract_competition("[코리아컵] 서울 vs 울산") == "Korea Cup"
