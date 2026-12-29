[jaegung94.lab](../../../../README.md) / [Infrastructure](../../../infrastructure/README.md) / [컨테이너와 배포](../../README.md) / [Kyverno](../README.md)

# Kyverno Ops

Kyverno 정책 예제와 테스트 자산을 두는 공간입니다.

| 폴더 | 내용 |
|------|------|
| [install/](install/) | Helm 기반 Kyverno 설치 스크립트와 values |
| [upgrade/](upgrade/) | Kyverno 업그레이드 스크립트 |
| [policies/](policies/) | validate, mutate, generate ClusterPolicy YAML |
| [examples/](examples/) | 정책 검증용 Kubernetes 리소스 예제 |
| [tests/](tests/) | `kyverno test`용 테스트 케이스 |

정책 원리를 설명하는 문서는 `docs/`에 두고, 실제 적용 가능한 정책과 테스트 자산은 `ops/`에 둡니다.
