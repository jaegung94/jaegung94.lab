"""Checkout workload for the local monitoring lab. Only /checkout counts toward its SLI."""  # 로컬 결제 모니터링 실습 서버다. 서비스 수준 지표(SLI)에는 /checkout 요청만 집계한다.

import json  # 요청 로그와 트레이스, HTTP 응답을 JSON으로 변환할 때 사용한다.
import logging  # 결제 로그를 콘솔과 파일로 보내는 로거를 구성한다.
from logging.handlers import RotatingFileHandler  # 로그 파일이 일정 크기에 도달하면 다음 파일로 교체하는 핸들러를 가져온다.
import os  # 환경 변수에서 로그 경로, 수신 주소, 서버 포트를 읽는 데 사용한다.
import queue  # 요청 처리 스레드와 전송 스레드 사이에서 트레이스를 전달할 큐를 제공한다.
import secrets  # 트레이스와 개별 작업 구간(span)을 구별할 무작위 식별자를 만든다.
import sys  # 일반 로그는 표준 출력, 전송 실패 경고는 표준 오류에 쓰는 데 사용한다.
import threading  # 트레이스 전송을 별도로 실행할 스레드와 경고 출력을 조율할 잠금을 제공한다.
import time  # 결제 지연을 흉내 내고 요청의 시작 시각과 경과 시간을 측정한다.
from datetime import datetime, timezone  # 로그에 시간대가 포함된 UTC 시각을 남길 때 사용한다.
from http import HTTPStatus  # 숫자 상태 코드에 대응하는 HTTP 표준 문구를 찾는다.
from urllib.error import URLError  # 트레이스 전송 중 주소 연결 등에 실패한 경우를 처리한다.
from urllib.parse import parse_qs  # URL의 쿼리 문자열을 매개변수별 값 목록으로 해석한다.
from urllib.request import Request, urlopen  # 트레이스 전송용 HTTP 요청을 만들고 수신 서버로 보낸다.
from wsgiref.simple_server import WSGIRequestHandler, make_server  # 파이썬 웹 앱을 실행할 WSGI 서버와 기본 요청 처리기를 가져온다.


SERVICE = "checkout"  # 메트릭, 로그, 트레이스에 같은 결제 서비스 이름을 사용한다.
BUCKETS = (0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5)  # 요청 지연을 분류할 상한을 초 단위로 정한다. 첫 값 0.01초는 10ms다.


class CheckoutMetrics:  # 이 서버 프로세스가 관측한 결제 요청 수와 처리 시간을 보관한다.
    def __init__(self):  # 서버가 시작될 때 각 누적값을 초기화한다.
        self.requests = {"2xx": 0, "5xx": 0}  # 첫 수집에서도 성공과 서버 오류 카운터가 모두 보이도록 0에서 시작한다.
        self.buckets = {limit: 0 for limit in BUCKETS}  # 각 지연 상한까지 완료된 누적 요청 수를 담을 칸을 만든다.
        self.duration_sum = 0.0  # 모든 결제 요청의 처리 시간 합계를 초 단위로 누적한다.

    def observe(self, status, seconds):  # 결제 요청 한 건이 끝나면 그 결과와 처리 시간을 집계한다.
        self.requests[f"{status // 100}xx"] += 1  # 상태 코드를 100으로 나눈 몫으로 200은 2xx, 503은 5xx에 한 건 더한다.
        self.duration_sum += seconds  # 이번 요청에 걸린 시간을 누적 합계에 더한다.
        for limit in BUCKETS:  # 짧은 지연부터 긴 지연까지 모든 버킷의 상한을 살펴본다.
            if seconds <= limit:  # 이번 요청의 처리 시간이 해당 상한 이하인지 확인한다.
                self.buckets[limit] += 1  # 조건을 만족하는 모든 버킷에 더해 Prometheus의 누적 히스토그램을 만든다.

    def render(self):  # 현재 집계값을 Prometheus가 읽을 텍스트로 만든다.
        label = f'service="{SERVICE}"'  # 같은 서비스의 시계열을 묶어 조회할 수 있도록 서비스 라벨을 준비한다.
        count = sum(self.requests.values())  # 성공 건수와 실패 건수를 더해 관측한 전체 결제 요청 수를 구한다.
        metric = "demo_http_request_duration_seconds"  # 히스토그램에서 공통으로 사용할 메트릭 이름에 단위인 초를 명시한다.
        lines = ["# TYPE demo_http_requests_total counter"]  # 요청 수 메트릭이 누적 카운터임을 알리는 선언으로 출력을 시작한다.
        for status, value in self.requests.items():  # 상태 코드 그룹과 해당 그룹의 요청 건수를 하나씩 꺼낸다.
            lines.append(f'demo_http_requests_total{{{label},status_class="{status}"}} {value}')  # 서비스와 상태 코드 그룹별 요청 건수를 시계열 한 줄로 추가한다.
        lines.append(f"# TYPE {metric} histogram")  # 뒤에 나오는 버킷과 합계, 건수가 하나의 히스토그램에 속한다고 선언한다.
        for limit, value in self.buckets.items():  # 각 지연 상한과 그 이하에서 처리된 요청 수를 함께 읽는다.
            lines.append(f'{metric}_bucket{{{label},le="{limit}"}} {value}')  # 버킷 상한을 le 라벨에 넣는다. 예를 들어 le="0.1"은 100ms 이하를 뜻한다.
        lines.extend([  # 마지막 무한대 버킷과 히스토그램 집계값들을 한꺼번에 추가한다.
            f'{metric}_bucket{{{label},le="+Inf"}} {count}',  # 무한대 이하에는 모든 요청이 속하므로 전체 요청 수를 기록한다.
            f"{metric}_sum{{{label}}} {self.duration_sum}",  # 평균 처리 시간을 계산할 때 분자로 쓸 누적 시간 합계를 기록한다.
            f"{metric}_count{{{label}}} {count}",  # 평균 처리 시간을 계산할 때 분모로 쓸 관측 건수를 기록한다.
        ])  # 버킷 및 집계값 추가를 마치면 히스토그램 출력이 완성된다.
        return "\n".join(lines) + "\n"  # 각 메트릭을 한 줄씩 배치하고 마지막 줄도 줄바꿈으로 끝낸다.


def string_attribute(key, value):  # 속성 이름과 문자열 값을 OTLP가 기대하는 구조로 묶는다.
    return {"key": key, "value": {"stringValue": value}}  # 속성 이름은 key에, 문자열의 타입과 내용은 value.stringValue에 넣는다.


def trace_payload(trace_id, started, payment_start, payment_end, ended, status):  # 요청 식별자, 구간별 시각, 응답 상태로 전송할 트레이스 데이터를 만든다.
    """Encode the request and simulated payment as parent and child OTLP spans."""  # 결제 요청 전체를 부모 span으로, 그 안의 승인 작업을 자식 span으로 기록한다.
    parent_id = secrets.token_hex(8)  # 요청 전체를 가리킬 8바이트 식별자를 16자리 16진수로 만든다.
    request_span = {  # 부모 span에 담을 필드를 사전으로 모은다.
        "traceId": trace_id, "spanId": parent_id, "name": "GET /checkout", "kind": 2,  # 요청의 trace ID와 span ID를 연결한다. kind 2는 서버가 받은 요청을 뜻한다.
        "startTimeUnixNano": str(started), "endTimeUnixNano": str(ended),  # 나노초 단위 시작·종료 시각을 OTLP JSON의 정수 표현에 맞춰 문자열로 담는다.
        "attributes": [  # HTTP 요청을 검색하거나 분류할 수 있도록 속성 목록을 준비한다.
            string_attribute("http.request.method", "GET"),  # 요청의 HTTP 메서드가 GET임을 기록한다.
            string_attribute("http.route", "/checkout"),  # 같은 경로의 요청들을 묶어 볼 수 있도록 라우트 이름을 기록한다.
            {"key": "http.response.status_code", "value": {"intValue": str(status)}},  # 실제 응답 코드를 OTLP의 정수형 속성으로 기록한다.
        ],  # 메서드, 경로, 응답 코드를 부모 span의 속성으로 묶는다.
    }  # 여기까지가 결제 요청 전체를 나타내는 부모 span이다.
    payment_span = {  # 결제 승인 구간을 나타낼 자식 span의 필드를 준비한다.
        "traceId": trace_id, "spanId": secrets.token_hex(8), "parentSpanId": parent_id,  # 부모와 같은 trace ID, 고유한 span ID, 부모를 가리키는 ID를 함께 넣는다.
        "name": "payment.authorize", "kind": 1,  # 결제 승인 작업에 이름을 붙인다. kind 1은 서비스 내부 작업을 뜻한다.
        "startTimeUnixNano": str(payment_start), "endTimeUnixNano": str(payment_end),  # 승인 작업 자체의 시작·종료 시각을 나노초 단위로 기록한다.
    }  # 여기까지가 결제 승인에 걸린 시간을 보여 주는 자식 span이다.
    if status == 503:  # 서비스가 결제 실패를 뜻하는 503을 반환했는지 확인한다.
        for span in (request_span, payment_span):  # 요청과 승인 구간 모두에 오류 표시를 남기도록 두 span을 순회한다.
            span["status"] = {"code": 2, "message": "payment_timeout"}  # span의 상태 코드를 오류(2)로 표시하고 원인을 결제 시간 초과로 기록한다.
        payment_span["attributes"] = [string_attribute("error.type", "payment_timeout")]  # 승인 span의 오류 유형을 속성으로도 남겨 원인별 검색을 돕는다.
    return {"resourceSpans": [{  # 서비스별 span 묶음을 담는 OTLP 요청 본문을 반환한다.
        "resource": {"attributes": [string_attribute("service.name", SERVICE)]},  # 이 트레이스를 생성한 서비스의 이름을 리소스 속성에 넣는다.
        "scopeSpans": [{  # 어느 계측 코드가 span을 만들었는지 나타내는 묶음을 연다.
            "scope": {"name": "checkout-lab"},  # 실습 계측 코드의 이름을 checkout-lab으로 표시한다.
            "spans": [request_span, payment_span],  # 결제 요청과 승인 작업을 한 목록에 담아 함께 전송한다.
        }],  # 두 span이 같은 계측 코드에서 나왔다는 묶음을 완성한다.
    }]}  # 서비스 정보와 span을 포함한 OTLP 요청 본문을 완성한다.


def start_trace_exporter(endpoint):  # 트레이스 전송을 준비하고 앱이 호출할 접수 함수를 돌려준다.
    """Bound the backlog so a slow collector cannot stall checkout requests."""  # 수신 서버의 응답이 늦어져도 결제 처리를 계속하도록 대기열 크기를 제한한다.
    if not endpoint:  # 트레이스를 받을 주소가 설정되었는지 확인한다.
        return lambda payload: None  # 주소가 없으면 데이터를 받아도 전송 작업을 하지 않는 함수를 돌려준다.
    pending = queue.Queue(maxsize=64)  # 아직 전송하지 않은 트레이스를 최대 64건까지 대기시킨다.
    last_warning = 0.0  # 전송 누락 경고를 마지막으로 출력한 시각을 저장할 변수를 둔다.
    warning_lock = threading.Lock()  # 여러 스레드가 동시에 경고 시각을 갱신하지 않도록 잠금을 마련한다.

    def report_loss(reason):  # 전송에 실패한 이유를 표준 오류로 알리는 내부 함수다.
        nonlocal last_warning  # 바깥 함수가 보관한 마지막 경고 시각을 이 함수 안에서 갱신한다.
        with warning_lock:  # 경고 시각을 확인하고 수정하는 동안 한 스레드만 접근하도록 한다.
            now = time.monotonic()  # 시스템 시각 변경에 영향받지 않는 시계로 경과 시간을 잰다.
            if now - last_warning > 10:  # 마지막 경고 후 10초가 지났을 때만 새 경고를 출력한다.
                last_warning = now  # 다음 경고의 기준이 되도록 이번 출력 시각을 저장한다.
                print(f"Trace export dropped a request ({reason})", file=sys.stderr, flush=True)  # 어떤 트레이스 전송이 누락됐는지 그 이유를 표준 오류에 즉시 출력한다.

    def export():  # 큐에 쌓인 트레이스를 실제 HTTP 요청으로 보내는 내부 함수다.
        while True:  # 서버가 실행되는 동안 전송 작업을 반복한다.
            payload = pending.get()  # 큐에 데이터가 올 때까지 전송 스레드에서 기다린 후 한 건을 꺼낸다.
            request = Request(endpoint, data=json.dumps(payload).encode(),  # 트레이스를 JSON 바이트로 변환해 수신 주소로 보낼 POST 요청을 만든다.
                              headers={"Content-Type": "application/json"})  # 수신 서버가 본문 형식을 해석할 수 있도록 JSON 헤더를 지정한다.
            try:  # 전송 오류를 처리할 수 있도록 네트워크 작업을 감싼다.
                with urlopen(request, timeout=2) as response:  # 네트워크 작업의 타임아웃을 2초로 두고 요청을 보낸다.
                    response.read()  # 응답 본문을 읽고 with 블록을 나갈 때 연결을 정리한다.
            except (OSError, URLError) as error:  # 연결 실패나 타임아웃 등으로 전송하지 못한 경우를 잡는다.
                report_loss(error)  # 누락 원인을 경고 처리 함수에 전달한 뒤 다음 데이터를 기다린다.

    def enqueue(payload):  # 요청 처리 코드가 전송할 트레이스를 큐에 맡기는 함수다.
        try:  # 큐가 이미 가득 찼을 때의 예외를 처리할 준비를 한다.
            pending.put_nowait(payload)  # 빈자리 생기기를 기다리지 않고 트레이스를 큐에 넣는다.
        except queue.Full:  # 대기열 64칸이 모두 차 있으면 이번 트레이스를 접수할 수 없다.
            report_loss("queue full")  # 이번 데이터가 대기열 포화로 빠졌다는 사실을 경고 처리 함수에 알린다.

    threading.Thread(target=export, daemon=True).start()  # 서버 종료를 막지 않는 데몬 스레드에서 전송 루프를 시작한다.
    return enqueue  # 앱이 네트워크 전송 대신 큐 접수만 수행하도록 접수 함수를 반환한다.


def create_app(log, export):  # 로그와 트레이스를 받을 함수를 인자로 받아 WSGI 앱을 만든다.
    metrics = CheckoutMetrics()  # 앱이 처리하는 요청들이 같은 누적 메트릭을 사용하도록 한 번만 생성한다.

    def application(environ, start_response):  # WSGI 서버가 요청마다 호출하는 함수로, 요청 정보와 응답 시작 함수를 받는다.
        path = environ["PATH_INFO"]  # 서버가 전달한 요청 정보에서 경로 부분을 꺼낸다.
        content_type = "application/json"  # 일반 응답의 기본 본문 형식을 JSON으로 정한다.
        status = 200  # 요청을 성공으로 시작하고 오류가 생기는 분기에서 상태를 바꾼다.
        if environ["REQUEST_METHOD"] != "GET":  # 요청 메서드가 이 실습에서 지원하는 GET인지 검사한다.
            status, body = 405, '{"error":"method_not_allowed"}'  # 다른 메서드에는 405와 허용되지 않은 메서드라는 오류 본문을 돌려준다.
        elif path == "/metrics":  # Prometheus가 메트릭을 수집하는 경로인지 확인한다.
            content_type = "text/plain; version=0.0.4; charset=utf-8"  # 메트릭 응답의 본문을 Prometheus 텍스트 포맷 0.0.4로 표시한다.
            body = metrics.render()  # 지금까지의 누적값을 읽어 응답 본문으로 사용한다.
        elif path == "/healthz":  # 서버가 응답할 수 있는지 확인하는 상태 점검 경로를 처리한다.
            body = '{"ok":true}'  # 상태 점검 요청에는 간단한 성공 표시를 돌려준다.
        elif path == "/checkout":  # 서비스 수준 지표에 집계할 결제 요청을 처리한다.
            started = time.time_ns()  # 트레이스 시간축에 사용할 요청 시작 시각을 유닉스 기준 나노초로 기록한다.
            measured = time.perf_counter()  # 처리 시간은 정밀한 경과 시간 측정용 시계로 따로 재기 시작한다.
            trace_id = secrets.token_hex(16)  # 로그, 응답, 두 span을 한 요청으로 묶을 32자리 16진수 trace ID를 만든다.
            failed = parse_qs(environ.get("QUERY_STRING", "")).get("fail") == ["1"]  # 쿼리에서 fail 값 목록이 정확히 ["1"]이면 모의 결제 실패를 발생시킨다.
            payment_start = time.time_ns()  # 결제 승인 구간의 시작 시각을 기록한다.
            time.sleep(0.12 if failed else 0.012)  # 정상 결제는 12ms, 실패 결제는 120ms를 기다려 지연 차이를 재현한다.
            payment_end = time.time_ns()  # 결제 승인 구간의 종료 시각을 기록한다.
            status = 503 if failed else 200  # 모의 실패에는 503, 정상 결제에는 200 상태 코드를 선택한다.
            ended = time.time_ns()  # 트레이스에서 결제 요청 구간의 끝으로 사용할 시각을 기록한다.
            duration = time.perf_counter() - measured  # 측정 시작값을 빼서 메트릭과 로그에 쓸 처리 시간을 초 단위로 구한다.
            event = {  # 나중에 Loki에서 검색할 수 있도록 요청당 한 건의 로그를 구성한다.
                "timestamp": datetime.now(timezone.utc).isoformat(),  # 시간대가 명시된 UTC 시각을 ISO 형식으로 기록한다.
                "service": SERVICE, "level": "error" if failed else "info",  # 서비스명을 남기고 실패는 error, 성공은 info 수준으로 구분한다.
                "route": path, "status": status, "duration_ms": round(duration * 1000, 2),  # 경로·응답 코드와 함께 처리 시간을 밀리초로 변환해 소수 둘째 자리까지 남긴다.
                "trace_id": trace_id,  # 이 로그에서 같은 결제 요청의 트레이스로 이동할 식별자를 남긴다.
            }  # 정상과 실패 요청에 공통으로 필요한 로그 필드를 모두 담았다.
            if failed:  # 결제가 실패한 경우에는 오류 원인도 추가한다.
                event["error"] = "payment_timeout"  # 로그와 실패 span에서 같은 원인을 찾도록 payment_timeout을 남긴다.
            metrics.observe(status, duration)  # 이번 요청의 상태와 처리 시간으로 카운터와 히스토그램을 갱신한다.
            log(json.dumps(event))  # 이벤트를 JSON 한 줄로 만들어 지정된 로그 출력 함수로 전달한다.
            export(trace_payload(trace_id, started, payment_start, payment_end, ended, status))  # 요청 시각과 결과를 담은 부모·자식 span을 만들어 전송 함수에 전달한다.
            body = json.dumps({"status": status, "trace_id": trace_id})  # 호출자가 트레이스를 찾아볼 수 있도록 상태와 trace ID를 응답에 담는다.
        else:  # 요청 경로가 앞의 어느 경로에도 해당하지 않는 경우를 처리한다.
            status, body = 404, '{"error":"not_found"}'  # 등록되지 않은 경로에는 404 상태와 오류 본문을 돌려준다.

        data = body.encode()  # WSGI 규약에 따라 응답 문자열을 UTF-8 바이트로 변환한다.
        start_response(f"{status} {HTTPStatus(status).phrase}", [  # 숫자 코드와 표준 문구를 합쳐 서버에 HTTP 응답 상태를 전달한다.
            ("Content-Type", content_type), ("Content-Length", str(len(data))),  # 본문의 형식과 인코딩 후 실제 바이트 수를 응답 헤더에 넣는다.
        ])  # 상태와 헤더 목록을 넘겨 응답 전송을 시작할 준비를 마친다.
        return [data]  # WSGI 서버가 순회하며 보낼 수 있도록 바이트 본문을 목록에 담아 반환한다.

    return application  # 서버가 각 요청에서 사용할 WSGI 앱 함수를 돌려준다.


class QuietRequestHandler(WSGIRequestHandler):  # 서버의 기본 접근 로그 출력을 조정할 요청 처리기를 정의한다.
    def log_request(self, code="-", size="-"):  # 서버가 요청 처리를 마쳤을 때 호출하는 접근 로그 메서드를 재정의한다.
        pass  # 결제 로그는 이미 앱에서 남기므로 기본 접근 로그와 반복되는 수집 로그를 생략한다.


def main():  # 로그와 트레이스 출력을 연결하고 HTTP 서버를 실행하는 진입 함수다.
    logger = logging.getLogger("checkout")  # 결제 서비스 이름으로 로거를 가져온다.
    logger.setLevel(logging.INFO)  # 보통 수준의 결제 이벤트도 기록하도록 최저 로그 수준을 INFO로 둔다.
    logger.addHandler(logging.StreamHandler(sys.stdout))  # JSON 로그를 컨테이너의 표준 출력으로 보낸다.
    log_path = os.getenv("LOG_FILE")  # 로그를 파일에도 쓸지 결정할 경로를 환경 변수에서 읽는다.
    if log_path:  # 파일 경로를 설정한 경우에만 파일 출력을 추가한다.
        logger.addHandler(RotatingFileHandler(log_path, maxBytes=5_000_000, backupCount=2))  # 로그가 500만 바이트에 이르면 파일을 교체하고 이전 파일은 최대 두 개 보관한다.
    export = start_trace_exporter(os.getenv("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"))  # 환경 변수에 지정한 OTLP 주소로 보낼 트레이스 접수 함수를 준비한다.
    application = create_app(logger.info, export)  # 앱에서 로그 기록과 트레이스 전송에 사용할 실제 함수를 연결한다.
    with make_server("0.0.0.0", int(os.getenv("PORT", "8000")), application,  # 모든 네트워크 인터페이스에서 PORT로 수신하고, 설정이 없으면 8000을 사용한다.
                     handler_class=QuietRequestHandler) as server:  # 기본 접근 로그를 생략할 처리기를 지정하고 서버 자원을 with 블록으로 관리한다.
        server.serve_forever()  # 서버를 종료할 때까지 접속을 기다리며 요청을 처리한다.


if __name__ == "__main__":  # 이 파일을 프로그램으로 직접 실행했는지 확인한다.
    main()  # 직접 실행한 경우 서버 초기화와 요청 처리를 시작한다.
