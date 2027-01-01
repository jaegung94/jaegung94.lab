# Kubernetes 심화 주제

이 디렉터리는 기본 오브젝트와 컴포넌트를 넘어 운영 중 자주 마주치는 내부 동작, 고가용성, 보안, 네트워킹, 자동 확장, 관찰 가능성, 장애 복구 주제를 깊게 다룹니다.

## 빠른 선택 기준

| 주제 | 읽을 문서 | 설명 |
|------|-----------|------|
| API Server 요청 처리 | [apiserver-process.md](apiserver-process.md), [apiserver-authn-etcd.md](apiserver-authn-etcd.md), [admission-control.md](admission-control.md) | 요청 수신부터 인증/인가, admission, etcd 저장까지의 흐름 |
| etcd와 재해 복구 | [etcd-raft.md](etcd-raft.md), [etcd-backup.md](etcd-backup.md), [backup-disaster-recovery.md](backup-disaster-recovery.md) | Raft, snapshot, 복구 절차, 백업 전략 |
| 스케줄링 심화 | [scheduler-internals.md](scheduler-internals.md), [scheduling-advanced.md](scheduling-advanced.md), [node-affinity-taint.md](node-affinity-taint.md) | scheduler 내부 단계, affinity, taint, topology spread |
| 네트워크 심화 | [network-packet-flow.md](network-packet-flow.md), [dns-service-discovery.md](dns-service-discovery.md), [node-local-dns.md](node-local-dns.md), [eks-networking.md](eks-networking.md) | Pod/Service 패킷 흐름, DNS, EKS 네트워크 운영 |
| 런타임과 리소스 | [container-runtime.md](container-runtime.md), [containerd-kernel.md](containerd-kernel.md), [resource-management.md](resource-management.md), [oom-eviction.md](oom-eviction.md) | containerd, kernel 격리, requests/limits, OOM/Eviction |
| 배포와 종료 | [deployment-strategy.md](deployment-strategy.md), [graceful-shutdown.md](graceful-shutdown.md), [pod-lifecycle.md](pod-lifecycle.md), [statefulset-patterns.md](statefulset-patterns.md) | 무중단 배포, 종료 처리, StatefulSet 운영 패턴 |
| 자동 확장 | [hpa-keda-autoscaling.md](hpa-keda-autoscaling.md), [scheduled-scaling-cron.md](scheduled-scaling-cron.md) | HPA/VPA/KEDA, cron 기반 스케일링 |
| 보안과 멀티테넌시 | [rbac-advanced.md](rbac-advanced.md), [tls-pki.md](tls-pki.md), [runtime-security-falco.md](runtime-security-falco.md), [supply-chain-security.md](supply-chain-security.md), [multitenancy-isolation.md](multitenancy-isolation.md) | 권한, 인증서, 런타임 탐지, 공급망 보안, 격리 |
| 확장 개발 | [crd-webhook-development.md](crd-webhook-development.md), [controller-informer.md](controller-informer.md), [operator-pattern-go.md](operator-pattern-go.md), [garbage-collection-finalizer.md](garbage-collection-finalizer.md) | CRD, webhook, informer, controller, finalizer |
| 운영 도구와 관찰 | [observability.md](observability.md), [ebpf-observability.md](ebpf-observability.md), [efs-pod-observability.md](efs-pod-observability.md), [gitops-argocd.md](gitops-argocd.md), [gateway-api.md](gateway-api.md) | 모니터링, eBPF, EFS 추적, GitOps, Gateway API |

## 문서 목록

### API Server와 제어 루프

1. [apiserver-process.md](apiserver-process.md) - API Server가 요청을 처리하는 전체 단계
2. [apiserver-authn-etcd.md](apiserver-authn-etcd.md) - 인증/인가부터 etcd 저장까지의 상세 흐름
3. [admission-control.md](admission-control.md) - Mutating/Validating Admission과 정책 적용
4. [controller-informer.md](controller-informer.md) - informer cache와 controller reconcile 패턴

### etcd, 백업, 복구

1. [etcd-raft.md](etcd-raft.md) - etcd Raft 합의와 quorum 동작
2. [etcd-backup.md](etcd-backup.md) - etcd snapshot 백업과 복구
3. [backup-disaster-recovery.md](backup-disaster-recovery.md) - 장애 복구 전략과 백업 범위
4. [cluster-upgrade.md](cluster-upgrade.md) - 클러스터 업그레이드 원칙과 절차

### 스케줄링과 리소스

1. [scheduler-internals.md](scheduler-internals.md) - Scheduler 내부 필터링/스코어링 흐름
2. [scheduling-advanced.md](scheduling-advanced.md) - affinity, topology spread, priority 활용
3. [node-affinity-taint.md](node-affinity-taint.md) - Node affinity와 taint/toleration 조합
4. [resource-management.md](resource-management.md) - requests/limits, QoS, VPA, eviction
5. [oom-eviction.md](oom-eviction.md) - OOMKilled와 kubelet eviction 분석

### 네트워킹과 서비스 디스커버리

1. [network-packet-flow.md](network-packet-flow.md) - Pod, Service, Node 간 패킷 흐름
2. [dns-service-discovery.md](dns-service-discovery.md) - Kubernetes DNS와 Service discovery
3. [node-local-dns.md](node-local-dns.md) - NodeLocal DNSCache 운영
4. [eks-networking.md](eks-networking.md) - EKS VPC CNI, ALB/NLB, 보안그룹 운영
5. [gateway-api.md](gateway-api.md) - Gateway API 기반 L7 라우팅 모델

### 워크로드 운영

1. [pod-lifecycle.md](pod-lifecycle.md) - Pod 생성부터 종료까지의 lifecycle
2. [deployment-strategy.md](deployment-strategy.md) - Rolling, Recreate, Blue/Green 배포 전략
3. [graceful-shutdown.md](graceful-shutdown.md) - preStop, terminationGracePeriod, 연결 드레이닝
4. [statefulset-patterns.md](statefulset-patterns.md) - StatefulSet, Headless Service, PVC 운영 패턴
5. [storage-csi.md](storage-csi.md) - CSI 기반 스토리지 프로비저닝과 장애 대응

### 자동 확장과 운영 자동화

1. [hpa-keda-autoscaling.md](hpa-keda-autoscaling.md) - HPA, VPA, KEDA, Cluster Autoscaler
2. [scheduled-scaling-cron.md](scheduled-scaling-cron.md) - 시간 기반 스케일링과 KEDA cron scaler
3. [gitops-argocd.md](gitops-argocd.md) - Argo CD 기반 GitOps 배포 흐름

### 보안, 인증서, 격리

1. [rbac-advanced.md](rbac-advanced.md) - RBAC 심화, 권한 경계, impersonation
2. [tls-pki.md](tls-pki.md) - Kubernetes TLS/PKI 구조
3. [runtime-security-falco.md](runtime-security-falco.md) - Falco 기반 런타임 보안 감지
4. [supply-chain-security.md](supply-chain-security.md) - 이미지 서명, SBOM, admission 정책
5. [multitenancy-isolation.md](multitenancy-isolation.md) - 네임스페이스, RBAC, NetworkPolicy 기반 격리

### 런타임, 커널, 관찰 가능성

1. [container-runtime.md](container-runtime.md) - CRI, containerd, RuntimeClass
2. [containerd-kernel.md](containerd-kernel.md) - containerd와 Linux kernel 격리 메커니즘
3. [observability.md](observability.md) - 로그, 메트릭, 트레이싱 기본 스택
4. [ebpf-observability.md](ebpf-observability.md) - Hubble, Pixie, Tetragon, Parca 기반 eBPF 관찰
5. [efs-pod-observability.md](efs-pod-observability.md) - EFS 접근 Pod와 I/O 추적

### 확장 개발

1. [crd-webhook-development.md](crd-webhook-development.md) - CRD와 admission webhook 개발
2. [operator-pattern-go.md](operator-pattern-go.md) - Go 기반 Operator 패턴
3. [garbage-collection-finalizer.md](garbage-collection-finalizer.md) - OwnerReference, finalizer, garbage collection
4. [kubectl-api-resources.md](kubectl-api-resources.md) - `kubectl api-resources`로 리소스 종류 확인

## 운영 기준 결론

- 심화 문서는 장애 분석과 설계 검토 시 필요한 내부 동작을 확인하는 기준 문서로 사용합니다.
- 운영 변경 전에는 관련 문서의 트러블슈팅, 모니터링, Best Practice 절을 먼저 확인합니다.
- EKS, Cilium, KEDA, Argo CD처럼 구현체가 개입되는 주제는 Kubernetes 기본 동작과 제품별 제약을 분리해 판단합니다.
- 장애 복구, 업그레이드, 인증서, etcd 작업은 사전 백업과 롤백 경로를 먼저 확정한 뒤 진행합니다.

<details>
<summary>관련 파일과 참고 자료</summary>

- [kubeconfig와 API 서버 인증 흐름](kubeconfig-authn-flow.md)

</details>
