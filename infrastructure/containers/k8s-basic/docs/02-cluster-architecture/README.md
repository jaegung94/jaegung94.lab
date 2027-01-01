# Kubernetes 핵심 컴포넌트

이 디렉터리는 Kubernetes control plane과 node agent를 구성하는 핵심 컴포넌트를 설명합니다. 클러스터가 요청을 받고, 상태를 저장하고, 스케줄링하고, 워크로드를 실행하는 전체 흐름을 이해하는 데 필요한 기본 문서입니다.

## 빠른 선택 기준

| 알고 싶은 내용 | 읽을 문서 | 설명 |
|----------------|-----------|------|
| 클러스터 전체 제어 구조 | [control-plane.md](control-plane.md) | API Server, etcd, Scheduler, Controller Manager의 역할 관계 |
| Kubernetes API 요청 입구 | [apiserver.md](apiserver.md) | 인증, 인가, admission, etcd 저장 전 요청 처리 |
| 클러스터 상태 저장소 | [etcd.md](etcd.md) | 모든 오브젝트 상태 저장, 백업, quorum 중요성 |
| Pod 배치 결정 | [scheduler.md](scheduler.md) | Pending Pod를 적절한 Node에 할당하는 과정 |
| 상태 조정 루프 | [controller-manager.md](controller-manager.md) | Deployment, Node, Job 등 컨트롤러의 reconcile 동작 |
| Node의 Pod 실행 담당 | [kubelet.md](kubelet.md) | PodSpec을 받아 컨테이너 런타임과 연동 |
| Service 트래픽 전달 | [kube-proxy.md](kube-proxy.md) | ClusterIP, NodePort, LoadBalancer 트래픽 경로 구성 |

## 문서 순서

1. [control-plane.md](control-plane.md) - Kubernetes 제어 평면의 전체 그림
2. [apiserver.md](apiserver.md) - API 요청 처리와 클러스터 진입점
3. [etcd.md](etcd.md) - 상태 저장소와 백업/복구 관점
4. [scheduler.md](scheduler.md) - Pod 스케줄링 기본 원리
5. [controller-manager.md](controller-manager.md) - 컨트롤러 기반 상태 수렴
6. [kubelet.md](kubelet.md) - Node 단위 Pod 실행과 상태 보고
7. [kube-proxy.md](kube-proxy.md) - Service 네트워킹 구현 방식

## 운영 기준 결론

- control plane 장애 분석은 API Server, etcd, Scheduler, Controller Manager 순서로 분리해 봅니다.
- etcd는 백업, quorum, 디스크 지연이 운영 안정성의 핵심입니다.
- kubelet 문제는 Node 상태, 컨테이너 런타임, CNI, 이미지 pull 문제를 함께 확인합니다.
- kube-proxy 문제는 Service, EndpointSlice, iptables/IPVS 규칙, CNI 상태를 같이 확인합니다.
