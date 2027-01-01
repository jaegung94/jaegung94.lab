[jaegung94.lab](../../../../README.md) / [Infrastructure](../../../README.md) / [컨테이너와 배포](../../README.md) / [Kubernetes](../README.md)

# Kubernetes Ops

Kubernetes 실습 코드와 실행 자산은 이 디렉터리에서 관리합니다.

| 폴더 | 내용 |
|------|------|
| [scripts/](scripts/) | kubectl 기반 클러스터/워크로드 진단 스크립트 |
| [manifests/](manifests/) | Pod, Deployment, Service, RBAC, NetworkPolicy 예제 |
| [labs/](labs/) | DNS, scheduling, rollout, resource, storage 실습 |
| [runbooks/](runbooks/) | Kubernetes 장애 상황별 대응 절차 |
| [checklists/](checklists/) | 클러스터/배포/보안 점검 체크리스트 |
| [configs/](configs/) | kubeadm, Kubespray, kind, kubectl, plugin 설정 예시 |
| [outputs/](outputs/README.md) | 실습 결과와 kubectl 출력 샘플 |
| [operator-example/](operator-example/) | controller-runtime 기반 Go Operator 예제 |

문서와 설명은 [../docs/README.md](../docs/README.md)를 참고합니다.

## 빠른 실행

```bash
bash ops/scripts/cluster-summary.sh
bash ops/scripts/node-summary.sh
bash ops/scripts/workload-summary.sh
bash ops/scripts/events-recent.sh
bash ops/scripts/efs-pod-map.sh
```

스크립트는 기본적으로 조회 전용입니다. 실제 리소스를 생성하는 실습은 `ops/manifests/`와 `ops/labs/`에서 별도로 관리합니다.

<details>
<summary>관련 파일과 참고 자료</summary>

- [Cluster Baseline Checklist](checklists/cluster-baseline.md)
- [Pre Deploy Checklist](checklists/pre-deploy.md)
- [Security Baseline Checklist](checklists/security-baseline.md)
- [kubectl Plugin Notes](configs/kubectl/plugins.md)
- [DNS Debug Lab](labs/dns/dns-debug.md)
- [NetworkPolicy Deny/Allow Lab](labs/network-policy/deny-allow-lab.md)
- [Deployment Rollout Lab](labs/rollout/deployment-rollout.md)
- [Taint and Toleration Lab](labs/scheduling/taint-toleration-lab.md)
- [PVC Lab](labs/storage/pvc-lab.md)
- [CrashLoopBackOff Runbook](runbooks/crashloopbackoff.md)
- [DNS Failure Runbook](runbooks/dns-failure.md)
- [ImagePullBackOff Runbook](runbooks/imagepullbackoff.md)
- [Node NotReady Runbook](runbooks/node-notready.md)
- [Pod OOMKilled Runbook](runbooks/pod-oomkilled.md)
- [Pod Pending Runbook](runbooks/pod-pending.md)
- [PVC Pending Runbook](runbooks/pvc-pending.md)
- [Rollout Failed Runbook](runbooks/rollout-failed.md)
- [Service No Endpoints Runbook](runbooks/service-no-endpoints.md)

</details>
