"""Private GitHub Actions only. No local apply mode. See RUNBOOK.md."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from policy import (ENDPOINT, REGION, SERVICE, TTL_SECONDS, Stop, check_approval, check_policy,
                    check_ticket, inspect_plan, require, subnet_map)

HERE = Path(__file__).resolve().parent
STATE = "lab/private-egress/terraform.tfstate"
CLI = "1.15.3"
ENV = os.environ


def digest(data):
    return hashlib.sha256(data).hexdigest()


def summary(line):
    print(line, flush=True)
    if ENV.get("GITHUB_STEP_SUMMARY"):
        with open(ENV["GITHUB_STEP_SUMMARY"], "a") as output:
            print(line + "\n", file=output)


def command(*args, cwd=None, allowed=(0,)):
    # Never echo plan contents, credentials, backend config or raw diagnostics.
    env = {k: v for k, v in ENV.items() if not k.startswith(("TF_", "LAB_", "GH_"))}
    if args[0] == "gh":
        env["GH_TOKEN"] = ENV["GH_TOKEN"]
    env.update(TF_IN_AUTOMATION="1", TF_INPUT="0", TF_WORKSPACE="default",
               AWS_PAGER="", AWS_EC2_METADATA_DISABLED="true")
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, check=False)
    if result.returncode not in allowed:
        op = args[:3] if args[0] == "aws" else args[:2]
        raise Stop(f"{' '.join(op)} 실패 (종료 코드 {result.returncode})")
    return result


def api(path):
    return json.loads(command("gh", "api", f"repos/{ENV['GITHUB_REPOSITORY']}/{path}").stdout)


def check_source():
    require(ENV.get("GITHUB_ACTIONS") == "true" and ENV.get("GITHUB_RUN_ATTEMPT") == "1"
            and ENV["GITHUB_EVENT_NAME"] in ("push", "workflow_dispatch")
            and ENV["GITHUB_REF"] == "refs/heads/main"
            and ENV["LAB_REPOSITORY"] == ENV["GITHUB_REPOSITORY"]
            and ENV["LAB_REPOSITORY"] != "jaegung94/jaegung94.lab", "허용되지 않은 실행 환경")
    event = json.loads(Path(ENV["GITHUB_EVENT_PATH"]).read_text())
    require(event["repository"]["private"] is True and event["repository"]["fork"] is False,
            "비공개 독립 저장소에서만 실행 가능")
    require(command("git", "rev-parse", "HEAD").stdout.decode().strip()
            == ENV["GITHUB_SHA"] == api("git/ref/heads/main")["object"]["sha"], "main 변경 감지")
    require(re.fullmatch(r"[1-9][0-9]*(,[1-9][0-9]*)*", ENV["LAB_REVIEWER_IDS"]),
            "승인자 ID 목록 오류")


def approval():
    reviews = api(f"actions/runs/{ENV['GITHUB_RUN_ID']}/approvals")
    check_approval(reviews, ENV["LAB_REVIEWER_IDS"].split(","), ENV["GITHUB_ACTOR_ID"])


def aws(*args):
    return json.loads(command("aws", *args, "--region", REGION, "--output", "json").stdout)


def check_target(phase, network, state, plans, account):
    require(re.fullmatch(r"[0-9]{12}", account) and account != "000000000000", "대상 계정 오류")
    identity = aws("sts", "get-caller-identity")
    session = f"assumed-role/lab-egress-{phase}/egress-{ENV['GITHUB_RUN_ID']}"
    require(identity["Account"] == account and identity["Arn"] == f"arn:aws:sts::{account}:{session}",
            "계정 또는 실행 역할 불일치")
    require(network["reader_role_arn"].startswith(f"arn:aws:iam::{account}:role/"), "읽기 역할 계정 오류")
    require(len({state, plans, network["bucket"]}) == 3, "버킷 용도 중복")
    for bucket in (state, plans, network["bucket"]):
        args = ("--bucket", bucket, "--expected-bucket-owner", account)
        require(aws("s3api", "get-bucket-location", *args)["LocationConstraint"] == REGION,
                "버킷 리전 불일치")
        if bucket != network["bucket"]:
            require(aws("s3api", "get-bucket-versioning", *args).get("Status") == "Enabled",
                    "상태 또는 계획 버킷 버전 관리 누락")
    vpc, = aws("ec2", "describe-vpcs", "--vpc-ids", network["id"])["Vpcs"]
    require(vpc["OwnerId"] == account and vpc["CidrBlock"] == network["cidr"]
            and vpc["State"] == "available" and not vpc["IsDefault"]
            and len(vpc["CidrBlockAssociationSet"]) == 1
            and not vpc.get("Ipv6CidrBlockAssociationSet"), "전용 VPC 조건 불일치")


def check_live(plan, network, zones, kept):
    """Check the exact existing topology, also after a zero-diff confirmation plan."""
    filters = ("--filters", "Name=vpc-id,Values=" + network["id"])
    subnets = aws("ec2", "describe-subnets", *filters)["Subnets"]
    cidrs = subnet_map(network, zones)
    actual = {s["SubnetId"]: (s["CidrBlock"], s["AvailabilityZone"], s["MapPublicIpOnLaunch"],
                              s["State"]) for s in subnets}
    expected = {sid: (cidrs[k], zones[k]["az"], False, "available") for k, (sid, _) in kept.items()}
    require(actual == expected and len(actual) == len(kept), "실제 서브넷과 계획 기준 불일치")
    endpoints = aws("ec2", "describe-vpc-endpoints", *filters)["VpcEndpoints"]
    tables = aws("ec2", "describe-route-tables", *filters)["RouteTables"]
    # A new subnet inherits the main table until the explicit association completes.
    main, = [t for t in tables if any(a["Main"] for a in t["Associations"])]
    local, = main["Routes"]
    require(local["GatewayId"] == "local" and local["DestinationCidrBlock"] == network["cidr"]
            and local["State"] == "active", "기본 테이블에서 VPC 외부 경로 발견")
    dedicated = {t["RouteTableId"]: t for t in tables
                 if not any(a["Main"] for a in t["Associations"])}
    require(set(dedicated) == {tid for _, tid in kept.values()} and len(dedicated) == len(kept),
            "전용 라우팅 테이블 목록 불일치")
    require(len(endpoints) == int(bool(kept)), "엔드포인트 수 불일치")
    if not kept:
        return
    endpoint = endpoints[0]
    previous = next(c for c in plan["resource_changes"] if c["address"] == ENDPOINT)["change"]["before"]
    require(endpoint["VpcEndpointId"] == previous["id"] and endpoint["State"] == "available"
            and endpoint["VpcEndpointType"] == "Gateway" and endpoint["ServiceName"] == SERVICE
            and set(endpoint["RouteTableIds"]) == set(dedicated), "실제 S3 엔드포인트 연결 불일치")
    check_policy(endpoint["PolicyDocument"], network)
    for sid, tid in kept.values():
        table = dedicated[tid]
        assoc, = table["Associations"]
        require(assoc["SubnetId"] == sid and assoc["AssociationState"]["State"] == "associated",
                "실제 테이블 연결 오류")
        routes = table["Routes"]
        require(len(routes) == 2 and all(r["State"] == "active" for r in routes)
                and any(r.get("DestinationCidrBlock") == network["cidr"] and r["GatewayId"] == "local"
                        for r in routes)
                and {r.get("GatewayId") for r in routes} == {"local", endpoint["VpcEndpointId"]}
                and any(r.get("DestinationPrefixListId") and r["GatewayId"] == endpoint["VpcEndpointId"]
                        for r in routes), "경로 누락 또는 예상 밖의 경로")


def prepare(network, zones, account, state):
    # Recreate the same fixed, isolated directory on both fresh hosted runners.
    work = Path(ENV["RUNNER_TEMP"]) / "egress"
    root = work / "examples/private-egress"
    root.mkdir(parents=True, exist_ok=False)
    for path in ("examples/private-egress", "modules/subnet-plan", "modules/aws-private-paths"):
        src, dst = HERE.parent / path, work / path
        dst.mkdir(parents=True, exist_ok=True)
        require(not list(src.glob("*.tf.json")) and not list(src.glob("*.tfvars*")),
                "실행 루트에 별도 JSON 구성 또는 변수 파일 발견")
        for file in src.glob("*.tf"):
            shutil.copyfile(file, dst / file.name)
    lock = ".terraform.lock.hcl"
    shutil.copyfile(HERE.parent / "examples/private-egress" / lock, root / lock)
    backend = {"bucket": state, "key": STATE, "region": REGION, "encrypt": True,
               "use_lockfile": True, "allowed_account_ids": [account]}
    (root / "backend.tf.json").write_text(json.dumps({"terraform": {"backend": {"s3": backend}}}))
    (root / "input.auto.tfvars.json").write_text(json.dumps({"network": network, "zones": zones}))
    version = json.loads(command("terraform", "version", "-json", cwd=root).stdout)
    require(version["terraform_version"] == CLI and version["platform"] == "linux_amd64", "Terraform 버전 오류")
    command("terraform", "fmt", "-check", "-recursive", cwd=work)
    command("terraform", "init", "-lockfile=readonly", "-input=false", cwd=root)
    command("terraform", "validate", cwd=root)
    return root


def make_plan(root, name, network, zones):
    result = command("terraform", "plan", "-detailed-exitcode", "-input=false", "-lock-timeout=60s",
                     "-out=" + name, cwd=root, allowed=(0, 2))
    plan = json.loads(command("terraform", "show", "-json", name, cwd=root).stdout)
    require(plan["variables"]["network"]["value"] == network
            and plan["variables"]["zones"]["value"] == zones, "계획에 포함된 입력 불일치")
    kept, added = inspect_plan(plan, network, zones, changed=result.returncode == 2)
    check_live(plan, network, zones, kept)
    return plan, added


def ticket_target(root, plans):
    data = [str(root), plans, ENV["GITHUB_REPOSITORY"], ENV["GITHUB_RUN_ID"], ENV["GITHUB_SHA"],
            CLI, ENV["LAB_REVIEWER_IDS"]]
    for name in ("backend.tf.json", "input.auto.tfvars.json", ".terraform.lock.hcl"):
        data.append(digest((root / name).read_bytes()))
    return digest(json.dumps(data).encode())


def write_output(name, value):
    with open(ENV["GITHUB_OUTPUT"], "a") as output:
        print(f"{name}={value}", file=output)


def apply_saved(root, saved, approved):
    # Only report addresses already accepted by inspect_plan. Outputs can be sensitive.
    events = {"apply_complete": "완료 응답", "apply_errored": "실패 응답"}
    known = {r["address"] for r in approved["resource_changes"]}
    result = command("terraform", "apply", "-json", "-input=false", "-lock-timeout=60s",
                     saved.name, cwd=root, allowed=(0, 1))
    for line in result.stdout.splitlines():
        event = json.loads(line)
        if event.get("type") in events:
            addr = event["hook"]["resource"]["addr"]
            if addr in known:
                summary(f"- {events[event['type']]} · `{addr}`")
    require(result.returncode == 0, "적용 실패 · 부분 변경 여부 조사 필요")


def run(phase):
    require(phase in ("plan", "gate", "apply"), "알 수 없는 배포 단계")
    check_source()
    if phase == "gate":
        approval()
        return
    if phase == "apply":
        approval()
    account, state, plans = ENV["LAB_ACCOUNT_ID"], ENV["LAB_STATE_BUCKET"], ENV["LAB_PLAN_BUCKET"]
    network = json.loads(ENV["LAB_NETWORK"])
    zones = json.loads((HERE / "zones.json").read_text())
    subnet_map(network, zones)
    check_target(phase, network, state, plans, account)
    root = prepare(network, zones, account, state)
    target = ticket_target(root, plans)
    key = f"egress/{ENV['GITHUB_RUN_ID']}/{ENV['GITHUB_SHA']}.tfplan"
    args = ("--bucket", plans, "--key", key, "--expected-bucket-owner", account)
    saved = root / "approved.tfplan"
    if phase == "plan":
        issued = int(time.time())
        _, added = make_plan(root, saved.name, network, zones)
        if not added:
            summary("### 변경 없음 · AWS 경로 구성 일치 · 승인 생략")
            return
        check_source()
        version = aws("s3api", "put-object", *args, "--if-none-match", "*", "--body", str(saved))["VersionId"]
        require(version and version != "null", "계획 버전 누락")
        ticket = dict(version=version, target=target, issued=issued, sha256=digest(saved.read_bytes()))
        write_output("ticket", json.dumps(ticket, separators=(",", ":")))
        write_output("ready", "true")
        change = "blue·green 신규 7건" if len(added) == 2 else "amber 신규 3건 · 공통 엔드포인트 변경 1건"
        expiry = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(issued + TTL_SECONDS))
        summary(f"### 승인 대기 · 서울 실습 계정 끝 네 자리 {account[-4:]}\n\n"
                f"{change} · 삭제 및 교체 0건 · 트래픽 전환 제외\n\n"
                f"새 테이블 ID는 적용 후 확인 · 만료 {expiry}\n\n"
                f"실행 {ENV['GITHUB_RUN_ID']} · 상태 `{STATE}` · 작업 공간 default\n\n"
                f"커밋 `{ENV['GITHUB_SHA']}` · 계획 SHA-256 `{ticket['sha256']}`")
        return

    ticket = json.loads(ENV["LAB_TICKET"])
    aws("s3api", "get-object", *args, "--version-id", ticket["version"], str(saved))
    check_ticket(ticket, target, digest(saved.read_bytes()), int(time.time()))
    approved = json.loads(command("terraform", "show", "-json", saved.name, cwd=root).stdout)
    inspect_plan(approved, network, zones, changed=True)
    fresh, added = make_plan(root, "compare.tfplan", network, zones)
    require(added and approved["resource_changes"] == fresh["resource_changes"]
            and approved["variables"] == fresh["variables"]
            and approved["output_changes"] == fresh["output_changes"], "승인 후 계획 변경")
    check_source()
    approval()
    check_ticket(ticket, target, digest(saved.read_bytes()), int(time.time()))
    summary("### 승인 원본 적용 시작 · 중간 실패 시 재실행 금지")
    apply_saved(root, saved, approved)
    summary("### 적용 종료 · AWS 연결과 잔여 변경 검사 중")
    _, changes = make_plan(root, "verify.tfplan", network, zones)
    require(not changes, "적용 후 변경 잔존")
    summary("### 네트워크 구성 확인 · 서비스 읽기 미검증 · 트래픽 전환 보류")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        require(len(sys.argv) == 2, "plan, gate 또는 apply 작업 필요")
        run(sys.argv[1])
    except Stop as exc:
        summary(f"### 중단 · {exc} · RUNBOOK.md 확인")
        sys.exit(1)
    except Exception as exc:
        summary(f"### 중단 · 설정 또는 응답 형식 확인 ({type(exc).__name__}) · RUNBOOK.md 확인")
        sys.exit(1)
