[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 키 관리 (Key Management) 가이드

## 1. 개요

블록체인 개인키(Private Key)는 자산 소유권의 유일한 증명 수단 — 유출되면 자산 전액 손실.
거래소는 개인키를 소프트웨어에서 직접 다루지 않고, KMS(Key Management Service) 또는 HSM(Hardware Security Module)에 위탁하여 서명만 수행.
AWS KMS의 경우 secp256k1 곡선을 지원하여 Ethereum/Bitcoin 트랜잭션 서명 가능.

---

## 2. 개념 설명

### 2.1 키 관리 보안 수준 비교

| 방식 | 보안 수준 | 사용 권장 환경 |
|------|----------|--------------|
| 평문 파일 저장 | 매우 낮음 | 절대 금지 |
| 환경 변수 | 낮음 | 개발만 (프로덕션 금지) |
| `.env` 파일 | 낮음 | 개발만 |
| AWS Secrets Manager | 중간 | 프로덕션 허용 (키 노출은 있음) |
| AWS KMS (소프트웨어) | 높음 | 거래소 Hot Wallet |
| CloudHSM / HSM | 매우 높음 | 거래소 Warm Wallet |
| Air-gap 하드웨어 | 최고 | Cold Wallet |

### 2.2 AWS KMS 키 관리 흐름

```
[서명 요청]
    │ TX 해시 전달
    ▼
[AWS KMS]
    ├── 개인키를 KMS 내부 HSM에서만 보관
    ├── 서명 연산을 KMS 내부에서 수행
    └── 서명 결과(signature)만 반환

결과: 개인키가 외부로 절대 노출되지 않음
```

### 2.3 Ethereum 키 구조

```
마스터 시드 (BIP-39 니모닉, 128~256 bit)
    │
    ▼
마스터 개인키 (BIP-32 HD Wallet)
    │
    ├── m/44'/60'/0'/0/0  → 입금 주소 1
    ├── m/44'/60'/0'/0/1  → 입금 주소 2
    └── m/44'/60'/0'/0/N  → 입금 주소 N
```

### 2.4 키 로테이션 정책

```
Hot Wallet 키:
  - 6개월마다 로테이션 권장
  - 로테이션 시 잔고를 새 주소로 이동 후 구 키 폐기

Cold Wallet 키:
  - 보안 사고 발생 시 즉시 로테이션
  - 정기 로테이션보다 철저한 접근 통제 우선

서명자 키 (Multi-sig):
  - 서명자 변경 시 Safe 컨트랙트 owner 업데이트
```

---

## 3. 실습 / 코드 예제

### 3.1 AWS KMS secp256k1 키 생성

```python
import boto3

kms = boto3.client("kms", region_name="ap-northeast-2")

# secp256k1 키 생성 (Ethereum/Bitcoin 호환)
response = kms.create_key(
    Description="Exchange Hot Wallet Signing Key",
    KeyUsage="SIGN_VERIFY",
    KeySpec="ECC_SECG_P256K1",  # secp256k1 곡선
    Origin="AWS_KMS",           # KMS 내부에서만 키 존재
    MultiRegion=False,
)

key_id = response["KeyMetadata"]["KeyId"]
key_arn = response["KeyMetadata"]["Arn"]
print(f"Key ID: {key_id}")
print(f"Key ARN: {key_arn}")

# 키 별칭 설정 (편의용)
kms.create_alias(
    AliasName="alias/exchange-hot-wallet",
    TargetKeyId=key_id,
)
```

### 3.2 KMS로 Ethereum 주소 생성

```python
import boto3
from eth_keys import keys
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
import hashlib

kms = boto3.client("kms", region_name="ap-northeast-2")
KEY_ID = "alias/exchange-hot-wallet"

def get_eth_address_from_kms(key_id: str) -> str:
    """KMS 공개키로 Ethereum 주소 도출"""
    pub_key_response = kms.get_public_key(KeyId=key_id)
    # DER 인코딩된 공개키에서 raw 65바이트 추출 (04 || x || y)
    der_bytes = pub_key_response["PublicKey"]

    # 공개키 → Ethereum 주소
    from eth_keys.backends.native.ecdsa import decompress_point
    # 실제 구현은 eth_account 라이브러리 활용
    return "0x..."

def kms_sign_eth_tx(key_id: str, tx_hash: bytes) -> dict:
    """KMS로 TX 해시 서명"""
    response = kms.sign(
        KeyId=key_id,
        Message=tx_hash,
        MessageType="RAW",
        SigningAlgorithm="ECDSA_SHA_256",
    )
    # DER 서명을 Ethereum (r, s, v) 형식으로 변환 필요
    der_sig = response["Signature"]
    r, s = decode_dss_signature(der_sig)
    return {"r": r, "s": s}
```

### 3.3 AWS Secrets Manager로 설정 관리

```python
import boto3
import json

def get_secret(secret_name: str) -> dict:
    """Secrets Manager에서 설정 조회 (개인키 직접 저장은 권장 안 함)"""
    client = boto3.client("secretsmanager", region_name="ap-northeast-2")
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response["SecretString"])

# 사용 예시
config = get_secret("exchange/blockchain/rpc-config")
rpc_url = config["ethereum_rpc_url"]
# 개인키는 Secrets Manager가 아닌 KMS로 관리
```

---

## 4. 트러블슈팅

### KMS 서명 응답이 Ethereum 형식과 호환 안 됨

**증상**
- KMS에서 받은 서명으로 `eth.sendRawTransaction` 실패

**원인**
- KMS 반환 서명은 DER 인코딩 형식
- Ethereum은 (r, s, v) 형식의 65바이트 서명 필요

**해결 방법**
```python
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

def der_to_eth_sig(der_sig: bytes, is_even_y: bool) -> tuple:
    """DER 서명 → Ethereum (r, s, v)"""
    r, s = decode_dss_signature(der_sig)
    # secp256k1의 경우 s는 낮은 값 사용 (말리어빌리티 방지)
    if s > 0x7FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF5D576E7357A4501DDFE92F46681B20A0:
        s = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141 - s
    v = 27 + (0 if is_even_y else 1)
    return r, s, v
```

---

### 키 로테이션 후 과거 서명 검증 필요

**증상**
- 구 키로 서명된 TX를 새 키로 검증 시도 → 불일치

**원인**
- 서명 검증은 서명 시 사용한 키의 공개키로 해야 함

**해결 방법**
- 로테이션 전 구 키는 `SIGN_VERIFY` → `VERIFY_ONLY`로 상태 변경 (AWS KMS에서는 비활성화)
- 구 공개키를 별도 저장하여 과거 서명 검증에 활용

---

## 5. 모니터링 및 확인

### 5.1 KMS 키 접근 감사

```bash
# AWS CloudTrail에서 KMS 서명 이벤트 조회
aws cloudtrail lookup-events \
  --lookup-attributes AttributeKey=EventName,AttributeValue=Sign \
  --query 'Events[*].{Time:EventTime,User:Username,Key:Resources[0].ResourceName}' \
  --output table
```

### 5.2 키 접근 알림

```yaml
# CloudWatch Alarm: 비정상 시간대 키 사용
- alert: KMSKeyAbnormalAccess
  # CloudTrail → CloudWatch Metrics → Alarm
  description: "KMS 서명 키 비정상 시간대(00:00-06:00 KST) 접근"
  action: "즉시 보안팀 에스컬레이션"
```

---

## 참고 자료

- [AWS KMS secp256k1 지원 문서](https://docs.aws.amazon.com/kms/latest/developerguide/asymmetric-key-specs.html)
- [BIP-32: HD Wallets](https://github.com/bitcoin/bips/blob/master/bip-0032.mediawiki)
- 관련 문서: `docs/security/wallet-security.md`
- 규칙 파일: `rules/security-checklist.md`
