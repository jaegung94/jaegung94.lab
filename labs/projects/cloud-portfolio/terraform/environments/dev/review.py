"""Check a saved plan from stdin before advancing the network lab by one step."""

import json
import sys


def review(plan):
    if plan.get("errored") or not plan.get("complete") or not plan.get("applyable"):
        raise ValueError("오류가 없고 적용 가능한 전체 계획이 필요합니다.")

    progress = plan["output_changes"]["step"]
    before = progress.get("before") or 0
    after = progress["after"]
    if after != before + 1 or not 1 <= after <= 10:
        raise ValueError(f"현재 {before}단계입니다. 바로 다음 단계만 진행하세요.")

    additions = 0
    for resource in plan.get("resource_changes", []):
        if resource["mode"] != "managed":
            continue
        actions = resource["change"]["actions"]
        if actions == ["create"]:
            additions += 1
        elif actions != ["no-op"]:
            raise ValueError(f'{resource["address"]} 변경, 교체 또는 삭제가 포함되어 있습니다.')

    expected = (3, 0, 5, 5, 5, 2, 2, 3, 3, 1)[after - 1]
    if additions != expected:
        raise ValueError(f"예상한 추가 수는 {expected}개입니다. 계획에는 {additions}개가 있습니다.")
    print(f"{after}단계 · 추가 {additions}개 · 변경 및 삭제 없음. 적용 전에 설계표와 대조하세요.")


if __name__ == "__main__":
    try:
        review(json.load(sys.stdin))
    except (ValueError, KeyError, TypeError) as error:
        sys.exit(f"검토 중단 · {error}")
