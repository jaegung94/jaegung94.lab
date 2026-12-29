[Projects](../../../README.md) / [시세 API와 알림](../../README.md)

# Architecture Decision Records

2026년 5월 17일 채택한 네 가지 결정입니다. 각 문서에서 당시의 대안과 선택 기준을 확인할 수 있습니다.

| 설계 결정 | 질문 |
| --- | --- |
| [계정 분리](001-multi-account-architecture.md) | 공통 자원과 서비스의 관리 경계를 어디에 둘까? |
| [모니터링 계정](002-monitoring-account-separation.md) | 서비스 장애가 관측 환경으로 번지지 않게 하려면? |
| [중앙 권한 관리](003-iam-centralized-management.md) | 여러 계정에서 같은 사람의 권한을 어떻게 관리할까? |
| [GitHub Actions와 OIDC](004-cicd-github-actions.md) | 변경 검토와 적용 시점을 어떻게 나눌까? |

<details>
<summary>새 결정을 기록하는 양식</summary>

```markdown
# ADR-NNN: 제목

## Status
Proposed / Accepted / Superseded by [XXX] / Deprecated

## Context (문제 상황)
어떤 상황에서 어떤 결정이 필요했는가?

## Decision (결정)
무엇을 선택했는가? 구조/다이어그램 포함.

## Options Considered (검토한 옵션들)
각 옵션의 장단점 비교.

## Consequences (결과)
이 결정으로 인해 해야 할 것, 비용, 리스크.

## References
관련 문서/링크.
```

</details>
