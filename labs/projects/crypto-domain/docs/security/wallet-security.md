[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 거래소 지갑 보안 아키텍처 가이드

## 1. 개요

거래소 지갑 보안은 고객 자산을 해킹, 내부 유출, 운영 실수로부터 보호하는 핵심 인프라.
Hot Wallet(온라인), Cold Wallet(오프라인), Warm Wallet의 계층적 분리와 Multi-sig가 기본 방어선.
Mt. Gox(2014), Ronin(2022) 등 대형 해킹 사례의 공통점은 단일 실패점(Single Point of Failure) — 계층 분리와 다중 인증으로 방어.

---

## 2. 개념 설명

### 2.1 지갑 계층 구조

```
사용자 입금 주소 (개별 생성)
        │
        │ 자동 Sweep (임계값 초과 시)
        ▼
[Hot Wallet]          ← 실시간 출금 처리
  보유 비율: 5~10%
  서명 방식: 소프트웨어 (KMS)
  인터넷: 연결됨
        │
        │ 임계값 초과 시 자동 이체
        ▼
[Warm Wallet]         ← 버퍼 역할
  보유 비율: ~20%
  서명 방식: HSM
  인터넷: 제한적 연결
        │
        │ 수동 승인 이체
        ▼
[Cold Wallet]         ← 장기 보관
  보유 비율: 70~80%
  서명 방식: Air-gap 하드웨어 서명
  인터넷: 완전 차단
```

### 2.2 Hot vs Warm vs Cold Wallet 비교

| 항목 | Hot Wallet | Warm Wallet | Cold Wallet |
|------|------------|-------------|-------------|
| 인터넷 연결 | O | 제한적 | X (Air-gap) |
| 출금 처리 | 자동화 | 반자동 | 수동 |
| 서명 방식 | KMS/소프트웨어 | HSM | 하드웨어 서명 장치 |
| 보유 비율 | 5~10% | 15~25% | 65~80% |
| 이체 승인 | 자동 | 소수 승인자 | Multi-sig (M-of-N) |
| 해킹 위험 | 높음 | 중간 | 낮음 |

### 2.3 Multi-Signature (다중 서명)

출금에 M개 중 N개의 서명이 필요한 구조. 단일 키 탈취로 인한 전액 해킹 방지.

```
출금 요청
    │
    ▼
[승인자 1 서명] ──┐
[승인자 2 서명] ──┼──▶ [M-of-N 검증] ──▶ 트랜잭션 브로드캐스트
[승인자 3 서명] ──┘
(5명 중 3명 승인)
```

- **Bitcoin**: Native MultiSig (`OP_CHECKMULTISIG`)
- **Ethereum**: Gnosis Safe (스마트 컨트랙트 기반 다중 서명)
- 권장 구성: 중요 출금은 최소 3-of-5 구성

### 2.4 KMS를 통한 서명 (개인키 외부 노출 없이)

```
[트랜잭션 해시] → [AWS KMS Sign API] → [서명 반환]
                        │
                   KMS 내부에서만
                   개인키 사용
                   (개인키 외부 노출 없음)
```

### 2.5 네트워크 격리 아키텍처

```
인터넷
  │
  ▼
[WAF + DDoS 방어 (CloudFlare, AWS Shield)]
  │
  ▼
[Public Subnet]
  └── Load Balancer / API Gateway만
        │ Bastion Host를 통해서만 접근
        ▼
[Private Subnet]
  ├── Hot Wallet 서버   ← RPC는 내부망에서만
  ├── 노드 서버         ← P2P 포트만 외부 오픈
  └── 모니터링 서버

[Isolated Zone]  ← 물리적으로 분리
  └── Cold Wallet  ← 인터넷 연결 없음
```

---

## 3. 실습 / 코드 예제

### 3.1 AWS KMS로 Ethereum 트랜잭션 서명

```python
import boto3
from eth_account._utils.signing import sign_transaction_dict
from web3 import Web3
import hashlib, struct

kms = boto3.client("kms", region_name="ap-northeast-2")

# 키 생성 (최초 1회)
def create_eth_signing_key():
    key = kms.create_key(
        Description="Exchange Hot Wallet Key",
        KeyUsage="SIGN_VERIFY",
        KeySpec="ECC_SECG_P256K1",  # secp256k1 = Ethereum/Bitcoin 곡선
        Origin="AWS_KMS",           # 키가 KMS 내부에서만 존재
    )
    return key["KeyMetadata"]["KeyId"]

# 트랜잭션 서명 (개인키 외부 노출 없음)
def sign_eth_tx(key_id: str, tx_hash: bytes) -> bytes:
    response = kms.sign(
        KeyId=key_id,
        Message=tx_hash,
        MessageType="RAW",
        SigningAlgorithm="ECDSA_SHA_256",
    )
    return response["Signature"]
```

### 3.2 iptables로 RPC 포트 보호

```bash
# RPC 포트를 내부망(VPC)에서만 허용
iptables -A INPUT -p tcp --dport 8545 -s 10.0.0.0/8 -j ACCEPT
iptables -A INPUT -p tcp --dport 8545 -j DROP

# P2P 포트는 외부 허용 (필수)
iptables -A INPUT -p tcp --dport 30303 -j ACCEPT  # Ethereum P2P
iptables -A INPUT -p udp --dport 30303 -j ACCEPT
iptables -A INPUT -p tcp --dport 8333  -j ACCEPT  # Bitcoin P2P

# 설정 저장
iptables-save > /etc/iptables/rules.v4
```

### 3.3 Gnosis Safe Multi-sig 출금 흐름

```python
# Gnosis Safe SDK 사용 예시
from gnosis.safe import Safe
from gnosis.safe.api import TransactionServiceApi

# Safe 인스턴스
safe = Safe(safe_address, ethereum_client)

# 출금 TX 생성
safe_tx = safe.build_multisig_tx(
    to=recipient_address,
    value=w3.to_wei(0.1, "ether"),
    data=b"",
    operation=0,  # Call
)

# 승인자 1 서명
safe_tx.sign(private_key_1)

# 승인자 2 서명 (임계값: 2-of-3)
safe_tx.sign(private_key_2)

# 임계값 충족 시 실행
if safe_tx.signers_count >= safe.retrieve_threshold():
    safe_tx.execute(tx_sender_private_key=sender_key)
```

---

## 4. 트러블슈팅

### Hot Wallet 잔고 부족으로 출금 정체

**증상**
- 출금 요청이 쌓이는데 처리 안 됨
- "insufficient funds" 오류

**원인**
- Hot Wallet 자동 충전 알림 미설정 또는 Sweep 자동화 오류

**해결 방법**
```bash
# 긴급: Cold → Hot Wallet 수동 이체 (Multi-sig 승인 필요)
# 예방: Prometheus 알림으로 Hot Wallet 잔고 임계값 모니터링
```

```yaml
# Prometheus 알림
- alert: HotWalletLow
  expr: hot_wallet_eth_balance < 1.0
  for: 5m
  annotations:
    summary: "Hot Wallet ETH 잔고 1 ETH 미만"
    action: "Cold Wallet에서 충전 필요"
```

---

### 개인키 환경 변수 노출 위험

**증상**
- CI/CD 로그 또는 오류 메시지에 개인키 노출

**원인**
- 환경 변수로 개인키 관리 시 로그에 출력될 위험

**해결 방법**
- 개인키를 절대 환경 변수로 직접 저장하지 않음
- AWS Secrets Manager 또는 Vault 사용
- 서명은 KMS/HSM에 위임

---

### Multi-sig 서명자 키 유실

**증상**
- 서명자 1명의 키가 손상 → 3-of-5 구성에서 서명 불가

**원인**
- 서명자 키 백업 없음 또는 백업 손상

**해결 방법**
- 나머지 4명의 서명으로 새로운 Safe 컨트랙트로 자산 이동
- 예방: 각 서명자 키를 암호화된 매체 3곳 이상 백업

---

## 5. 모니터링 및 확인

### 5.1 보안 체크리스트

```
정기 보안 점검 (월간):
- [ ] Hot Wallet 잔고 비율 확인 (전체의 10% 이내)
- [ ] Cold Wallet 물리적 보안 상태 확인
- [ ] 접근 로그 감사 (CloudTrail)
- [ ] 의심 출금 트랜잭션 검토
- [ ] 키 접근 권한 목록 검토
- [ ] 서명자 키 백업 상태 확인
```

### 5.2 Prometheus 알림

```yaml
groups:
  - name: wallet_security
    rules:
      - alert: HotWalletRatioHigh
        expr: hot_wallet_balance / total_wallet_balance > 0.15
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Hot Wallet 비율 15% 초과 — Cold 이전 필요"

      - alert: UnusualWithdrawal
        expr: withdrawal_amount_usd > 500000
        for: 0m
        labels:
          severity: critical
        annotations:
          summary: "50만 달러 이상 대형 출금 발생 — 수동 검토 필요"
```

---

## 참고 자료

- [Gnosis Safe 공식 문서](https://docs.safe.global/)
- [AWS KMS Developer Guide](https://docs.aws.amazon.com/kms/latest/developerguide/)
- 관련 문서: `docs/security/key-management.md`
- 관련 문서: `docs/security/network-security.md`
- 규칙 파일: `rules/security-checklist.md`
