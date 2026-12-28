"""Write one JSON record per Alertmanager webhook to container stdout."""  # Alertmanager의 알림을 받아 컨테이너 로그에 한 건씩 남기는 로컬 웹훅 서버입니다.

import json  # 알림 본문의 JSON을 읽고 한 줄짜리 JSON으로 출력하는 데 사용합니다.
from http.server import BaseHTTPRequestHandler, HTTPServer  # HTTP 요청 처리기와 서버를 파이썬 표준 라이브러리에서 가져옵니다.


class Webhook(BaseHTTPRequestHandler):  # 알림 요청을 어떻게 읽고 응답할지 기본 HTTP 처리기를 확장해 정의합니다.
    def do_POST(self):  # Alertmanager가 POST로 알림을 보낼 때 서버가 호출하는 메서드입니다.
        if self.path != "/alerts":  # 이 실험의 알림 수신 주소인 /alerts로 들어온 요청인지 확인합니다.
            self.send_error(404)  # 다른 경로라면 찾을 수 없는 주소라는 뜻으로 HTTP 404를 보냅니다.
            return  # 잘못된 경로의 요청은 본문을 읽기 전에 처리를 끝냅니다.
        try:  # 본문 길이와 JSON 형식을 해석할 때 생길 수 있는 오류를 처리합니다.
            length = int(self.headers.get("Content-Length", 0))  # 헤더의 바이트 수를 정수로 바꿉니다. 헤더가 없으면 길이를 0으로 봅니다.
            if length <= 0 or length > 1024 * 1024:  # 비어 있거나 1 MiB를 초과하는 본문은 이 수신기에서 받지 않습니다.
                self.send_error(413)  # 허용한 크기 범위를 벗어난 요청에 HTTP 413을 보냅니다.
                return  # 거부한 본문을 메모리로 읽지 않고 처리를 끝냅니다.
            payload = json.loads(self.rfile.read(length))  # 헤더에 적힌 바이트 수만큼 읽고 JSON 알림으로 해석합니다.
        except (ValueError, UnicodeDecodeError):  # 길이가 숫자가 아니거나 본문의 JSON 또는 문자 인코딩이 잘못된 경우입니다.
            self.send_error(400)  # 요청 형식에 문제가 있음을 알리는 HTTP 400을 보냅니다.
            return  # 해석에 실패한 알림은 로그에 기록하지 않고 처리를 끝냅니다.
        print(json.dumps(payload, ensure_ascii=False), flush=True)  # 한글을 그대로 보존한 JSON 한 줄을 즉시 출력해 알림 발생과 해제를 로그에서 확인하게 합니다.
        self.send_response(204)  # 알림을 받았고 돌려줄 본문은 없다는 뜻으로 HTTP 204를 보냅니다.
        self.end_headers()  # 응답 헤더의 끝을 전송해 Alertmanager가 응답을 읽을 수 있도록 합니다.

    def log_request(self, *args):  # 기본 서버가 매 요청마다 남기는 접근 로그의 출력을 재정의합니다.
        pass  # 아무 작업도 하지 않아 알림 JSON 사이에 기본 접근 로그가 끼지 않게 합니다.


if __name__ == "__main__":  # 모듈을 가져올 때는 서버를 띄우지 않고 직접 실행할 때만 시작합니다.
    HTTPServer(("0.0.0.0", 8080), Webhook).serve_forever()  # 컨테이너의 모든 IPv4 인터페이스에서 8080 포트로 알림을 계속 받습니다.
