"""Exercise one checkout failure and verify its signals in the running Compose stack."""  # 결제 실패 한 건을 일으켜 메트릭·로그·트레이스가 실제 저장소까지 도착하는지 확인하는 스크립트입니다.

import json  # 백엔드가 보내 준 JSON을 파이썬 딕셔너리와 리스트로 읽습니다.
import time  # 재시도 간격과 전체 대기 시간을 측정하는 데 사용합니다.
from urllib.error import HTTPError, URLError  # 서버가 보낸 HTTP 오류와 서버에 연결할 때 생기는 오류를 구분합니다.
from urllib.parse import urlencode  # 검색 조건에 들어가는 공백과 따옴표를 URL에 안전하게 담는 함수를 가져옵니다.
from urllib.request import Request, urlopen  # HTTP 요청을 만들고 응답 본문을 읽는 데 필요한 도구입니다.


def fetch(url, params=None):  # 주소와 선택적인 검색 조건을 받아 GET 요청의 응답 본문을 돌려줍니다.
    if params:  # 검색 조건이 있는 요청에만 쿼리 문자열을 붙입니다.
        url += "?" + urlencode(params)  # 예를 들어 결제 실패 조건은 주소 끝에 '?fail=1'로 붙습니다.
    with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=5) as response:  # JSON 응답을 요청하고 연결이나 읽기가 오래 막히지 않도록 5초 타임아웃을 둡니다.
        return response.read()  # 연결이 닫히기 전에 응답 본문 전체를 바이트열로 읽습니다.


def wait_for(label, check, timeout=120):  # 저장소에 데이터가 나타날 때까지 검사 함수를 반복 실행합니다. 기본 대기 한도는 120초입니다.
    deadline = time.monotonic() + timeout  # 시스템 시각이 조정돼도 대기 시간을 정확히 잴 수 있는 시계로 마감 시점을 계산합니다.
    detail = "no matching data"  # 아직 결과가 없는 경우에 보여 줄 기본 진단 문구입니다.
    while time.monotonic() < deadline:  # 마감 시각을 지나기 전까지만 다시 검사합니다.
        try:  # 서비스가 기동 중이어서 이번 조회만 실패할 수도 있으므로 예외를 처리합니다.
            result = check()  # 인자로 전달받은 검사를 한 번 실행합니다.
            if result:  # 검사가 참이거나 비어 있지 않은 결과를 돌려주면 성공으로 봅니다.
                print(f"PASS {label}", flush=True)  # 어느 단계가 통과했는지 컨테이너 로그에 즉시 표시합니다.
                return result  # 성공한 결과를 호출자에게 넘겨 초기 카운터 값처럼 다음 검사에 활용할 수 있게 합니다.
            detail = "no matching data"  # 조회는 성공했지만 조건에 맞는 데이터가 아직 없었다고 기록합니다.
        except (URLError, OSError, ValueError) as exc:  # 연결·읽기 오류나 응답 해석 오류가 생기면 남은 시간 동안 다시 시도합니다.
            detail = str(exc)  # 끝내 실패할 경우 원인을 알 수 있도록 마지막 예외 내용을 보관합니다.
        time.sleep(2)  # 백엔드를 연속으로 호출하지 않도록 다음 조회까지 2초 쉽니다.
    raise SystemExit(f"FAIL {label} after {timeout}s ({detail})")  # 마감까지 성공하지 못하면 검사 이름과 마지막 진단 내용을 출력하고 실패로 종료합니다.


def error_count():  # Prometheus가 수집해 둔 결제 서비스의 서버 오류 누적 건수를 조회합니다.
    query = 'demo_http_requests_total{job="checkout",service="checkout",status_class="5xx"}'  # 결제 서비스의 HTTP 5xx 카운터만 선택하는 PromQL 식입니다.
    result = json.loads(fetch("http://prometheus:9090/api/v1/query", {"query": query}))  # Prometheus 즉시 조회 API를 호출해 현재 시점의 결과를 해석합니다.
    return [float(item["value"][1]) for item in result["data"]["result"]]  # 각 시계열의 [시각, 값] 쌍에서 값만 꺼내 숫자 목록으로 바꿉니다. 결과가 없으면 빈 목록입니다.


def main():  # 준비 확인, 실패 요청 생성, 세 저장소 조회를 순서대로 진행합니다.
    wait_for("Tempo ready", lambda: fetch("http://tempo:3200/ready"))  # 트레이스를 보낼 Tempo가 준비됐는지 먼저 확인합니다.
    wait_for("Loki ready", lambda: fetch("http://loki:3100/ready"))  # 오류 로그를 받을 Loki의 준비 상태도 확인합니다.
    baseline = wait_for("Prometheus scraped checkout", error_count)[0]  # 실패 전 첫 번째 시계열 값을 기준으로 저장합니다. 누적값이 0이어도 수집된 값이면 유효합니다.
    try:  # 실패를 유도한 요청은 HTTP 예외로 돌아오므로 여기에서 처리합니다.
        fetch("http://demo:8000/checkout", {"fail": 1})  # 데모 서버에 결제 타임아웃을 유도하는 요청을 한 번 보냅니다.
    except HTTPError as exc:  # 서버가 오류 상태 코드를 보냈을 때 코드와 본문을 확인합니다.
        with exc:  # 오류 응답도 본문을 다 읽은 뒤 연결을 닫도록 관리합니다.
            if exc.code != 503:  # 실험에서 의도한 응답은 서비스 이용 불가를 뜻하는 503입니다.
                raise  # 예상 밖의 상태 코드는 원래 예외를 그대로 전달해 실험을 중단합니다.
            trace_id = json.load(exc)["trace_id"]  # 이 요청만 로그와 트레이스에서 찾아낼 수 있도록 응답 본문의 추적 ID를 꺼냅니다.
    else:  # HTTP 오류 없이 요청이 끝났으면 의도한 장애가 일어나지 않은 경우입니다.
        raise SystemExit("FAIL expected a 503 response")  # 신호 검사를 계속할 수 없으므로 어떤 응답을 기대했는지 알리고 종료합니다.
    print(f"Probe trace ID {trace_id}", flush=True)  # Grafana에서 같은 요청을 직접 찾아볼 수 있도록 추적 ID를 출력합니다.

    def logged():  # 방금 보낸 실패 요청의 로그가 Loki에 도착했는지 검사합니다.
        query = '{service_name="checkout"} |= "' + trace_id + '"'  # 결제 서비스의 로그 스트림에서 이번 요청의 추적 ID를 포함한 줄만 검색합니다.
        data = json.loads(fetch("http://loki:3100/loki/api/v1/query_range", {"query": query}))  # Loki의 시간 범위 조회 API에서 일치하는 로그 묶음을 받아옵니다.
        for stream in data["data"]["result"]:  # 서로 다른 레이블 조합으로 묶인 로그 스트림을 하나씩 확인합니다.
            for _, line in stream["values"]:  # 각 항목의 시각은 건너뛰고 실제 로그 한 줄을 꺼냅니다.
                event = json.loads(line)  # 앱이 남긴 JSON 로그를 해석해 추적 ID와 오류 사유를 읽을 준비를 합니다.
                if event.get("trace_id") == trace_id and event.get("error") == "payment_timeout":  # 같은 요청에서 결제 타임아웃이 발생했다는 두 조건을 모두 확인합니다.
                    return True  # 해당 로그를 찾았으므로 이번 검사를 통과합니다.
        return False  # 이번 조회에 로그가 없으면 호출자가 잠시 후 다시 시도합니다.

    def traced():  # 같은 요청의 결제 승인 구간이 Tempo에도 실패로 기록됐는지 확인합니다.
        trace = json.loads(fetch("http://tempo:3200/api/traces/" + trace_id))  # 추적 ID를 주소에 넣어 Tempo에서 해당 요청의 트레이스를 조회합니다.
        for batch in trace.get("batches", trace.get("resourceSpans", [])):  # 응답 형식에 따라 두 필드 이름 중 하나에서 리소스별 span 묶음을 꺼냅니다.
            for scope in batch.get("scopeSpans", []):  # 계측 도구별로 묶여 있는 span 목록을 순회합니다.
                for span in scope["spans"]:  # 요청 처리 과정에서 기록한 각 작업 구간을 하나씩 확인합니다.
                    if span["name"] == "payment.authorize" and span.get("status", {}).get("message") == "payment_timeout":  # 결제 승인 작업의 상태 메시지에 의도한 타임아웃 원인이 있는지 확인합니다.
                        return True  # 실패한 결제 승인 구간을 찾았으므로 검사를 통과합니다.
        return False  # 아직 해당 구간이 없으면 다음 조회에서 다시 확인합니다.

    wait_for("Prometheus observed additional 5xx", lambda: any(n > baseline for n in error_count()))  # 실패 주입 전보다 5xx 카운터가 커져서 Prometheus에 반영될 때까지 기다립니다.
    wait_for("Loki contains the failure and its trace ID", logged)  # Loki에서 같은 추적 ID의 오류 로그를 찾을 때까지 기다립니다.
    wait_for("Tempo contains the failed payment span for the same request", traced)  # Tempo에서 같은 추적 ID의 실패 구간을 찾으면 마지막 검사가 끝납니다.


if __name__ == "__main__":  # 이 파일을 직접 실행한 경우에만 통합 검사를 시작합니다.
    main()  # 위에 정의한 검증 절차를 실행합니다.
