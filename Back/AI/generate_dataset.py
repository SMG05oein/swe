#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
천안시 교통약자 안전 인텔리전스 - 파인튜닝 학습 데이터셋 자동 생성기
실측 사고 원표(data_raw/사고분석-지역별.xlsx)와 시설 조합 시나리오로
서비스(Back/run.py)가 실제로 보내는 프롬프트 형식의 JSONL 학습 데이터셋을 만듭니다.
"""

import json
import os
import random
import sys
import openpyxl

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from run import FINE_TUNE_SYSTEM, TipsRequest, build_tips_prompt, is_rule_consistent, rate_risk  # noqa: E402

# 재현 가능한 데이터셋 생성을 위한 난수 시드 고정
random.seed(42)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_XLSX_PATH = os.path.join(BASE_DIR, "data_raw", "사고분석-지역별.xlsx")
OUTPUT_DIR = os.path.join(BASE_DIR, "Back", "AI")
DATASET_PATH = os.path.join(OUTPUT_DIR, "dataset.jsonl")
TRAIN_PATH = os.path.join(OUTPUT_DIR, "train.jsonl")
VALID_PATH = os.path.join(OUTPUT_DIR, "valid.jsonl")

# 천안시 신부동 및 두정동 주요 교통사고 다발 거점 메타데이터
CHEONAN_SPOTS = [
    {
        "spot_id": "cheonan_sb_01",
        "district": "천안시 동남구 신부동",
        "spot_nm": "천안시 동남구 신부동(천안종합터미널 앞 교차로 만남로)",
        "road_type": "4지 교차로 (대로 합류 및 다방향 버스·택시 집중)",
        "zone_type": "일반 상업도로 (보호구역 미지정)",
        "lat": 36.8198,
        "lng": 127.1565,
        "primary_target": "elder",
        "base_risk": "critical",
    },
    {
        "spot_id": "cheonan_sb_02",
        "district": "천안시 동남구 신부동",
        "spot_nm": "천안시 동남구 신부동(천안희망초등학교 정문 및 통학로)",
        "road_type": "단일로 통학로 (스쿨존 내 이면도로 횡단보도)",
        "zone_type": "어린이보호구역 (시속 30km 제한구역)",
        "lat": 36.8256,
        "lng": 127.1542,
        "primary_target": "child",
        "base_risk": "warning",
    },
    {
        "spot_id": "cheonan_sb_03",
        "district": "천안시 동남구 신부동",
        "spot_nm": "천안시 동남구 신부동(신부문화거리 먹자골목 이면도로)",
        "road_type": "보차혼용 이면도로 (보도 단절 및 불법주정차 밀집)",
        "zone_type": "보행자 우선도로 미지정 상업구역",
        "lat": 36.8215,
        "lng": 127.1578,
        "primary_target": "pedestrian",
        "base_risk": "warning",
    },
    {
        "spot_id": "cheonan_sb_04",
        "district": "천안시 동남구 신부동",
        "spot_nm": "천안시 동남구 신부동(천안신부초등학교 서측 교차로)",
        "road_type": "3지 교차로 (어린이 통학로와 주택가 분기지점)",
        "zone_type": "어린이보호구역 인접구역",
        "lat": 36.8203,
        "lng": 127.1583,
        "primary_target": "child",
        "base_risk": "caution",
    },
    {
        "spot_id": "cheonan_sb_05",
        "district": "천안시 동남구 신부동",
        "spot_nm": "천안시 동남구 신부동(천안천변 산책로 연결 교량 인근)",
        "road_type": "단일로 및 교량 접속부 (야간 조명 취약 구간)",
        "zone_type": "고령 보행자 다수 통행로 (실버존 미지정)",
        "lat": 36.8235,
        "lng": 127.1512,
        "primary_target": "elder",
        "base_risk": "warning",
    },
    {
        "spot_id": "cheonan_dj_01",
        "district": "천안시 서북구 두정동",
        "spot_nm": "천안시 서북구 두정동(두정역 1번 출구 앞 광장 교차로)",
        "road_type": "4지 대형 교차로 (지하철 승하차 보행자 급증 및 환승 통행)",
        "zone_type": "일반 교통혼잡구역 (보호구역 미지정)",
        "lat": 36.8335,
        "lng": 127.1485,
        "primary_target": "pedestrian",
        "base_risk": "critical",
    },
    {
        "spot_id": "cheonan_dj_02",
        "district": "천안시 서북구 두정동",
        "spot_nm": "천안시 서북구 두정동(두정동 먹자골목 원두정 먹거리사거리)",
        "road_type": "4지 이면교차로 (야간 주취 보행 및 배달이륜차 혼재)",
        "zone_type": "상업 밀집지 이면도로 (신호등 미구비 교차로)",
        "lat": 36.8312,
        "lng": 127.1395,
        "primary_target": "violation",
        "base_risk": "critical",
    },
    {
        "spot_id": "cheonan_dj_03",
        "district": "천안시 서북구 두정동",
        "spot_nm": "천안시 서북구 두정동(천안두정초등학교 정문 및 어린이보호구역)",
        "road_type": "단일로 통학로 (횡단보도 앞 과속 위험 구간)",
        "zone_type": "어린이보호구역 (시속 30km 단속구역)",
        "lat": 36.8358,
        "lng": 127.1421,
        "primary_target": "child",
        "base_risk": "warning",
    },
    {
        "spot_id": "cheonan_dj_04",
        "district": "천안시 서북구 두정동",
        "spot_nm": "천안시 서북구 두정동(두정중학교 북측 주택단지 교차로)",
        "road_type": "3지 교차로 (시야 사각지대 및 코너 주정차 심각)",
        "zone_type": "스쿨존 연계 통학로",
        "lat": 36.8385,
        "lng": 127.1372,
        "primary_target": "child",
        "base_risk": "caution",
    },
    {
        "spot_id": "cheonan_dj_05",
        "district": "천안시 서북구 두정동",
        "spot_nm": "천안시 서북구 두정동(두정대우1차아파트 앞 대형 교차로)",
        "road_type": "4지 광폭 교차로 (횡단보도 보행거리 30m 이상 광폭도로)",
        "zone_type": "노인 및 어린이 복합 통행구역",
        "lat": 36.8362,
        "lng": 127.1465,
        "primary_target": "elder",
        "base_risk": "critical",
    },
]

def load_raw_accident_records():
    """천안시 원본 사고 분석 엑셀 파일 로드"""
    if not os.path.exists(RAW_XLSX_PATH):
        print(f"알림: {RAW_XLSX_PATH} 파일이 없습니다. 기본 시드 데이터를 사용합니다.")
        return []

    wb = openpyxl.load_workbook(RAW_XLSX_PATH, read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows or len(rows) < 2:
        return []

    records = []
    for r in rows[1:]:
        if len(r) >= 15:
            records.append({
                "id": str(r[0] or ""),
                "date": str(r[1] or ""),
                "day_night": str(r[2] or "주간"),
                "sgg": str(r[3] or ""),
                "severity": str(r[4] or ""),
                "deaths": int(r[5] or 0),
                "serious": int(r[6] or 0),
                "minor": int(r[7] or 0),
                "injured": int(r[8] or 0),
                "acc_type": str(r[9] or "차대사람 - 횡단중"),
                "violation": str(r[10] or "안전운전불이행"),
                "surface": str(r[11] or "건조"),
                "weather": str(r[12] or "맑음"),
                "road_shape": str(r[13] or "교차로 - 교차로부근"),
                "vehicle": str(r[14] or "승용"),
                "victim_type": str(r[18] or "보행자"),
                "victim_age": str(r[20] or "65세 이상"),
            })
    return records


# 서비스 점검표(src/domain/checklist.js)에 나오는 시설 이름
EXTRA_LABELS = ["보차분리 방호울타리", "옐로카펫·노란횡단보도", "바닥형 보행신호등", "무장애 보도 턱낮춤·단차제거"]


def pick(*options):
    return random.choice(options)


def build_request(spot, records, idx):
    """한 지점의 입력 1건. 시설·사고 값이 고르게 섞이도록 idx로 조합을 돌린다."""
    category = "elder" if idx % 2 else "child"
    has_ped = idx % 3 != 0
    has_countdown = has_ped and idx % 5 > 1
    cctv = pick(0, 0, 1, 2, 3)
    bump = pick(0, 0, 1, 2, 4)
    ped = random.randint(1, 4) if has_ped else 0
    countdown = random.randint(1, 2) if has_countdown else 0

    deaths = serious = minor = occ = 0
    if idx % 7 != 0:  # 7건 중 1건은 사고 통계가 없는 지점
        occ = random.randint(1, 6)
        sample = [random.choice(records) for _ in range(occ)] if records else []
        serious = sum(r["serious"] for r in sample) if sample else random.randint(0, 4)
        minor = sum(r["minor"] + r["injured"] for r in sample) if sample else random.randint(1, 5)
        deaths = 1 if idx % 11 == 1 else 0
        if deaths + serious + minor == 0:
            minor = occ

    missing = [name for name, count in (
        ("CCTV", cctv), ("과속방지턱", bump), ("보행신호등", ped), ("잔여시간표시기", countdown)
    ) if count == 0]
    if idx % 4 == 0:
        missing.append(pick(*EXTRA_LABELS))
    score = max(0, 100 - 20 * len(missing))

    return TipsRequest(
        spot_nm=spot["spot_nm"],
        category=category,
        district=spot["district"],
        checklist_score=score,
        missing_labels=missing,
        accident=occ > 0,
        deaths=deaths,
        serious=serious,
        minor=minor,
        casualties=deaths + serious + minor,
        occrrnc_cnt=occ,
        road_shape=spot["road_type"],
        has_zone="어린이보호구역" in spot["zone_type"] and category == "child",
        cctv_count=cctv,
        bump_count=bump,
        ped_light_count=ped,
        countdown_count=countdown,
    )


def build_diagnosis(req):
    """입력에 있는 사실만 쓰는 진단 문장."""
    parts = []
    if req.deaths:
        parts.append(pick(
            f"이 지점은 사망 {req.deaths}명이 포함된 사상자 {req.casualties}명이 확인된 곳입니다.",
            f"사망 사고가 기록된 지점으로, 전체 사상자는 {req.casualties}명입니다.",
        ))
    elif req.serious:
        parts.append(pick(
            f"중상 {req.serious}명을 포함해 사상자 {req.casualties}명이 확인된 지점입니다.",
            f"사상자 {req.casualties}명 가운데 {req.serious}명이 중상이어서 충돌 피해가 컸던 곳입니다.",
        ))
    elif req.casualties:
        parts.append(pick(
            f"경상 위주의 사고가 {req.occrrnc_cnt}건 확인된 지점입니다.",
            f"사고 {req.occrrnc_cnt}건, 경상 {req.minor}명이 기록된 곳입니다.",
        ))
    else:
        parts.append(pick(
            "등록된 사고 통계는 없으며 시설 점검 결과를 기준으로 살핀 지점입니다.",
            "사고 기록은 확인되지 않아 주변 시설 상태를 중심으로 진단합니다.",
        ))

    if not req.ped_light_count:
        parts.append(pick(
            "보행신호등이 확인되지 않아 보행자가 차의 접근을 직접 판단해야 합니다.",
            "반경 안에서 보행신호등을 찾지 못해 횡단 시점을 스스로 정해야 하는 구조입니다.",
        ))
    elif not req.countdown_count:
        parts.append(pick(
            "보행신호등은 있으나 잔여시간표시기가 확인되지 않아 남은 시간을 가늠하기 어렵습니다.",
            "잔여시간표시기가 확인되지 않아 신호가 바뀌는 순간에 주의가 필요합니다.",
        ))
    if not req.bump_count:
        parts.append(pick(
            "과속방지턱이 확인되지 않아 접근 차량의 감속을 기대하기 어렵습니다.",
            "감속 시설이 확인되지 않아 차량 속도에 대비해야 합니다.",
        ))
    elif not req.cctv_count:
        parts.append(pick(
            "CCTV가 확인되지 않아 불법 주정차와 과속을 억제하기 어렵습니다.",
            "주변에서 CCTV를 찾지 못해 주정차 차량에 시야가 가릴 수 있습니다.",
        ))
    return " ".join(parts)


def place_of(req):
    shape = req.road_shape or ""
    if "교차로" in shape:
        return pick("교차로에서는", "모퉁이를 건널 때는", "갈림길 횡단보도에서는")
    if "이면도로" in shape:
        return pick("좁은 골목길에서는", "이면도로에서는", "보도가 끊긴 길에서는")
    return pick("곧게 뻗은 길에서는", "길가에서 건널 때는", "횡단 지점에서는")


def build_ped_rules(req):
    who_end = pick("살펴 주세요.", "확인하세요.", "살핀 뒤 건너세요.")
    if not req.ped_light_count:
        first = pick(
            f"{place_of(req)} 건너기 전에 멈춰 서서 양쪽에서 오는 차를 {who_end}",
            f"{place_of(req)} 차가 완전히 멈춘 것을 본 뒤에 건너세요.",
            f"{place_of(req)} 멀리서 오는 차라도 지나간 다음에 건너세요.",
        )
    elif req.countdown_count:
        first = pick(
            f"{place_of(req)} 잔여 시간이 짧게 남았다면 다음 녹색 신호를 기다리세요.",
            f"{place_of(req)} 녹색 신호라도 잔여 시간을 먼저 보고 출발하세요.",
            f"{place_of(req)} 신호가 바뀐 직후에는 차가 멈췄는지 {who_end}",
        )
    else:
        first = pick(
            f"{place_of(req)} 녹색 신호가 깜빡이면 새로 건너기 시작하지 마세요.",
            f"{place_of(req)} 신호가 바뀌는 처음부터 건너기 시작하세요.",
            f"{place_of(req)} 녹색 신호에도 다가오는 차를 {who_end}",
        )

    if req.category == "elder":
        second = pick(
            "급하게 걷지 말고 발밑의 턱과 경사를 살피며 이동하세요.",
            "해가 진 뒤에는 밝은 색 옷을 입어 운전자가 알아보기 쉽게 하세요.",
            "지팡이나 손수레가 있다면 차도에 내려서기 전에 한 번 더 멈추세요.",
            "몸을 돌려 뒤에서 도는 차량까지 확인한 뒤 걸음을 옮기세요.",
            "건너는 도중에는 뒤돌아 가지 말고 주변 차량과 눈을 맞추세요.",
        )
    else:
        second = pick(
            "주차된 차 사이에서 갑자기 차도로 나가지 마세요.",
            "건너는 동안 휴대전화는 주머니에 넣고 좌우를 보세요.",
            "손을 들어 운전자에게 알리고 눈이 마주친 뒤 건너세요.",
            "친구와 장난치거나 뛰지 말고 한 줄로 걸으세요.",
            "우산이나 모자가 눈을 가리지 않게 하고 차를 살피세요.",
        )
    return [first, second]


def build_driver_rules(req):
    who = "어르신" if req.category == "elder" else "어린이"
    first = pick(
        f"{who}이 보이면 횡단보도 앞에서 일단 멈추고 기다리십시오.",
        f"{who} 보행이 많은 구간이니 진입 전에 속도를 줄이십시오.",
        f"주정차 차량 뒤에서 {who}이 나올 수 있으니 서행하십시오.",
    )
    second = pick(
        "우회전할 때는 사각지대를 눈으로 한 번 더 확인하십시오.",
        "야간에는 전방 주시를 유지하고 천천히 지나가십시오.",
        "횡단보도 주변에서는 앞지르기와 주정차를 하지 마십시오.",
    )
    return [first.replace("어린이이", "어린이가").replace("어르신이", "어르신이"), second]


def build_infra(req):
    recs = []
    if not req.ped_light_count:
        recs.append("보행신호등 설치 필요성 현장 조사")
    elif not req.countdown_count:
        recs.append("보행신호 잔여시간표시기 설치 검토")
    if not req.bump_count:
        recs.append("횡단 지점 앞 과속방지턱 또는 고원식 횡단보도 설치 검토")
    if not req.cctv_count:
        recs.append("불법 주정차 단속 CCTV 설치 검토")
    recs.extend(["야간 조명과 노면 표시 보강", "보도와 차도를 나누는 안전펜스 검토"])
    return recs[:3]


def generate_single_example(spot, records, idx):
    """입력과 정답이 어긋나지 않는 훈련 데이터 1건 생성."""
    while True:
        req = build_request(spot, records, idx)
        ped_rules = build_ped_rules(req)
        driver_rules = build_driver_rules(req)
        if all(is_rule_consistent(r, req) for r in ped_rules):
            break
    completion = {
        "risk_level": rate_risk(req),
        "comprehensive_diagnosis": build_diagnosis(req),
        "driver_rules": driver_rules,
        "pedestrian_rules": ped_rules,
        "infrastructure_recommendations": build_infra(req),
    }
    return {
        "messages": [
            {"role": "system", "content": FINE_TUNE_SYSTEM},
            {"role": "user", "content": build_tips_prompt(req)},
            {"role": "assistant", "content": json.dumps(completion, ensure_ascii=False)},
        ]
    }


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    raw_records = load_raw_accident_records()
    print(f"천안시 실측 사고 원표 엑셀 레코드 {len(raw_records)}건 로드 완료")

    # 10개 거점 x 35개 환경 변형 = 350건
    dataset = []
    for spot in CHEONAN_SPOTS:
        records = [r for r in raw_records if r["sgg"] and r["sgg"] in spot["district"]] or raw_records
        for i in range(35):
            dataset.append(generate_single_example(spot, records, len(dataset)))

    random.shuffle(dataset)
    split_idx = int(len(dataset) * 0.85)
    for path, rows in (
        (DATASET_PATH, dataset),
        (TRAIN_PATH, dataset[:split_idx]),
        (VALID_PATH, dataset[split_idx:]),
    ):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            for entry in rows:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print(f" - {path} ({len(rows)}건)")


if __name__ == "__main__":
    main()
