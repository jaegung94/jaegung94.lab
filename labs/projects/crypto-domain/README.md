[jaegung94.lab](../../../README.md) / [프로젝트 탐방](../README.md)

# 블록체인 노드와 입금 감지

> **첫 질문**　[노드가 정상인데 토큰 입금 한 건만 빠졌다면 어떤 기록을 살펴봐야 할까?](docs/exchange-ops/deposit-detection.md)

블록 하나가 생성된 뒤 거래소 화면에 입금이 표시될 때까지, 인프라 운영자가 확인할 지점을 따라갑니다.

## 입금이 늦을 때 읽는 순서

| 확인할 것 | 열어 볼 자료 |
| --- | --- |
| 노드가 최신 블록까지 따라왔는가? | [Ethereum과 Geth](docs/node-operations/ethereum-node-guide.md) · [Bitcoin Core](docs/node-operations/bitcoin-node-guide.md) |
| 트랜잭션이 어느 단계에 있는가? | [거래 생명주기](docs/blockchain-basics/transaction-lifecycle.md) · [합의 방식](docs/blockchain-basics/consensus-mechanisms.md) |
| 수집기가 무엇을 읽었는가? | [ETH·토큰·Bitcoin 입금 감지](docs/exchange-ops/deposit-detection.md) · [ERC-20 이벤트](docs/tokens-and-defi/erc20-guide.md) |
| 수집 지연을 어떻게 알아차리는가? | [Prometheus 수집과 알림](docs/monitoring/prometheus-setup.md) · [노드 배포와 저장소](docs/kubernetes/node-deployment.md) |

### 코드에서 직접 찾기

[입금 수집기](examples/deposit_monitor.py)에서 `check_block_for_deposits`와 `is_confirmed`를 찾아보세요. 앞 함수는 직접 전송의 수신 주소를 비교하고 뒤 함수는 블록 높이 차이를 확인합니다. ERC-20을 추적할 때는 [Transfer 이벤트](docs/tokens-and-defi/erc20-guide.md)의 수신 주소를 함께 봐야 합니다.

이 예제는 Sepolia 실습용입니다. 주소는 예시이며 시작 시점 이후의 새 블록부터 읽습니다. [Geth 설정 샘플](configs/geth-config.toml)은 메인넷으로 작성됐으므로 실습에 사용할 네트워크를 먼저 확인하세요. [Bitcoin Core 설정 샘플](configs/bitcoin.conf)도 함께 볼 수 있습니다.

## 운영 주제별 노트

- **기초**　[Bitcoin의 UTXO](docs/blockchain-basics/bitcoin-architecture.md) · [Ethereum의 계정 모델](docs/blockchain-basics/ethereum-architecture.md)
- **토큰**　[스테이블코인 개요](docs/tokens-and-defi/stablecoin-overview.md) · [체인 간 이동과 잔고 대조](docs/tokens-and-defi/cross-chain-operations.md) · [수수료와 출금 지연](docs/exchange-ops/gas-fee-management.md)
- **지갑**　[주소와 잔고 관리](docs/exchange-ops/wallet-architecture.md) · [지갑 보안](docs/security/wallet-security.md) · [키 관리](docs/security/key-management.md)
- **점검과 기록**　[보안 체크리스트](rules/security-checklist.md) · [노드 런북](templates/node-runbook.md) · [장애 보고서](templates/incident-report.md)

<details>
<summary>문서 작성과 리뷰 도구</summary>

[문서 양식](templates/blockchain-doc.md) · [작성 규칙](rules/doc-writing.md) · [체인 표기 규칙](rules/blockchain-conventions.md) · [역할별 프롬프트](agents/) · [원본 작업 가이드](assistant-guide.md) · [Claude 설정 예시](tool-examples/claude/)

</details>

---

[기초로 돌아가기](../../foundations/README.md) · [시세 API와 알림 서비스](../claude-driven-platform/README.md) · [모니터링 실습](../../observability/README.md)
