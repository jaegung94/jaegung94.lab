[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 가스비 관리 (Gas Fee Management) 가이드

## 1. 개요

거래소 출금의 가스비는 사용자 경험과 수익성 모두에 직접적으로 영향을 줌.
EIP-1559(Ethereum) 도입 이후 `baseFee`가 자동 조정되므로, 동적 가스비 전략이 필수.
너무 낮으면 TX 정체, 너무 높으면 거래소 비용 과다 — 실시간 `baseFee` 추적 기반 전략 필요.

---

## 2. 개념 설명

### 2.1 EIP-1559 가스비 구조

```
TX 수수료 = (baseFee + priorityFee) × gasUsed

baseFee:
  - 프로토콜이 자동 결정 (블록 사용률에 따라 조정)
  - 블록 사용률 > 50% → baseFee 증가 (최대 12.5%/블록)
  - 블록 사용률 < 50% → baseFee 감소
  - 소각(Burn)됨 → 검증자 수입 아님

priorityFee (tip):
  - 사용자가 직접 설정
  - 검증자에게 지급 (블록 포함 인센티브)

maxFeePerGas:
  - 사용자가 허용하는 최대 총 수수료
  - 실제 수수료: min(baseFee + priorityFee, maxFeePerGas)
  - maxFeePerGas < baseFee 이면 TX 처리 불가 (Stuck)
```

### 2.2 baseFee 변동 패턴

```
baseFee 급등 시나리오:
  NFT 민팅, 대형 DeFi 이벤트 → 블록 사용률 100%
  → baseFee가 분당 최대 75% 급등 가능

출금 전략:
  maxFeePerGas = 현재 baseFee × 1.5   (급등 버퍼)
  priorityFee  = 1~5 Gwei              (빠른 처리)
```

### 2.3 체인별 가스비 모델 비교

| 체인 | 가스비 모델 | 특징 |
|------|------------|------|
| Ethereum | EIP-1559 | baseFee 소각, 변동폭 큼 |
| Arbitrum | EIP-1559 유사 | L1 데이터 비용 추가 |
| Tron | Energy 모델 | TRX 스테이킹으로 Energy 획득 → 저렴 |
| Bitcoin | sat/vByte | TX 크기 기반, 고정 가격 없음 |

### 2.4 가스 한도 (gasLimit)

| TX 유형 | 기본 가스 |
|---------|---------|
| ETH 전송 | 21,000 |
| ERC-20 transfer | ~65,000 |
| ERC-20 (USDT) | ~55,000~100,000 (비표준) |
| Gnosis Safe 출금 | ~150,000+ |

---

## 3. 실습 / 코드 예제

### 3.1 실시간 baseFee 조회 및 전략 적용

```python
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("<RPC_URL>"))

def get_gas_params(speed: str = "normal") -> dict:
    """
    EIP-1559 가스비 파라미터 계산
    speed: "slow" | "normal" | "fast"
    """
    block = w3.eth.get_block("latest")
    base_fee = block["baseFeePerGas"]

    priority_fees = {
        "slow":   w3.to_wei(1, "gwei"),
        "normal": w3.to_wei(2, "gwei"),
        "fast":   w3.to_wei(5, "gwei"),
    }
    priority_fee = priority_fees[speed]

    # maxFeePerGas = baseFee의 N배 + priorityFee
    multipliers = {"slow": 1.2, "normal": 1.5, "fast": 2.0}
    max_fee = int(base_fee * multipliers[speed]) + priority_fee

    return {
        "maxFeePerGas": max_fee,
        "maxPriorityFeePerGas": priority_fee,
        "base_fee_gwei": w3.from_wei(base_fee, "gwei"),
    }

# 사용 예시
params = get_gas_params("normal")
print(f"baseFee: {params['base_fee_gwei']} Gwei")
print(f"maxFeePerGas: {w3.from_wei(params['maxFeePerGas'], 'gwei')} Gwei")
```

### 3.2 가스비 오라클 (외부 API) 연동

```python
import requests

def get_gas_from_oracle() -> dict:
    """Etherscan 가스 오라클 (무료 API)"""
    url = "https://api.etherscan.io/api"
    params = {
        "module": "gastracker",
        "action": "gasoracle",
        "apikey": "<ETHERSCAN_API_KEY>",
    }
    r = requests.get(url, params=params)
    data = r.json()["result"]

    return {
        "slow_gwei":   float(data["SafeGasPrice"]),
        "normal_gwei": float(data["ProposeGasPrice"]),
        "fast_gwei":   float(data["FastGasPrice"]),
        "base_fee_gwei": float(data["suggestBaseFee"]),
    }

# 사용
oracle = get_gas_from_oracle()
print(f"현재 baseFee: {oracle['base_fee_gwei']} Gwei")
print(f"빠른 처리:    {oracle['fast_gwei']} Gwei")
```

### 3.3 네트워크 혼잡 시 출금 지연 처리

```python
MAX_GAS_PRICE_GWEI = 100  # 출금 허용 최대 가스가 (100 Gwei)

def should_delay_withdrawal() -> bool:
    """가스비가 임계값 초과 시 출금 지연"""
    params = get_gas_params("normal")
    current_gwei = float(w3.from_wei(params["maxFeePerGas"], "gwei"))

    if current_gwei > MAX_GAS_PRICE_GWEI:
        print(f"⚠️  가스비 임계값 초과 ({current_gwei:.1f} Gwei > {MAX_GAS_PRICE_GWEI} Gwei)")
        print("출금을 잠시 지연합니다...")
        return True
    return False

# 출금 전 체크
if not should_delay_withdrawal():
    process_withdrawal(...)
```

### 3.4 Bitcoin 수수료 추정

```bash
# 다음 블록 포함 예상 수수료 (BTC/kB)
bitcoin-cli estimatesmartfee 1 | jq '.feerate'

# 응답 예시: {"feerate": 0.00012345, "blocks": 1}
# sat/vByte 변환: feerate × 100000
```

```python
import subprocess, json

def get_btc_fee_rate(target_blocks: int = 1) -> float:
    """Bitcoin 수수료 추정 (sat/vByte)"""
    result = subprocess.run(
        ["bitcoin-cli", "estimatesmartfee", str(target_blocks)],
        capture_output=True, text=True,
    )
    data = json.loads(result.stdout)
    fee_rate_btc_per_kb = data["feerate"]
    # BTC/kB → sat/vByte 변환
    return fee_rate_btc_per_kb * 100000
```

---

## 4. 트러블슈팅

### 출금 TX가 Stuck 상태 (gasPrice 부족)

**증상**
- TX가 Mempool에서 수십 분~수 시간째 처리 안 됨

**원인**
- 설정한 `maxFeePerGas`가 현재 `baseFee`보다 낮음

**진단 명령어**
```python
current_base = w3.eth.get_block("latest")["baseFeePerGas"]
print(f"현재 baseFee: {w3.from_wei(current_base, 'gwei')} Gwei")

# 내 TX의 maxFeePerGas 확인
tx = w3.eth.get_transaction("<TX_HASH>")
print(f"TX maxFeePerGas: {w3.from_wei(tx['maxFeePerGas'], 'gwei')} Gwei")
```

**해결 방법**
```python
# 동일 Nonce로 더 높은 가스비 TX 재전송 (원래 TX 교체)
# maxFeePerGas를 현재 baseFee의 2배로 설정
replacement_max_fee = int(current_base * 2.0) + w3.to_wei(5, "gwei")
```

---

### ERC-20 가스 한도 부족

**증상**
- ERC-20 transfer TX 실행 실패, `out of gas`

**원인**
- `gasLimit`을 ETH 전송(21,000)으로 설정

**해결 방법**
```python
# ERC-20 전송 가스 한도
GAS_LIMITS = {
    "ETH_TRANSFER": 21_000,
    "ERC20_TRANSFER": 100_000,  # USDT 등 비표준 포함 여유분
    "SAFE_MULTISIG": 200_000,
}

tx = usdc.functions.transfer(...).build_transaction({
    "gas": GAS_LIMITS["ERC20_TRANSFER"],
    ...
})
```

---

## 5. 모니터링 및 확인

### 5.1 가스비 추이 모니터링

```python
# Prometheus Gauge로 실시간 baseFee 푸시
from prometheus_client import Gauge, push_to_gateway, CollectorRegistry

registry = CollectorRegistry()
gas_gauge = Gauge("ethereum_base_fee_gwei", "Current baseFee in Gwei", registry=registry)

def monitor_gas():
    while True:
        base_fee = w3.eth.get_block("latest")["baseFeePerGas"]
        base_fee_gwei = float(w3.from_wei(base_fee, "gwei"))
        gas_gauge.set(base_fee_gwei)
        push_to_gateway("<PUSHGATEWAY_URL>", job="gas_monitor", registry=registry)
        time.sleep(15)
```

### 5.2 Prometheus 알림

```yaml
- alert: GasFeeTooHigh
  expr: ethereum_base_fee_gwei > 100
  for: 10m
  labels:
    severity: warning
  annotations:
    summary: "Ethereum baseFee {{ $value }} Gwei — 출금 지연 고려"

- alert: StuckWithdrawal
  expr: withdrawal_pending_age_seconds > 1800
  for: 0m
  labels:
    severity: critical
  annotations:
    summary: "출금 TX 30분 이상 Pending — 가스비 인상 필요"
```

---

## 참고 자료

- [EIP-1559 명세](https://eips.ethereum.org/EIPS/eip-1559)
- [Etherscan Gas Tracker](https://etherscan.io/gastracker)
- 관련 문서: `docs/blockchain-basics/transaction-lifecycle.md`
- 관련 문서: `docs/exchange-ops/withdrawal-management.md`
