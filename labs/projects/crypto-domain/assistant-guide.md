# 블록체인 문서 작업 가이드

[프로젝트 안내](README.md) · [도구 설정 예시](tool-examples/claude/)

블록체인 인프라 학습 및 거래소 DevOps 운영 경험 기반의 개인 지식 베이스.
크립토(Crypto), 블록체인(Blockchain), 노드(Node) 운영 전반을 정리한 레포지토리.

## 프로젝트 설정

- **주요 체인**: Bitcoin, Ethereum (+ Arbitrum, Tron 등 L2/사이드체인)
- **주요 클라이언트**: Geth (Ethereum), Bitcoin Core
- **모니터링 스택**: Prometheus + Grafana + AlertManager
- **인프라**: Kubernetes (EKS), Docker

---

[폴더별 자료와 읽는 순서](README.md)

## 커스텀 슬래시 커맨드

| 커맨드 | 사용법 | 설명 |
|--------|--------|------|
| `/new-doc` | `/new-doc exchange-ops withdrawal-management` | 신규 문서 스캐폴딩 |
| `/review-doc` | `/review-doc docs/security/wallet-security.md` | 문서 품질 검토 |
| `/add-troubleshooting` | `/add-troubleshooting docs/node-operations/ethereum-node-guide.md <증상>` | 트러블슈팅 추가 |
| `/node-check` | `/node-check ethereum` | 노드 상태 진단 가이드 출력 |
| `/search-kb` | `/search-kb ERC-20 입금 감지` | 지식 베이스 키워드 검색 |

---

## 파일 네이밍 규칙

```
docs/{카테고리}/{주제}.md
```

- 카테고리: `blockchain-basics`, `node-operations`, `tokens-and-defi`, `exchange-ops`, `security`, `monitoring`, `kubernetes`
- 주제: 소문자 영어, 하이픈 구분
- 예시: `docs/exchange-ops/deposit-detection.md`, `docs/security/key-management.md`

---

## 문서 작성 원칙

1. **실무 중심** — 거래소 운영에서 실제로 중요한 내용 위주
2. **재현 가능한 코드** — curl, python, bash 명령어 복붙 즉시 적용
3. **원인 중심 트러블슈팅** — 증상만 나열하지 말고 근본 원인 설명
4. **한국어 기술 문서** — 핵심 개념은 영어 원문 병기
5. **보안 우선** — 모든 설정에 보안 고려사항 포함

세부 규칙은 `rules/` 디렉토리를 참조.

---

## 추가 예정 주제 (백로그)

- `docs/blockchain-basics/layer2-overview.md` — L2 솔루션 (Arbitrum, Optimism, zkSync) 개요
- `docs/node-operations/archive-node-guide.md` — Archive 노드 운영 (거래소 필수)
- `docs/exchange-ops/reorg-handling.md` — Chain Reorg 감지 및 입금 취소 처리
- `docs/tokens-and-defi/erc721-nft-guide.md` — NFT 입금 처리 (ERC-721/1155)
- `docs/monitoring/on-call-playbook.md` — 온콜 대응 플레이북
