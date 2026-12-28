# Kubernetes Docs

Kubernetes 학습 문서는 목적별 번호 폴더로 나눠 관리합니다.

| 폴더 | 내용 |
|------|------|
| `01-installation/` | kubeadm, Kubespray, external etcd, 업그레이드 절차 |
| `02-cluster-architecture/` | API Server, etcd, Scheduler, Controller Manager, Kubelet, Kube Proxy |
| `03-workloads-and-objects/` | Pod, Deployment, Service, Ingress, RBAC, PV/PVC 등 Kubernetes 리소스 |
| `04-networking/` | CNI, CoreDNS, IPVS, NetworkPolicy, Service Mesh |
| `05-security/` | SecurityContext, 이미지 보안, Secret, TLS, RBAC Audit Log, Falco |
| `06-deep-dive/` | etcd, scheduler, CNI, admission, operator, autoscaling, upgrade 등 심화 주제 |
| `90-standards/` | 문서 작성과 Kubernetes 운영 규칙 |
| `91-templates/` | 재사용 문서 템플릿 |
| `99-agents/` | AI 전문 에이전트 프롬프트 |

실행 가능한 실습 코드는 `../ops/README.md`를 참고합니다.
