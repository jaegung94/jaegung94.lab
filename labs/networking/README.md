[jaegung94.lab](../../README.md) / [Infrastructure](../infrastructure/README.md)

# 네트워크와 서버

## 요청 처리

| 구성 요소 | 실습 |
| --- | --- |
| [NGINX](nginx-practice/README.md) | [리버스 프록시의 요청 경로 변환](nginx-practice/docs/03-proxy-routing/10_proxy.md) |
| [HAProxy](haproxy-practice/README.md) | [백엔드 상태 검사와 트래픽 제외 조건 설정](haproxy-practice/docs/04-load-balancing/09_health_checks.md) |
| [Tomcat](tomcat-practice/README.md) | [커넥터의 동시 연결 수와 대기열 설정](tomcat-practice/docs/02-architecture-runtime/08_connector.md) |

## 클러스터 내부 통신

- **[Cilium](cilium-practice/README.md)** · [Hubble로 차단된 트래픽 확인](cilium-practice/docs/05-observability/hubble-guide.md)
- **[Istio](istio-practice/README.md)** · [두 버전 사이의 트래픽 비율 조정](istio-practice/docs/03-traffic-management/virtualservice-guide.md)

[NGINX와 Istio 비교](istio-practice/docs/01-foundations/nginx-vs-istio.md)에서 외부 요청과 서비스 간 요청에 라우팅 규칙을 적용하는 위치를 비교합니다.
