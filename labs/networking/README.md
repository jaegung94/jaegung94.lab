[jaegung94.lab](../../README.md) / [주제별 서가](../../README.md#주제별-서가)

# 네트워크와 서버

브라우저에서 보낸 요청이 애플리케이션까지 가는 길을 따라가 보세요. 프록시 설정, 서버 상태 검사, 클러스터 내부 통신 순으로 정리했습니다.

| 실습 안내서 | 궁금한 내용부터 읽기 |
| --- | --- |
| **[NGINX](nginx-practice/README.md)** | [요청 경로가 프록시를 지나면서 어떻게 바뀔까?](nginx-practice/docs/03-proxy-routing/10_proxy.md) |
| **[HAProxy](haproxy-practice/README.md)** | [응답이 없는 서버를 어떻게 감지할까?](haproxy-practice/docs/04-load-balancing/09_health_checks.md) |
| **[Apache Tomcat](tomcat-practice/README.md)** | [동시에 받을 수 있는 연결 수는 어디서 정할까?](tomcat-practice/docs/02-architecture-runtime/08_connector.md) |
| **[Cilium](cilium-practice/README.md)** | [Hubble로 차단된 Pod 통신을 어떻게 찾을까?](cilium-practice/docs/05-observability/hubble-guide.md) |
| **[Istio](istio-practice/README.md)** | [새 버전에 요청 일부만 보내려면?](istio-practice/docs/03-traffic-management/virtualservice-guide.md) |

## 이어서 해 볼 실험

[NGINX의 리버스 프록시](nginx-practice/docs/03-proxy-routing/10_proxy.md)를 읽고 [NGINX와 Istio 비교](istio-practice/docs/01-foundations/nginx-vs-istio.md)에서 라우팅 규칙을 어디에 두는지 비교해 보세요.

<details>
<summary>문서 목차와 실습 파일 모아 보기</summary>

**NGINX** · [문서](nginx-practice/docs/README.md) · [실습 파일](nginx-practice/ops/README.md) · [원본 가이드](nginx-practice/assistant-guide.md)<br>
Nginx 설치, 리버스 프록시와 라우팅

**HAProxy** · [문서](haproxy-practice/docs/README.md) · [실습 파일](haproxy-practice/ops/README.md) · [원본 가이드](haproxy-practice/assistant-guide.md)<br>
로드 밸런싱, 상태 검사와 고가용성 구성

**Apache Tomcat** · [문서](tomcat-practice/docs/README.md) · [실습 파일](tomcat-practice/ops/README.md) · [원본 가이드](tomcat-practice/assistant-guide.md)<br>
Tomcat 커넥터, 세션과 애플리케이션 배포

**Cilium** · [문서](cilium-practice/docs/README.md) · [예제](cilium-practice/examples/) · [원본 가이드](cilium-practice/assistant-guide.md)<br>
EKS 네트워크와 eBPF, 정책 및 Hubble 관측

**Istio** · [문서](istio-practice/docs/README.md) · [실습 파일](istio-practice/ops/README.md) · [원본 가이드](istio-practice/assistant-guide.md)<br>
서비스 메시, 트래픽 제어 및 mTLS

</details>

[첫 실험 노트](../README.md) · [원본 커밋](../../SOURCES.md)
