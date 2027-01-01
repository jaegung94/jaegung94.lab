# Kubernetes 오브젝트

이 디렉터리는 Kubernetes에서 애플리케이션을 배포하고 운영할 때 가장 자주 사용하는 리소스 오브젝트를 설명합니다. 각 문서는 개념, 핵심 필드, YAML 예시, 트러블슈팅을 중심으로 구성됩니다.

## 빠른 선택 기준

| 목적 | 읽을 문서 | 설명 |
|------|-----------|------|
| 가장 작은 실행 단위 이해 | `pod.md` | 컨테이너 묶음, lifecycle, probe, restart 동작 |
| 무상태 앱 배포 | [deployment.md](deployment.md) | ReplicaSet, rolling update, rollback |
| 안정적인 네트워크 엔드포인트 | [service.md](service.md) | ClusterIP, NodePort, LoadBalancer |
| 외부 HTTP 라우팅 | [ingress.md](ingress.md) | host/path 기반 라우팅, TLS, ALB Ingress |
| 상태ful 워크로드 | [statefulset.md](statefulset.md) | 고정 identity, Headless Service, PVC |
| 노드별 데몬 실행 | [daemonset.md](daemonset.md) | 로그/모니터링 에이전트 배포 |
| 일회성/주기적 작업 | [job.md](job.md), [cronjob.md](cronjob.md) | batch job과 schedule 기반 작업 |
| 설정과 민감정보 | [configmap.md](configmap.md), [secret.md](secret.md) | 환경 변수, 파일 마운트, 시크릿 주입 |
| 스토리지 사용 | [pv-pvc.md](pv-pvc.md) | PV, PVC, StorageClass, 동적 프로비저닝 |
| 권한 관리 | [rbac.md](rbac.md) | Role, ClusterRole, Binding, ServiceAccount |
| 스케일링과 가용성 | [hpa.md](hpa.md), [vpa.md](vpa.md), [pdb.md](pdb.md) | 수평/수직 확장, drain 보호 |
| 배치 제어 | [namespace.md](namespace.md), [taint-toleration.md](taint-toleration.md) | 격리 단위, 전용 노드 배치 |

## 문서 순서

1. `pod.md` - Kubernetes 실행 단위와 Pod lifecycle
2. [deployment.md](deployment.md) - 무상태 애플리케이션 배포와 롤백
3. [service.md](service.md) - 안정적인 Service 엔드포인트 구성
4. [ingress.md](ingress.md) - 외부 HTTP/HTTPS 라우팅
5. [configmap.md](configmap.md) - 애플리케이션 설정 주입
6. [secret.md](secret.md) - 민감정보 관리와 사용 방식
7. [pv-pvc.md](pv-pvc.md) - 영속 볼륨 요청과 마운트
8. [statefulset.md](statefulset.md) - 상태ful 애플리케이션 운영
9. [daemonset.md](daemonset.md) - 모든 또는 일부 노드에 Pod 배치
10. [job.md](job.md) - 완료를 목표로 하는 일회성 작업
11. [cronjob.md](cronjob.md) - 시간 기반 반복 작업
12. [namespace.md](namespace.md) - 리소스 격리와 운영 경계
13. [rbac.md](rbac.md) - Kubernetes API 권한 부여
14. [hpa.md](hpa.md) - Horizontal Pod Autoscaler
15. [vpa.md](vpa.md) - Vertical Pod Autoscaler
16. [pdb.md](pdb.md) - PodDisruptionBudget으로 자발적 중단 보호
17. [taint-toleration.md](taint-toleration.md) - Taint/Toleration 기반 노드 배치 제어

## 운영 기준 결론

- 운영 워크로드는 Deployment/StatefulSet, Service, ConfigMap/Secret, PDB, HPA를 함께 설계합니다.
- YAML 작성 시 requests/limits, readinessProbe, livenessProbe, securityContext, labels/selectors를 기본 검토 항목으로 둡니다.
- Service 장애는 selector와 EndpointSlice를 먼저 확인합니다.
- 스토리지, RBAC, Ingress는 클러스터 구현체와 cloud provider 제약까지 함께 확인해야 합니다.
