"""Render Prometheus EC2 scrape configs, or model their assignments offline."""  # 프로메테우스 수집 설정을 만들고 EC2 서버가 어느 수집기에 배정될지 계산하는 도구다.

import argparse  # 명령줄 옵션을 해석하고 사용법을 보여 주는 표준 모듈을 불러온다.
from collections import Counter  # 서버 수를 샤드별로 집계하기 위해 Counter를 불러온다.
import hashlib  # 인스턴스 ID를 일정한 해시값으로 바꾸는 데 쓴다.
from pathlib import Path  # 파일과 디렉터리 경로를 다루는 Path를 불러온다.
import re  # 리전 이름과 인스턴스 ID의 형식을 정규식으로 검사한다.
from string import Template  # 설정 파일 안의 자리표시자를 실제 값으로 치환하는 데 쓴다.

SHARDS = 4  # 전체 서버를 나눠 맡는 수집 그룹인 샤드를 네 개로 정한다.
REPLICAS = ("a", "b")  # 한 수집기가 멈춰도 같은 서버를 수집하도록 샤드마다 복제본 a와 b를 둔다.
TEMPLATE = Path(__file__).with_name("prometheus.yml.tmpl")  # 이 스크립트와 같은 디렉터리에 있는 프로메테우스 설정 양식의 경로를 찾는다.


def shard_for(instance_id):  # 한 EC2 인스턴스를 맡을 샤드의 번호를 계산한다.
    # 프로메테우스의 hashmod 규칙과 같은 방식으로 계산해야 실제 수집 대상과 일치한다.
    digest = hashlib.md5(instance_id.encode("ascii")).digest()  # 인스턴스 ID를 ASCII 바이트로 바꾼 뒤 MD5 해시 16바이트를 얻는다.
    return int.from_bytes(digest[8:], byteorder="big") % SHARDS  # 마지막 8바이트를 큰 자리부터 정수로 읽고, 4로 나눈 나머지인 0~3을 샤드 번호로 쓴다.


def render(directory, region, workspace):  # 출력 폴더, AWS 리전, AMP 워크스페이스 ID를 받아 수집기별 설정을 만든다.
    template = Template(TEMPLATE.read_text())  # 양식 파일을 읽어 리전과 샤드 번호 등을 채울 수 있도록 준비한다.
    directory.mkdir(parents=True, exist_ok=True)  # 상위 폴더까지 만들며, 출력 폴더가 이미 있으면 그대로 사용한다.
    for shard in range(SHARDS):  # 0번부터 차례로 각 샤드의 설정을 준비한다.
        for replica in REPLICAS:  # 같은 샤드를 담당할 두 수집기 a와 b의 설정을 각각 만든다.
            config = template.substitute(region=region, workspace=workspace, shard=shard,  # 양식에 AWS 리전, 메트릭을 보낼 워크스페이스, 현재 샤드 번호를 채운다.
                                         replica=replica, shards=SHARDS)  # 복제본 이름과 전체 샤드 수까지 채워 이 수집기의 설정을 완성한다.
            path = directory / f"shard-{shard}-{replica}.yml"  # 어느 샤드의 어느 수집기인지 파일 이름으로 구분한다.
            path.write_text(config)  # 완성한 YAML 설정을 해당 경로에 저장한다.


def main():  # 사용자가 선택한 명령에 따라 설정 생성 또는 서버 배정 확인을 실행한다.
    parser = argparse.ArgumentParser(description=__doc__)  # 파일 맨 위의 설명을 명령줄 도움말에 표시한다.
    commands = parser.add_subparsers(dest="command", required=True)  # 사용자가 하위 명령을 하나 선택하게 하고 그 이름을 command에 담는다.
    generate = commands.add_parser("render", help="write one config per scraper")  # 수집기마다 YAML 파일을 만드는 render 명령을 등록한다.
    generate.add_argument("--out", type=Path, required=True)  # 생성한 파일을 보관할 폴더를 필수 옵션으로 받아 경로 객체로 바꾼다.
    generate.add_argument("--region", required=True)  # EC2를 검색하고 메트릭을 전송할 AWS 리전을 입력받는다.
    generate.add_argument("--workspace", required=True)  # 메트릭을 저장할 Amazon Managed Service for Prometheus(AMP) 워크스페이스 ID를 입력받는다.
    check = commands.add_parser("inventory", help="inspect shard balance")  # 서버가 샤드별로 몇 대씩 나뉘는지 확인하는 inventory 명령을 등록한다.
    check.add_argument("--file", type=Path, help="one EC2 ID per line (default: 2000 synthetic IDs)")  # 서버 ID 목록 파일을 선택적으로 받으며 한 줄을 인스턴스 한 대로 읽는다.
    args = parser.parse_args()  # 실행 시 입력한 명령과 옵션을 해석한다.
    if args.command == "render":  # 설정 파일 생성을 선택했을 때의 처리다.
        if not re.fullmatch(r"[a-z]{2}-[a-z0-9-]+-[0-9]+", args.region):  # 입력 전체가 ap-northeast-2 같은 리전 이름 형식인지 검사한다.
            parser.error("invalid AWS region")  # 형식이 맞지 않으면 사용법과 오류를 출력하고 종료한다.
        if not re.fullmatch(r"ws-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", args.workspace):  # 워크스페이스 ID가 ws- 뒤에 소문자 16진수 UUID가 붙는 형식인지 확인한다.
            parser.error("expected an AMP workspace ID such as ws-00000000-0000-0000-0000-000000000000")  # 형식이 틀리면 올바른 ID 예시를 출력하고 종료한다.
        render(args.out, args.region, args.workspace)  # 검사를 통과한 값으로 샤드와 복제본 조합별 설정을 저장한다.
        return  # 설정 생성이 끝났으므로 여기서 명령 처리를 마친다.

    ids = ([line.strip() for line in args.file.read_text().splitlines() if line.strip()]  # 목록 파일에서 빈 줄을 건너뛰고 각 ID 양끝의 공백을 제거한다.
           if args.file else [f"i-{number:017x}" for number in range(2000)])  # 파일을 지정하지 않으면 17자리 16진수로 된 가상 인스턴스 ID 2,000개를 만든다.
    if not ids or any(not re.fullmatch(r"i-(?:[0-9a-f]{8}|[0-9a-f]{17})", item) for item in ids):  # 목록이 비었거나 i- 뒤에 8자리 또는 17자리 소문자 16진수가 오지 않는 ID가 있는지 검사한다.
        parser.error("inventory must contain one EC2 instance ID per line")  # 잘못된 목록을 받으면 입력 형식을 안내하고 종료한다.
    if len(ids) != len(set(ids)):  # 원본 개수와 중복을 제거한 개수를 비교해 같은 ID가 두 번 들어갔는지 찾는다.
        parser.error("inventory contains duplicate instance IDs")  # 같은 서버를 두 번 집계하지 않도록 오류를 출력하고 종료한다.
    counts = Counter(shard_for(instance_id) for instance_id in ids)  # 서버마다 담당 샤드를 계산해 샤드별 서버 수를 센다.
    for shard in range(SHARDS):  # 네 샤드의 결과를 샤드 번호 순서로 출력한다.
        print(f"shard-{shard}: {counts[shard]} targets per replica")  # 해당 샤드의 복제본 한 대가 수집할 서버 수를 보여 준다.
    print(f"{len(ids)} unique targets, {len(ids) * len(REPLICAS)} scrapes per interval across HA pairs")  # 고유 서버 수와 두 복제본을 합친 주기당 예상 수집 횟수를 출력한다.


if __name__ == "__main__":  # 이 파일을 명령줄에서 직접 실행했는지 확인한다.
    main()  # 명령줄 인수를 읽고 선택한 작업을 수행한다.
