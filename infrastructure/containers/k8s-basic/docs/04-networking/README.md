# Kubernetes 네트워킹

이 디렉터리는 Pod 간 통신, Service 트래픽 전달, DNS, NetworkPolicy, CNI, eBPF, Service Mesh를 다룹니다. 네트워크 장애를 진단하거나 클러스터 네트워크 모델을 설계할 때의 기준 문서입니다.

## 빠른 선택 기준

| 목적 | 읽을 문서 | 설명 |
|------|-----------|------|
| Pod 간 통신 원리 이해 | [pod-to-pod.md](pod-to-pod.md) | 같은 노드/다른 노드 Pod 통신, CNI, 오버레이, VPC CNI |
| CNI와 Service proxy 개념 | [cni-service-proxy.md](cni-service-proxy.md) | CNI 역할과 kube-proxy 기반 Service 전달 |
| DNS 장애 분석 | [coredns.md](coredns.md) | CoreDNS, ndots, DNS 이름 규칙, HPA 운영 |
| IPVS 기반 Service 운영 | [ipvs.md](ipvs.md) | kube-proxy IPVS 모드와 커널 모듈 설정 |
| 네트워크 접근 제어 | [network-policy.md](network-policy.md) | default deny, namespace 간 허용, egress 제어 |
| eBPF/Cilium 운영 | [ebpf-cilium.md](ebpf-cilium.md) | Cilium, Hubble, L7 정책, WireGuard 암호화 |
| Service Mesh 통신 보안 | [service-mesh.md](service-mesh.md) | sidecar proxy, mTLS, traffic policy, observability |

## 문서 순서

1. [pod-to-pod.md](pod-to-pod.md) - Kubernetes 네트워킹 3원칙과 Pod 간 패킷 흐름
2. [cni-service-proxy.md](cni-service-proxy.md) - CNI와 Service proxy의 역할 분리
3. [coredns.md](coredns.md) - 클러스터 DNS와 CoreDNS 운영
4. [ipvs.md](ipvs.md) - kube-proxy IPVS 모드 설정과 점검
5. [network-policy.md](network-policy.md) - NetworkPolicy 기반 트래픽 제한
6. [ebpf-cilium.md](ebpf-cilium.md) - Cilium 기반 eBPF 네트워킹과 관찰
7. [service-mesh.md](service-mesh.md) - Service Mesh 기반 L7 통신 제어

## 운영 기준 결론

- 통신 장애는 Pod IP, Service, EndpointSlice, NetworkPolicy, CNI 로그, DNS 순서로 좁혀갑니다.
- NetworkPolicy는 CNI가 지원해야 실제로 적용됩니다.
- CoreDNS 문제는 애플리케이션 장애처럼 보일 수 있으므로 DNS latency와 error를 별도로 모니터링합니다.
- eBPF/Cilium은 정책과 관찰 가능성이 강하지만 커널 버전, kube-proxy 대체 모드, Hubble 구성을 함께 검토해야 합니다.
