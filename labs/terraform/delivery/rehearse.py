"""Offline exercise. Uses only local JSON, not the deployment runner or an AWS SDK."""

import json
from copy import deepcopy
from pathlib import Path

from policy import (BASE, ENDPOINT, SERVICE, Stop, addresses, check_approval,
                    check_ticket, expected_policy, inspect_plan, require, subnet_map)

HERE = Path(__file__).resolve().parent
INPUTS = HERE.parent / "change-management/inputs"


def read_input(name):
    return json.loads((INPUTS / f"{name}.tfvars.json.example").read_text())


def fixture(stage="expand"):
    """Minimal simulated show -json fields. Never pass this to Terraform."""
    current, proposal = read_input("current"), read_input("proposal")
    network, zones = current["network"], current["zones"]
    if stage != "create":
        zones["amber"] = proposal["zones"]["amber"]
    kept = {"create": set(), "expand": BASE, "steady": set(zones)}[stage]
    changes = []

    def add(addr, after, action="no-op", before=None):
        change = {"actions": [action], "before": deepcopy(after) if action == "no-op" else before,
                  "after": after, "after_unknown": {}}
        changes.append({"address": addr, "mode": "managed", "change": change})
        return change

    for key, cidr in subnet_map(network, zones).items():
        action = "no-op" if key in kept else "create"
        sub, table, link = addresses(key)
        add(sub, dict(vpc_id=network["id"], cidr_block=cidr, availability_zone=zones[key]["az"],
                      map_public_ip_on_launch=False, id=f"subnet-{key}"), action)
        add(table, dict(vpc_id=network["id"], id=f"rtb-{key}"), action)
        add(link, dict(subnet_id=f"subnet-{key}", route_table_id=f"rtb-{key}"), action)
    before = dict(id="vpce-test", vpc_id=network["id"], service_name=SERVICE,
                  vpc_endpoint_type="Gateway", policy=json.dumps(expected_policy(network)),
                  route_table_ids=sorted(f"rtb-{k}" for k in kept))
    after = deepcopy(before)
    if stage != "steady":
        after["route_table_ids"] = None
        change = add(ENDPOINT, after, "update" if kept else "create", before if kept else None)
        change["after_unknown"]["route_table_ids"] = True
    else:
        add(ENDPOINT, after)
    return dict(format_version="1.2", complete=True, applyable=stage != "steady", errored=False,
                resource_changes=changes, variables={}, output_changes={}), network, zones


def reviews(uid=20):
    return [{"state": "approved", "environments": [{"name": "egress-apply"}], "user": {"id": uid}}]


def blocked(label, fn):
    try:
        fn()
    except Stop as reason:
        print(f"| {label} | 차단 | {reason} |")
        return
    raise RuntimeError(f"중단해야 할 시나리오가 통과함 · {label}")


def rehearse():
    print("## AWS 네트워크 배포 리허설\n")
    print("모의 입력만 사용 · AWS 호출과 자원 변경 없음\n")
    print("| 상황 | 자동 판정 | 근거 |\n| --- | --- | --- |")
    proposal = read_input("proposal")
    blocked("첫 제안", lambda: subnet_map(proposal["network"], proposal["zones"]))
    plan, network, zones = fixture()
    kept, added = inspect_plan(plan, network, zones, True)
    require(set(kept) == BASE and added == {"amber"}, "수정안 검증 실패")
    print("| 수정안 | 승인 대기 | blue·green 유지, amber 3건 생성, 게이트웨이 1건 수정 |")
    blocked("시작자가 직접 승인", lambda: check_approval(reviews(10), ["10", "20"], "10"))
    check_approval(reviews(), ["20"], "10")
    ticket = {"issued": 0, "target": "sandbox", "sha256": "example"}
    check_ticket(ticket, "sandbox", "example", 90)
    print("| 당직자 승인 | 적용 가능 | 대상과 승인 원본 일치, 유효 시간 이내 |")
    blocked("계획 교체", lambda: check_ticket(ticket, "sandbox", "other", 90))
    blocked("30분 경과", lambda: check_ticket(ticket, "sandbox", "example", 1800))
    drift = dict(plan, resource_drift=[{"address": ENDPOINT}])
    blocked("승인 뒤 수동 수정", lambda: inspect_plan(drift, network, zones, True))
    partial, _, _ = fixture("steady")
    partial["applyable"] = True
    partial["resource_changes"][-1] = plan["resource_changes"][-1]
    blocked("엔드포인트만 남은 부분 실패", lambda: inspect_plan(partial, network, zones, True))
    inspect_plan(*fixture("steady"), False)
    print("| 정상 적용을 가정한 재계획 | 잔여 변경 0건 | 서비스 읽기와 트래픽 전환은 별도 확인 |")
    print("\n**리허설 통과** · 차단도 예상한 결과입니다. 실제 AWS 검증 기록으로 사용하지 마세요.")


if __name__ == "__main__":
    rehearse()
