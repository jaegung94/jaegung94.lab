[← Fundamentals](../README.md)

# 네트워크와 HTTP

주문 요청을 보낸 지 3초 만에 앱에 시간 초과 메시지가 떴습니다. 서버 로그에는 3.2초 뒤 주문을 저장했다고 적혀 있습니다. 두 기록은 동시에 참일 수 있습니다. 클라이언트의 타이머는 자신이 응답을 기다릴 시간을 정할 뿐, 서버가 진행 중인 데이터베이스 작업까지 취소해 주지는 않기 때문입니다.

## 요청이 도착하기 전

처음 방문한 사이트에 새 연결을 열어 HTTPS로 주문하는 상황을 따라가 봅시다. 여기서는 TCP를 사용하는 HTTP/1.1 또는 HTTP/2를 가정합니다.

| 단계 | 하는 일 | 이 단계에서 멈췄다면 |
| --- | --- | --- |
| DNS | 호스트 이름에 대응하는 주소를 찾습니다. | 앱이 실행되는 환경에서 이름이 해석되는지 봅니다. |
| TCP | 대상 IP와 포트로 연결을 맺습니다. | 목적지 포트가 열려 있는지, 경로가 맞는지 봅니다. |
| TLS | 인증서로 서버 신원을 확인하고 암호화 통신을 준비합니다. | 인증서의 호스트 이름, 유효 기간, 신뢰 체인을 확인합니다. |
| HTTP | 메서드, 경로, 헤더와 본문을 보내고 응답을 받습니다. | 프록시와 앱 중 어디에서 응답을 만들었는지 찾습니다. |

DNS 결과를 캐시하거나 기존 연결을 재사용하면 매번 모든 단계를 새로 거치지는 않습니다. 첫 요청만 유독 느릴 때 연결을 재사용한 요청과 나눠 보는 이유입니다.

## 시간 기록을 읽는 방법

새 연결에서 관찰한 누적 시간이 다음과 같다고 가정합니다.

```text
시작     DNS 완료     TCP 연결     TLS 완료                   첫 응답 바이트
 0ms       8ms         28ms         62ms                         862ms
```

TLS 협상에는 앞 단계가 끝난 뒤 약 34ms가 걸렸습니다. 가장 긴 구간은 TLS 완료부터 응답이 오기까지의 800ms입니다. 여기에는 요청 전송, 프록시 대기, 앱 처리와 응답 전송이 섞입니다. 이 숫자 하나로 데이터베이스가 느리다고 결론 내리기는 이릅니다. 같은 요청의 서버 기록과 대조해 봅니다.

## 응답이 없을 때와 504를 받았을 때

클라이언트에서 시간이 다 되면 HTTP 상태 코드 자체가 없을 수 있습니다. 반면 504를 받았다면 중간 게이트웨이가 응답을 보낸 겁니다. 게이트웨이가 뒤쪽 서버의 응답을 제때 받지 못했다는 뜻이므로 주문 저장 여부는 여전히 확인해야 합니다.

조회 요청은 다시 보내 결과를 읽을 수 있습니다. 주문 생성 요청은 같은 의도로 두 번 실행되면 재고도 두 번 줄 수 있습니다. 이 차이가 [재시도 설계](../06-distributed-systems/README.md)의 출발점입니다.

**심화 읽기** · [Proxy](advanced/proxy-deep-dive.md) · [TCP](advanced/tcp-deep-dive.md) · [TCP 내부 동작 & 커널 네트워크 튜닝](advanced/tcp-internals.md)

<details>
<summary>관련 주제 더 읽기</summary>

- [네트워크 심화 (Advanced Networking)](concepts/advanced-networking.md)
- [CDN (Content Delivery Network)](concepts/cdn.md)
- [HTTP / HTTPS](concepts/http-https.md)
- [iptables & NAT](concepts/iptables-nat.md)
- [OSI 7계층 & TCP/IP](concepts/osi-tcpip.md)
- [VPN (Virtual Private Network)](concepts/vpn.md)

</details>

[DNS](concepts/dns.md) · [소켓과 포트](concepts/socket-port.md) · [로드 밸런싱](concepts/load-balancing.md) · [다음 글 · 서버 안에서 기다리는 시간](../03-linux/README.md)
