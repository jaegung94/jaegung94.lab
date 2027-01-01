"""Estimate steady-state ingestion from the assumptions in capacity.md."""

import argparse
import math


def estimate(hosts=2000, series=1000, interval=15, replicas=2, log_kib=4,
             days=30, compression=4, rps=2000, sampling=0.02,
             spans=8, span_bytes=500):
    for value in (hosts, series, interval, replicas, days, compression, spans, span_bytes):
        if not math.isfinite(value) or value <= 0:
            raise ValueError("대수, 수집 주기, 저장 기간과 크기는 양수여야 합니다.")
    if not 0 <= sampling <= 1:
        raise ValueError("트레이스 보존 비율은 0~1 사이로 입력하세요.")
    if any(not math.isfinite(x) or x < 0 for x in (log_kib, rps)):
        raise ValueError("로그와 요청 유입량은 0 이상이어야 합니다.")
    samples = hosts * series / interval
    logs = hosts * log_kib * 86400 / 1024**2
    traces = rps * sampling * spans * span_bytes * 86400 / 1024**3
    return {
        "초당 고유 샘플": samples,
        "중복 제거 전 초당 샘플": samples * replicas,
        "하루 원본 로그 (GiB)": logs,
        "보관 기간의 압축 로그 (TiB)": logs * days / compression / 1024,
        "하루 트레이스 입력 (GiB)": traces,
    }


def main():
    parser = argparse.ArgumentParser(description="호스트 메트릭, 로그와 서비스 트레이스의 용량 추정",
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    for name, kind, default, help_text in [
        ("hosts", int, 2000, "호스트 수"), ("series", int, 1000, "호스트당 시계열"),
        ("interval", float, 15, "수집 간격(초)"), ("replicas", int, 2, "수집 복제본 수"),
        ("log-kib", float, 4, "호스트당 로그 KiB/s"), ("days", int, 30, "로그 보관 일수"),
        ("compression", float, 4, "원본 크기 / 압축 크기"), ("rps", float, 2000, "서비스 전체 요청/초"),
        ("sampling", float, 0.02, "트레이스 보존 비율"), ("spans", int, 8, "요청당 스팬"),
        ("span-bytes", int, 500, "스팬당 바이트"),
    ]:
        parser.add_argument("--" + name, type=kind, default=default, help=help_text)
    try:
        result = estimate(**vars(parser.parse_args()))
    except ValueError as exc:
        parser.error(str(exc))
    for name, value in result.items():
        print(f"{name}  {value:,.2f}")


if __name__ == "__main__":
    main()
