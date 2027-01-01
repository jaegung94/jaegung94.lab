# Kubernetes 보안

이 디렉터리는 Kubernetes 보안 설정, 인증서, Secret 관리, 이미지 공급망 보안, 런타임 탐지, 감사 로그, mTLS를 다룹니다. 운영 클러스터의 예방 통제와 사고 대응 기준을 함께 정리합니다.

## 빠른 선택 기준

| 목적 | 읽을 문서 | 설명 |
|------|-----------|------|
| Pod 실행 권한 제한 | [security-context.md](security-context.md), [pod-security-standards.md](pod-security-standards.md) | runAsNonRoot, capabilities, seccomp, PSA 기준 |
| Secret 보호 | [secrets-management.md](secrets-management.md) | External Secrets, Secrets Store CSI, Vault, etcd 암호화 |
| 이미지 보안 | [image-security.md](image-security.md) | 취약점 스캔, 이미지 서명, SBOM, admission 정책 |
| 감사 로그 | [audit-log-guide.md](audit-log-guide.md) | Audit Policy, audit level/stage, EKS audit log |
| 런타임 탐지 | [falco.md](falco.md) | Falco, Falcosidekick, 커스텀 룰, 알림 |
| 인증서 계층 관리 | [cert-manager-pca.md](cert-manager-pca.md), [eks-tls-architecture.md](eks-tls-architecture.md) | cert-manager, AWS Private CA, EKS TLS 구조 |
| 인증서 긴급 대응 | [cert-revocation-runbook.md](cert-revocation-runbook.md) | 인증서 폐기, 재발급, 영향 확인 |
| 서비스 간 암호화 | [istio-mtls.md](istio-mtls.md) | Istio mTLS STRICT, PeerAuthentication, AuthorizationPolicy |
| 클라이언트 핀 전략 | [ssl-pinning.md](ssl-pinning.md) | SSL pinning 운영과 인증서 교체 리스크 |

## 문서 순서

1. [security-context.md](security-context.md) - Pod/Container 보안 컨텍스트 기본값
2. [pod-security-standards.md](pod-security-standards.md) - Pod Security Standards 적용 기준
3. [secrets-management.md](secrets-management.md) - Secret 외부화와 암호화 전략
4. [image-security.md](image-security.md) - 이미지 빌드/배포 공급망 보안
5. [audit-log-guide.md](audit-log-guide.md) - Kubernetes API 감사 로그 구성
6. [falco.md](falco.md) - 런타임 보안 이벤트 탐지
7. [cert-manager-pca.md](cert-manager-pca.md) - AWS Private CA와 cert-manager 연동
8. [eks-tls-architecture.md](eks-tls-architecture.md) - EKS end-to-end TLS 아키텍처
9. [cert-revocation-runbook.md](cert-revocation-runbook.md) - 인증서 긴급 폐기 대응
10. [istio-mtls.md](istio-mtls.md) - Service Mesh 기반 mTLS
11. [ssl-pinning.md](ssl-pinning.md) - 클라이언트 인증서 핀 전략

## 운영 기준 결론

- 기본 정책은 non-root, read-only filesystem, 최소 capability, seccomp 적용을 기준으로 합니다.
- Secret은 Git에 저장하지 않고 외부 Secret manager와 rotation 전략을 함께 설계합니다.
- 이미지 보안은 취약점 스캔, 서명 검증, admission 차단까지 연결되어야 효과가 있습니다.
- 감사 로그와 런타임 탐지는 저장만으로 끝내지 않고 알림, 보관, 조사 절차와 연결합니다.
- 인증서 작업은 만료, 폐기, 교체, pinning 영향 범위를 사전에 문서화해야 합니다.
