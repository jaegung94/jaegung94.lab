"""Send steady, bounded traffic to the checkout lab; omit --duration to run continuously."""  # 일정한 속도로 결제 요청을 보내는 도구이며, 실행 시간을 생략하면 계속 요청합니다.

import argparse  # 명령줄에서 URL, 요청 속도, 실행 시간을 읽는 도구를 가져옵니다.
import math  # 실행 시간 값이 유한한지 검사하고 종료 시각을 무한대로 지정하는 데 사용합니다.
import sys  # 오류 메시지를 표준 오류로 보내고 실행 결과를 종료 코드로 돌려줄 때 사용합니다.
import time  # 요청을 보낼 시각을 재고 다음 요청까지 기다릴 때 사용합니다.
from urllib.error import HTTPError, URLError  # HTTP 오류 응답과 서버에 연결할 때 발생하는 오류를 구분합니다.
from urllib.request import urlopen  # 결제 서버에 GET 요청을 보내는 표준 라이브러리 함수를 가져옵니다.


def main():  # 옵션 해석부터 요청 전송과 결과 집계까지 담당하는 함수입니다.
    parser = argparse.ArgumentParser(description=__doc__)  # 파일 맨 위의 설명을 명령줄 도움말에 표시합니다.
    parser.add_argument("--url", default="http://127.0.0.1:8000")  # 대상 서버 주소를 받습니다. 기본값은 현재 컴퓨터의 8000번 포트입니다.
    parser.add_argument("--mode", choices=("healthy", "incident"), default="healthy")  # 정상 요청과 장애 요청 중 하나를 선택합니다. 기본값은 정상 요청입니다.
    parser.add_argument("--rate", type=float, default=2, help="requests per second (max 20)")  # 초당 목표 요청 수를 실수로 받습니다. 기본값은 초당 두 건입니다.
    parser.add_argument("--duration", type=float, help="run for this many seconds")  # 몇 초 동안 요청을 보낼지 지정하는 선택 옵션입니다.
    args = parser.parse_args()  # 입력한 옵션을 읽어 args.url, args.rate 같은 속성에 담습니다.
    if not 0 < args.rate <= 20:  # 요청 속도가 초당 0건 초과, 20건 이하인지 확인합니다.
        parser.error("--rate must be greater than 0 and at most 20")  # 허용 범위를 벗어나면 입력 오류를 알리고 실행을 끝냅니다.
    if args.duration is not None and (not math.isfinite(args.duration) or args.duration <= 0):  # 실행 시간을 지정했다면 무한대, NaN, 0, 음수를 걸러냅니다.
        parser.error("--duration must be a positive finite number")  # 실행 시간에는 유한한 양수를 넣으라는 메시지를 출력하고 종료합니다.

    suffix = "/checkout?fail=1" if args.mode == "incident" else "/checkout"  # 장애 모드는 결제 실패를 유도하는 fail=1을 붙이고 정상 모드는 기본 경로를 씁니다.
    url = args.url.rstrip("/") + suffix  # 서버 주소 끝의 슬래시를 제거한 뒤 선택한 결제 경로를 붙입니다.
    expected = 503 if args.mode == "incident" else 200  # 장애 재현에서 기대하는 응답은 503이고 정상 결제에서 기대하는 응답은 200입니다.
    interval = 1 / args.rate  # 초당 요청 수의 역수로 요청 시작 간격을 계산합니다. 초당 2건이면 0.5초입니다.
    deadline = time.monotonic() + args.duration if args.duration else math.inf  # 시스템 시각 조정의 영향을 받지 않는 시계로 종료 시점을 정하고, 시간 제한이 없으면 무한대로 둡니다.
    matched = 0  # 예상한 상태 코드를 받은 요청 수를 0에서 시작합니다.
    unexpected = 0  # 예상 밖 응답이나 연결 오류가 발생한 요청 수도 따로 셉니다.
    while time.monotonic() < deadline:  # 정해 둔 종료 시각에 도달할 때까지 요청을 반복합니다.
        started = time.monotonic()  # 이번 요청의 시작 시각을 기록해 다음 요청을 보낼 간격을 맞춥니다.
        try:  # 응답과 연결 오류를 모두 집계할 수 있도록 요청을 시도합니다.
            with urlopen(url, timeout=2) as response:  # 2초 타임아웃으로 GET 요청을 보내고, 블록이 끝나면 응답을 닫습니다.
                status = response.status  # 정상적으로 받은 응답에서 HTTP 상태 코드를 꺼냅니다.
        except HTTPError as error:  # 503 같은 HTTP 오류 응답은 urlopen이 예외로 전달하므로 여기서 받습니다.
            with error:  # 오류 응답도 처리가 끝나면 닫히도록 문맥 관리자를 사용합니다.
                status = error.code  # 예외에서 실제 상태 코드를 읽어 의도한 장애 응답인지 비교할 수 있게 합니다.
        except (OSError, URLError):  # 연결 거부나 시간 초과 등 요청을 완료하지 못한 경우를 처리합니다.
            status = None  # HTTP 상태 코드를 얻지 못했음을 None으로 표시합니다.

        if status == expected:  # 실제 상태 코드와 현재 모드에서 기대하는 상태 코드가 같은지 봅니다.
            matched += 1  # 의도한 응답을 받은 건수를 하나 늘립니다. 장애 모드에서는 503도 여기에 포함됩니다.
        else:  # 다른 상태 코드를 받았거나 서버 연결에 실패했을 때의 처리입니다.
            unexpected += 1  # 예상과 달랐던 요청의 건수를 하나 늘립니다.
            if unexpected == 1:  # 같은 문제가 반복될 때 출력이 쌓이지 않도록 첫 번째 사례만 알립니다.
                print(f"Expected {expected}, received {status or 'connection error'}", file=sys.stderr)  # 기대 코드와 실제 결과를 표준 오류에 쓰고, 코드가 없으면 연결 오류라고 표시합니다.
        sleep_until = min(started + interval, deadline)  # 다음 요청 예정 시각과 실험 종료 시각 중 먼저 오는 시각까지만 기다립니다.
        time.sleep(max(0, sleep_until - time.monotonic()))  # 이미 요청 처리에 쓴 시간을 빼고 남은 만큼만 쉽니다. 예정 시각을 넘겼으면 바로 진행합니다.
    print(f"mode={args.mode} expected_status={expected} matched={matched} unexpected={unexpected}")  # 실험이 끝나면 사용한 모드, 기대 상태 코드, 일치 건수와 불일치 건수를 출력합니다.
    return int(unexpected > 0)  # 기대와 다른 결과가 한 번이라도 있었으면 1을, 모두 기대대로였으면 0을 반환합니다.


if __name__ == "__main__":  # 이 파일을 명령줄에서 직접 실행할 때 부하 생성을 시작합니다.
    sys.exit(main())  # main의 결과를 종료 코드로 전달해 셸에서도 실험의 성공 여부를 확인할 수 있게 합니다.
