"""Check the lab's signal correlation and SLI boundaries without a container runtime."""  # 컨테이너 없이 로그와 트레이스의 연결, 결제 지표에 포함되는 요청 범위를 확인하는 테스트입니다.

import json  # 결제 응답과 로그, 전송 본문의 JSON을 파이썬 값으로 읽을 때 사용합니다.
import queue  # 전송 스레드가 만든 HTTP 요청을 테스트로 안전하게 넘겨받을 때 사용합니다.
import unittest  # 테스트를 정의하고 실제 값과 기대값을 비교하는 표준 라이브러리입니다.
from io import BytesIO  # 메모리에 있는 바이트열을 파일처럼 읽을 수 있는 가짜 HTTP 응답으로 만듭니다.
from unittest.mock import patch  # 테스트 동안 네트워크 호출을 직접 만든 함수로 교체하는 도구입니다.
from urllib.parse import urlsplit  # 요청 주소에서 경로와 쿼리 문자열을 따로 꺼낼 때 사용합니다.
from wsgiref.util import setup_testing_defaults  # 모의 요청에 파이썬 웹 서버 호출 규약인 WSGI의 기본 환경값을 채웁니다.
from wsgiref.validate import validator  # 앱의 요청 처리와 응답 반환이 WSGI 규약에 맞는지도 검사할 때 사용합니다.

from server import create_app, start_trace_exporter  # 실제 데모에서 쓰는 결제 앱 생성 함수와 트레이스 전송 함수를 불러옵니다.


class CheckoutTest(unittest.TestCase):  # 결제 서비스의 관측 데이터를 검사할 테스트들을 한 클래스에 모읍니다.
    def setUp(self):  # 각각의 테스트가 시작되기 전에 독립적인 앱과 기록 공간을 준비합니다.
        self.logs = []  # 결제 앱이 남긴 JSON 로그를 순서대로 보관할 목록입니다.
        self.traces = []  # 결제 앱이 만들어 낸 트레이스 데이터를 보관할 목록입니다.
        self.app = validator(create_app(self.logs.append, self.traces.append))  # 생성한 앱이 로그와 트레이스를 두 목록에 추가하게 하고 WSGI 검사를 적용합니다.

    def get(self, url):  # 네트워크 연결 없이 GET 요청을 실행해 상태 코드와 응답 본문을 돌려주는 도우미입니다.
        target = urlsplit(url)  # 예를 들어 /checkout?fail=1을 경로 /checkout과 쿼리 fail=1로 나눕니다.
        environ = {"SCRIPT_NAME": "", "PATH_INFO": target.path, "QUERY_STRING": target.query}  # 앱이 루트에 설치된 상황을 만들고 요청 경로와 쿼리를 WSGI 환경에 넣습니다.
        setup_testing_defaults(environ)  # GET 메서드와 입력 스트림 등 나머지 기본 요청 정보를 채웁니다.
        result = []  # 앱이 응답을 시작할 때 넘겨주는 상태 문자열을 보관할 곳입니다.
        response = self.app(environ, lambda status, headers: result.append(status))  # 앱을 직접 호출하고 응답 콜백에서 상태 문자열을 저장합니다.
        try:  # 응답 조각을 모아 본문을 읽는 동안 자원을 안전하게 정리할 수 있도록 합니다.
            return int(result[0][:3]), b"".join(response).decode()  # 상태 문자열의 앞 세 자리를 숫자로 바꾸고 응답 바이트를 합쳐 문자열과 함께 반환합니다.
        finally:  # 본문을 읽다가 예외가 생겨도 응답 정리는 수행합니다.
            response.close()  # WSGI 응답을 닫아 요청 처리가 끝났음을 알립니다.

    def test_checkout_correlation_and_sli(self):  # 같은 결제 요청이 로그와 트레이스로 연결되는지, 지표에는 어떤 요청이 집계되는지 검사합니다.
        self.assertEqual(self.get("/healthz")[0], 200)  # 상태 확인 요청을 보내 200을 받고, 이후 결제 건수에서 제외되는지도 확인할 준비를 합니다.
        self.assertEqual(self.get("/missing")[0], 404)  # 존재하지 않는 경로가 404를 반환하는지 확인합니다. 이 요청도 결제 건수에서 제외됩니다.
        for target, expected in (("/checkout", 200), ("/checkout?fail=1", 503)):  # 정상 결제와 강제 실패 결제에 각각 기대하는 상태 코드를 짝지어 순서대로 검사합니다.
            status, body = self.get(target)  # 현재 경로로 요청을 보내 실제 상태 코드와 본문을 받습니다.
            trace_id = json.loads(body)["trace_id"]  # 응답 JSON에서 이 결제 요청을 추적할 고유 식별자를 꺼냅니다.
            self.assertRegex(trace_id, "^[a-f0-9]{32}$")  # 트레이스 ID가 소문자 16진수 32자리인지 확인합니다.
            self.assertEqual(status, expected)  # 요청 결과가 정상 결제의 200 또는 실패 결제의 503과 일치하는지 확인합니다.
            event = json.loads(self.logs[-1])  # 가장 최근에 쌓인 로그 한 줄을 JSON으로 해석합니다.
            self.assertEqual(event["trace_id"], trace_id)  # 응답과 로그의 ID가 같아서 해당 요청의 로그를 찾을 수 있는지 확인합니다.
            self.assertEqual(event["status"], status)  # 로그에 기록된 상태 코드가 실제 HTTP 응답과 일치하는지 확인합니다.
            resource = self.traces[-1]["resourceSpans"][0]  # 방금 생성한 트레이스에서 같은 리소스에 속한 스팬 묶음을 꺼냅니다.
            self.assertEqual(resource["resource"]["attributes"][0]["value"]["stringValue"],  # 트레이스의 리소스 속성에서 서비스를 나타내는 문자열 값을 읽습니다.
                             event["service"])  # 그 값과 로그의 서비스 이름을 비교해 두 기록이 같은 서비스에서 나왔는지 확인합니다.
            root, child = resource["scopeSpans"][0]["spans"]  # 요청 전체를 나타내는 부모 스팬과 그 안의 결제 작업을 나타내는 자식 스팬을 꺼냅니다.
            self.assertEqual(root["traceId"], trace_id)  # 부모 스팬이 결제 응답의 트레이스 ID를 사용하는지 확인합니다.
            self.assertEqual(child["traceId"], trace_id)  # 자식 스팬도 같은 ID를 사용해 한 요청의 작업으로 조회되는지 확인합니다.
            self.assertEqual(child["parentSpanId"], root["spanId"])  # 자식 스팬이 부모의 스팬 ID를 가리키는지 확인해 두 작업의 계층 관계를 검증합니다.
            self.assertLessEqual(int(root["startTimeUnixNano"]), int(child["startTimeUnixNano"]))  # 나노초 시각을 숫자로 비교해 부모 작업이 자식과 동시에 또는 먼저 시작했는지 봅니다.
            self.assertLessEqual(int(child["endTimeUnixNano"]), int(root["endTimeUnixNano"]))  # 자식 작업이 부모와 동시에 또는 먼저 끝나 부모 작업 시간 안에 들어오는지 봅니다.
        self.assertEqual(event["level"], "error")  # 반복문의 마지막 요청인 실패 건이 오류 수준으로 기록됐는지 확인합니다.
        self.assertEqual(child["status"], {"code": 2, "message": event["error"]})  # 결제 스팬의 오류 코드가 2이고 오류 메시지가 로그에 남긴 사유와 같은지 확인합니다.
        status, metrics = self.get("/metrics")  # Prometheus가 읽는 /metrics를 호출해 응답 코드와 메트릭 본문을 받습니다.
        self.assertEqual(status, 200)  # 수집기가 메트릭을 정상적으로 가져갈 수 있도록 상태 코드가 200인지 봅니다.
        for status_class in ("2xx", "5xx"):  # 성공 응답 그룹인 2xx와 서버 오류 그룹인 5xx를 하나씩 검사합니다.
            self.assertIn(f'demo_http_requests_total{{service="checkout",status_class="{status_class}"}} 1\n',  # 해당 응답 그룹의 결제 카운터가 정확히 1건인 메트릭 한 줄을 기대합니다.
                          metrics)  # 방금 받은 메트릭 본문에 그 줄이 있는지 확인합니다.
        self.assertIn('demo_http_request_duration_seconds_count{service="checkout"} 2\n', metrics)  # 지연 시간 관측 횟수가 두 결제 요청과 일치하는지 확인합니다.
        self.assertIn('demo_http_request_duration_seconds_bucket{service="checkout",le="+Inf"} 2\n',  # 모든 지연 값을 포함하는 +Inf 버킷에도 두 건이 집계돼야 합니다.
                      metrics)  # 메트릭 응답에서 해당 버킷과 누적 건수를 함께 확인합니다.
        self.assertEqual(len(self.logs), 2)  # 결제 두 건에 해당하는 로그만 남아 상태 확인과 404 요청은 제외됐는지 봅니다.
        self.assertEqual(len(self.traces), 2)  # 트레이스도 두 개만 만들어졌는지 확인해 측정 대상이 결제 요청으로 한정되는지 봅니다.

    def test_exporter_encodes_http_request(self):  # 전송기가 트레이스를 수집기로 보낼 HTTP 요청을 올바르게 만드는지 검사합니다.
        requests = queue.Queue()  # 백그라운드 전송기와 테스트가 요청 객체를 주고받을 스레드 안전 큐를 만듭니다.

        def capture(request, timeout):  # urlopen과 같은 인자를 받아 네트워크 전송을 대신하는 함수를 정의합니다.
            requests.put(request)  # 전송기가 만든 요청 객체를 큐에 넣어 나중에 헤더와 본문을 검사합니다.
            return BytesIO(b"{}")  # 빈 JSON 객체가 든 메모리 응답을 돌려주어 전송기가 실제 응답처럼 읽도록 합니다.

        self.get("/checkout")  # 정상 결제 한 건을 실행해 실제 앱 구조를 따르는 트레이스를 만듭니다.
        endpoint = "http://tempo:4318/v1/traces"  # OTLP 트레이스를 받을 Tempo의 HTTP 주소를 기대값으로 지정합니다.
        with patch("server.urlopen", capture):  # 이 블록에서만 서버 모듈의 urlopen을 요청을 기록하는 함수로 바꿉니다.
            start_trace_exporter(endpoint)(self.traces[0])  # 주소로 전송기를 시작한 뒤, 반환된 전송 함수에 첫 트레이스를 넘깁니다.
            request = requests.get(timeout=1)  # 백그라운드에서 만들어진 요청을 최대 1초 기다렸다가 검사할 수 있도록 꺼냅니다.
        self.assertEqual(request.get_full_url(), endpoint)  # 전송 대상으로 지정한 수집기 주소와 실제 요청 주소가 같은지 확인합니다.
        self.assertEqual(request.get_method(), "POST")  # 트레이스를 본문에 담아 보내는 HTTP 메서드가 POST인지 확인합니다.
        self.assertEqual(request.get_header("Content-type"), "application/json")  # 수집기가 본문을 JSON으로 해석할 수 있는 요청 헤더가 설정됐는지 확인합니다.
        self.assertEqual(json.loads(request.data), self.traces[0])  # HTTP 본문에서 복원한 데이터가 결제 앱의 원래 트레이스와 같은지 확인합니다.


if __name__ == "__main__":  # 테스트 파일을 직접 실행한 경우에만 아래의 테스트 실행기를 시작합니다.
    unittest.main()  # 이 모듈의 테스트를 찾아 실행하고 성공 또는 실패 결과를 출력합니다.
