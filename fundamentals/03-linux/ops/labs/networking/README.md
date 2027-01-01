# 네트워크 실습

| 파일 | 설명 | 실행 / 정리 |
|---|---|---|
| [tcpdump-http.md](tcpdump-http.md) | 로컬 HTTP 서버에 요청을 보내며 loopback TCP handshake와 HTTP 흐름을 캡처한다 | 문서의 3개 터미널 절차를 따른다. HTTP 서버와 tcpdump를 `Ctrl+C`로 종료한다 |
| [iptables-drop-test.sh](iptables-drop-test.sh) | 실제 명령을 실행하지 않고 8080/TCP DROP 규칙 추가·테스트·삭제 명령을 출력한다 | `bash iptables-drop-test.sh`로 내용을 확인한 뒤 격리된 VM에서 한 줄씩 실행한다 |

> **주의:** `iptables-drop-test.sh`가 출력하는 규칙은 실제 연결을 끊을 수 있다. SSH 포트나 공유 환경의 방화벽 규칙에는 적용하지 않는다.
