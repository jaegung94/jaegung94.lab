"""Check the exact scope of a saved one-server maintenance plan on stdin."""

import json
import sys


def verify(plan, operation, server):
    if plan.get("errored") or not plan.get("complete") or not plan.get("applyable"):
        raise ValueError("적용 가능한 전체 계획을 입력하세요.")

    changes = [item for item in plan.get("resource_changes", [])
               if item["mode"] == "managed" and item["change"]["actions"] != ["no-op"]]
    if len(changes) != 1 or changes[0]["type"] != "aws_lb_target_group_attachment":
        raise ValueError("타깃 등록 한 건 외의 변경이 포함되어 있습니다.")
    item = changes[0]
    change = item["change"]
    action = "delete" if operation == "drain" else "create"
    if item.get("index") != server or change["actions"] != [action]:
        raise ValueError("점검 대상 또는 작업 방향이 일치하지 않습니다.")

    target = change["before" if action == "delete" else "after"]
    outputs = plan["output_changes"]
    group = outputs["target_group_arn"]
    if (not group.get("before") or group.get("after") != group["before"]
            or target.get("target_group_arn") != group["before"] or target.get("port") != 8080):
        raise ValueError("기존 타깃 그룹과 포트를 확인하세요.")
    before = outputs["members"]["before"]
    after = outputs["members"]["after"]
    full, reduced = (before, after) if action == "delete" else (after, before)
    if (not target.get("target_id") or full.get(server) != target["target_id"]
            or reduced != {key: value for key, value in full.items() if key != server}):
        raise ValueError("다른 서버의 등록 변경 또는 대상 ID 불일치가 있습니다.")
    return target["target_id"]


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("drain", "restore"):
        sys.exit("python3 review.py drain|restore SERVER")
    try:
        instance = verify(json.load(sys.stdin), sys.argv[1], sys.argv[2])
    except (TypeError, ValueError, KeyError, AttributeError) as error:
        sys.exit(f"검토 중단 · {error}")
    print(f"{sys.argv[1]} · {sys.argv[2]} · {instance} · TCP 8080 · 등록 변경 1건")
