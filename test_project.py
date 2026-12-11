
import pytest
import config
from main import 정제


설정 = config.설정()


def 테스트행(시간):
    return {
        "날짜": "2026-12-01",
        "구분": "밤잠",
        "시간": 시간
    }


def test_정상적인_수면시간은_남는다():
    남김, 버림 = 정제([테스트행("8")], 설정)
    assert 남김 == [("2026-12-01", "밤잠", 8)]


def test_빈_수면시간은_버린다():
    남김, 버림 = 정제([테스트행("")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


def test_숫자가_아닌_수면시간은_버린다():
    남김, 버림 = 정제([테스트행("여덟")], 설정)
    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


def test_최댓값_24시간은_유효하다():
    남김, 버림 = 정제([테스트행("24")], 설정)
    assert len(남김) == 1
    assert 남김[0][2] == 24


@pytest.mark.parametrize("시간, 정상", [
    ("0", True),
    ("1", True),
    ("23", True),
    ("24", True),
    ("25", False),
    ("-1", False),
])
def test_수면시간_경계값을_확인한다(시간, 정상):
    남김, 버림 = 정제([테스트행(시간)], 설정)
    assert (len(남김) == 1) == 정상
