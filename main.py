
# -*- coding: utf-8 -*-
"""수면시간 기록 CSV를 읽어 분류별로 분석하는 프로그램.

실행
    python main.py
"""

import csv
import config
from datetime import datetime, timedelta

def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []

    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)

    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 0
    }

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        # 수치가 비어 있는 경우
        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        # 수치가 숫자가 아닌 경우
        try:
            if 설정["이름"] == "수면기록" and "~" in 원값:
                시작값, 종료값 = 원값.split("~")
                시작 = datetime.strptime(시작값.strip(), "%H:%M")
                종료 = datetime.strptime(종료값.strip(), "%H:%M")
                if 종료 < 시작:
                    종료 += timedelta(days=1)
                값 = (종료 - 시작).total_seconds() / 3600
            else:
                값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue
            버림["숫자가 아님"] += 1
            continue

        # 수면시간의 범위 확인
        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        # 정상적인 데이터 저장
        남김.append((
            행[설정["날짜열"]],
            분류,
            값
        ))

    return 남김, 버림


def 분석하고_출력하기(남김, 설정):
    """분류별 합계, 건수, 최댓값과 전체 평균을 출력한다."""
    단위 = 설정["단위"]

    # 1. 분류별 합계
    print()
    print("[분류별 합계]")

    합계 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 합계:
            합계[분류] = 0

        합계[분류] += 값

    for 분류 in sorted(합계, key=lambda k: -합계[k]):
        print(
            "  %-12s %10s %s"
            % (분류, format(합계[분류], ","), 단위)
        )

    # 2. 분류별 건수
    print()
    print("[분류별 건수]")

    건수 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 건수:
            건수[분류] = 0

        건수[분류] += 1

    for 분류 in sorted(건수, key=lambda k: -건수[k]):
        print(
            "  %-12s %10s 건"
            % (분류, format(건수[분류], ","))
        )

    # 3. 분류별 최댓값
    print()
    print("[분류별 최댓값]")

    최대 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 최대:
            최대[분류] = 값

        if 값 > 최대[분류]:
            최대[분류] = 값

    for 분류 in sorted(최대, key=lambda k: -최대[k]):
        print(
            "  %-12s %10s %s"
            % (분류, format(최대[분류], ","), 단위)
        )

    # 4. 전체 평균
    print()

    if len(남김) > 0:
        전체합 = 0

        for 날짜, 분류, 값 in 남김:
            전체합 += 값

        평균 = 전체합 / len(남김)

        print("전체 평균: %.1f %s" % (평균, 단위))

    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    """프로그램 실행 함수."""
    설정 = config.설정()

    print("=== %s 분석 ===" % 설정["이름"])

    # CSV 파일 읽기
    try:
        행들 = 읽기(설정["파일"])

    except FileNotFoundError:
        print("오류: CSV 파일을 찾을 수 없습니다.")
        print("파일 경로를 확인하세요:", 설정["파일"])
        return

    except UnicodeDecodeError:
        print("오류: CSV 파일의 인코딩을 확인하세요.")
        return

    except csv.Error as 오류:
        print("오류: CSV 파일을 읽는 중 문제가 발생했습니다.")
        print(오류)
        return

    print("읽은 행 수: %d" % len(행들))

    # 데이터 정제
    남김, 버림 = 정제(행들, 설정)

    print("분석할 행 수: %d" % len(남김))

    print(
        "버린 행 수: %d  (%s)"
        % (
            sum(버림.values()),
            " · ".join(
                "%s %d" % (k, v)
                for k, v in 버림.items()
            )
        )
    )

    # 데이터 분석 및 출력
    분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()

