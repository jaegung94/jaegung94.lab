"""Pure checks shared by the offline rehearsal and the private sandbox runner."""

import ipaddress
import json

REGION = "ap-northeast-2"
SERVICE = f"com.amazonaws.{REGION}.s3"
BASE = {"blue", "green"}
SLOTS = {"blue": ("a", 10), "green": ("c", 20), "amber": ("b", 30)}
ENDPOINT = "module.paths.aws_vpc_endpoint.artifacts"
TYPES = ("subnet", "route_table", "route_table_association")
TTL_SECONDS = 1800


class Stop(Exception):
    """Safe, fixed message for the run summary. Never include external values."""


def require(condition, reason):
    if not condition:
        raise Stop(reason)


def subnet_map(network, zones):
    require(set(zones) in (BASE, set(SLOTS)), "허용되지 않은 영역 조합")
    parent = ipaddress.IPv4Network(network["cidr"])
    require(parent.prefixlen == 16 and parent.network_address.packed[0] == 10, "VPC 대역 불일치")
    result = {}
    for key, zone in zones.items():
        az, slot = SLOTS[key]
        require((zone["az"], zone["slot"]) == (REGION + az, slot), "기존 주소 또는 영역 변경")
        counts = [zone[k] for k in ("steady_ips", "surge_ips", "reserve_ips")]
        require(all(type(n) is int and n >= 0 for n in counts) and sum(counts) <= 251,
                "서브넷 주소 예산 초과 또는 잘못된 수량")
        result[key] = str(ipaddress.IPv4Network((int(parent.network_address) + 256 * slot, 24)))
    return result


def addresses(key):
    return [f'module.paths.aws_{kind}.private["{key}"]' for kind in TYPES]


def expected_policy(network):
    return {"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow", "Principal": "*", "Action": "s3:GetObject",
        "Resource": f"arn:aws:s3:::{network['bucket']}/releases/*",
        "Condition": {"ArnEquals": {"aws:PrincipalArn": network["reader_role_arn"]}},
    }]}


def check_policy(value, network):
    require(json.loads(value) == expected_policy(network), "S3 읽기 정책 불일치")


def inspect_plan(plan, network, zones, changed):
    """Accept exactly a new pair of paths, an amber extension, or convergence."""
    require(plan["format_version"].split(".")[0] == "1" and plan["complete"] is True
            and plan["errored"] is False and plan["applyable"] is changed, "계획 상태 불일치")
    require(not any(plan.get(k) for k in ("resource_drift", "deferred_changes", "action_invocations",
                                          "deferred_action_invocations")),
            "드리프트 또는 추가 실행 발견")
    cidrs = subnet_map(network, zones)
    changes = {}
    for item in plan["resource_changes"]:
        addr = item["address"]
        change = item["change"]
        require(item["mode"] == "managed" and addr not in changes and not item.get("deposed")
                and not item.get("previous_address") and not change.get("importing"),
                "이동·가져오기 또는 예상 밖의 자원")
        changes[addr] = change

    added = set() if not changed else (BASE if set(zones) == BASE else {"amber"})
    expected = {addr: ["create" if key in added else "no-op"]
                for key in zones for addr in addresses(key)}
    expected[ENDPOINT] = ["create" if added == BASE else "update" if added else "no-op"]
    require({a: c["actions"] for a, c in changes.items()} == expected,
            "허용한 생성·유지·변경 목록과 다름")
    kept = {}
    for key, cidr in cidrs.items():
        subnet, table, link = [changes[a]["after"] for a in addresses(key)]
        require(subnet["cidr_block"] == cidr and subnet["availability_zone"] == zones[key]["az"]
                and subnet["map_public_ip_on_launch"] is False
                and subnet["vpc_id"] == table["vpc_id"] == network["id"], "서브넷 또는 테이블 대상 오류")
        if key not in added:
            require(link["subnet_id"] == subnet["id"] and link["route_table_id"] == table["id"],
                    "기존 서브넷 연결 불일치")
            kept[key] = (subnet["id"], table["id"])

    endpoint = changes[ENDPOINT]
    after = endpoint["after"]
    require((after["vpc_id"], after["service_name"], after["vpc_endpoint_type"])
            == (network["id"], SERVICE, "Gateway"), "게이트웨이 대상 오류")
    check_policy(after["policy"], network)
    if added:
        require(after.get("route_table_ids") is None
                and endpoint["after_unknown"].get("route_table_ids") is True,
                "새 테이블 ID의 계획 형식 불일치")
    if kept:
        before = endpoint["before"]
        require(set(before["route_table_ids"]) == {t for _, t in kept.values()}, "기존 테이블 집합 불일치")
        check_policy(before["policy"], network)
        for attr in set(before) | set(after):
            if attr not in ("route_table_ids", "policy"):
                require(before.get(attr) == after.get(attr), "게이트웨이의 다른 속성 변경")
        if not added:
            require(set(after["route_table_ids"]) == set(before["route_table_ids"]),
                    "변경 없는 계획의 연결 불일치")
    return kept, added


def check_approval(reviews, reviewers, actor):
    matching = [r for r in reviews if any(e["name"] == "egress-apply" for e in r["environments"])]
    require(len(matching) == 1 and matching[0]["state"] == "approved", "유효한 환경 승인 기록 없음")
    reviewer = str(matching[0]["user"]["id"])
    require(reviewer in reviewers and reviewer != actor, "승인 권한 또는 역할 분리 위반")


def check_ticket(ticket, target, digest, now):
    require(ticket["target"] == target and ticket["sha256"] == digest, "승인 대상 또는 원본 계획 변경")
    require(0 <= now - ticket["issued"] < TTL_SECONDS, "계획 만료")
