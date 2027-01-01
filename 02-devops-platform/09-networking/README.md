[← DevOps & Platform](../README.md) · [Lab](../../README.md)

# 서비스 네트워크와 트래픽 전환

서비스 이름이 잘 풀리고 Pod도 모두 Running인데 요청은 시간 초과로 끝난다. 이때 이름 조회 결과와 실제 연결 목적지를 나란히 적어 보면 두 관찰 사이에 빠진 단계가 보인다. 이름 조회로 얻은 가상 IP로 요청을 보냈을 때 어느 Pod의 어느 포트가 그 요청을 받아야 할까?

Kubernetes의 `v1` ClusterIP Service와 `discovery.k8s.io/v1` EndpointSlice를 기준으로 한다. 선택자가 있는 일반 Service를 가정하며 헤드리스 서비스, 외부 Ingress와 서비스 메시의 별도 라우팅은 제외한다.

## 이름에서 프로세스까지

예를 들어 [같은 네임스페이스의 호출자](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)가 `catalog`라는 이름으로 TCP 80번 포트에 연결하고 서버는 8080번 포트에서 기다린다고 하자. [Service](https://kubernetes.io/docs/concepts/services-networking/service/)의 `port`는 80, `targetPort`는 8080이다. 서비스 이름은 클러스터 DNS에서 가상 IP로 해석된다. 서비스 프록시나 이를 대체하는 네트워크 구현은 전달 규칙을 이용해 해당 연결을 실제 엔드포인트로 보낸다.

컨트롤러는 Service의 선택자와 일치하는 Pod를 찾아 [EndpointSlice](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)에 주소, 포트와 상태를 반영한다. 엔드포인트가 많아지면 여러 조각에 나뉠 수 있다. 한 조각만 열어 보고 대상이 누락됐다고 판단하지 않도록 서비스 이름 레이블로 모든 조각을 모아 비교한다.

## 같은 오류를 세 가지 증거로 나누기

| 이미 확보한 관찰 결과 | 다음 확인 지점 |
| --- | --- |
| 서비스 이름은 풀리지만 대상 주소가 없다 | 네임스페이스, 선택자와 Pod 레이블의 일치 여부 |
| 대상은 있지만 준비된 주소가 없다 | 준비 검사 실패 원인과 종료 중인 Pod 수 |
| 특정 호출자에서만 연결이 실패한다 | 호출자와 대상에 적용되는 정책, 실제 포트와 수신 주소 |

[NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/)를 지원하는 플러그인을 사용한다면 출발 Pod의 송신과 도착 Pod의 수신을 각각 살핀다. 특정 방향으로 격리된 Pod에는 그 방향에 해당하는 허용 규칙이 필요하다. [공식 진단 순서](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)처럼 DNS, Service 정의, 대상 주소, 실제 프로세스를 분리하면 어디까지 정상인지 기록하기 쉽다.

## 전환 직후에만 끊긴다면

새 Pod가 준비돼도 기존의 긴 TCP 연결이 그쪽으로 즉시 옮겨가지는 않는다. 기본 설정에서 종료 중인 엔드포인트는 보통 `ready=false`로 표시된다. 모든 후보가 종료 중이면 프록시가 아직 요청을 처리할 수 있는 대상으로 트래픽을 보낼 수도 있다.

따라서 종료 시각, 새 연결 유입이 줄어든 시각, 마지막 응답 완료 시각을 비교한다. 종료 유예 시간이 짧으면 처리 중인 요청이 끊기고, 길면 교체 중 자원 점유가 늘어난다. 새 대상이 준비되지 않는다면 교체를 멈추고 정상 버전의 대상 수와 실제 연결 성공률부터 복구한다.

[다음 · 관측 데이터와 장애 진단](../10-observability/README.md)
