[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 거래소 지갑 아키텍처 가이드

## 1. 개요

거래소 지갑 아키텍처는 사용자 자산을 안전하게 보관하고 빠르게 처리하는 핵심 인프라.
Hot(온라인)/Warm(반온라인)/Cold(오프라인) 계층 구조로 보안과 운영성을 균형 있게 유지.
입금 Sweep, 출금 처리, 잔고 리밸런싱 자동화가 효율적인 거래소 운영의 핵심.

---

## 2. 개념 설명

### 2.1 전체 지갑 흐름

```
[사용자]
   │ 입금
   ▼
[입금 주소 (1인 1주소 또는 Memo 방식)]
   │
   │ Sweep (자동, 임계값 초과 시)
   ▼
[Hot Wallet]  ─────────────────────▶ [사용자 출금]
   │                                  (자동 서명, KMS)
   │ 임계값 초과 시 자동 이체
   ▼
[Warm Wallet]
   │
   │ 운영팀 승인 후 수동 이체
   ▼
[Cold Wallet]  (Air-gap, 오프라인 서명)
```

### 2.2 입금 주소 관리 방식

| 방식 | 설명 | 장단점 |
|------|------|--------|
| 1인 1주소 | 사용자마다 고유 주소 생성 | 추적 쉬움 / 주소 관리 부담 |
| Memo/Tag | 공유 주소 + 메모 필드로 구분 | 단순 / Memo 누락 시 입금 처리 어려움 |
| HD Wallet | BIP-44 경로에서 파생 주소 생성 | 확장성 좋음 / 마스터 키 보안 중요 |

**Ethereum**: 1인 1주소 (HD Wallet 파생)
**Ripple/Stellar**: 공유 주소 + Tag/Memo
**Bitcoin**: 1인 1주소 또는 xpub 파생

### 2.3 Sweep 전략

입금 주소에 쌓인 자산을 Hot Wallet으로 통합:

```python
# Sweep 트리거 조건
if deposit_address_balance > SWEEP_THRESHOLD:
    sweep_to_hot_wallet(from_address, hot_wallet_address)

# 이더리움: ETH Sweep
SWEEP_THRESHOLD_ETH = 0.1  # 0.1 ETH 이상 쌓이면 Sweep

# 이슈: ERC-20 Sweep 시 가스비용 ETH 필요
# → 입금 주소에 가스비용 ETH를 미리 전송 (Gas Station 패턴)
```

### 2.4 Nonce 관리 (Ethereum)

```
출금 서버에서 Nonce를 원자적으로 할당해야 중복/충돌 방지:

잘못된 방법:
  Thread A: get_nonce() = 5 → TX(nonce=5) 생성
  Thread B: get_nonce() = 5 → TX(nonce=5) 생성 ← 충돌!

올바른 방법:
  DB/Redis에서 atomic increment로 Nonce 할당
  또는 직렬화된 출금 큐로 처리
```

---

## 3. 실습 / 코드 예제

### 3.1 HD Wallet에서 입금 주소 파생 (Python)

```python
from eth_account import Account
from eth_account.hdaccount import generate_mnemonic

# ⚠️ 마스터 니모닉은 반드시 HSM/Vault에 보관
# MASTER_MNEMONIC = "..." ← 절대 하드코딩 금지

Account.enable_unaudited_hdwallet_features()

def derive_deposit_address(master_mnemonic: str, user_id: int) -> str:
    """
    BIP-44 경로: m/44'/60'/0'/0/{user_id}
    user_id별 고유 입금 주소 파생
    """
    path = f"m/44'/60'/0'/0/{user_id}"
    account = Account.from_mnemonic(master_mnemonic, account_path=path)
    return account.address

# 사용 (마스터 니모닉은 Vault에서 런타임에 조회)
# address = derive_deposit_address(vault.get_mnemonic(), user_id=1001)
```

### 3.2 ETH Sweep 자동화

```python
from web3 import Web3
from decimal import Decimal

w3 = Web3(Web3.HTTPProvider("<RPC_URL>"))

HOT_WALLET = Web3.to_checksum_address("<HOT_WALLET_ADDRESS>")
SWEEP_THRESHOLD = w3.to_wei(0.1, "ether")  # 0.1 ETH

def sweep_eth(deposit_address: str, private_key: str):
    """입금 주소 → Hot Wallet Sweep"""
    balance = w3.eth.get_balance(deposit_address)
    if balance < SWEEP_THRESHOLD:
        return  # 임계값 미달, 스킵

    # 가스비 추정
    gas_price = w3.eth.gas_price
    gas_cost = gas_price * 21000  # ETH 전송 기본 가스

    if balance <= gas_cost:
        return  # 잔고가 가스비보다 적으면 스킵

    amount = balance - gas_cost  # 가스비 제외 전액 Sweep

    nonce = w3.eth.get_transaction_count(deposit_address, "pending")
    tx = {
        "from": deposit_address,
        "to": HOT_WALLET,
        "value": amount,
        "nonce": nonce,
        "gas": 21000,
        "maxFeePerGas": int(gas_price * 1.2),
        "maxPriorityFeePerGas": w3.to_wei(1, "gwei"),
        "chainId": 1,
    }

    signed = w3.eth.account.sign_transaction(tx, private_key)
    tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
    print(f"Sweep TX: {tx_hash.hex()}")
    return tx_hash
```

### 3.3 멀티체인 잔고 모니터링 대시보드

```python
import asyncio
from web3 import AsyncWeb3

# 체인별 RPC 설정
CHAINS = {
    "ethereum": {
        "rpc": "<ETH_RPC_URL>",
        "usdt": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
        "usdc": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
    },
    "arbitrum": {
        "rpc": "<ARB_RPC_URL>",
        "usdt": "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9",
        "usdc": "0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
    },
}

HOT_WALLET = "<HOT_WALLET_ADDRESS>"

ERC20_ABI = [{"name": "balanceOf", "type": "function",
              "inputs": [{"name": "a", "type": "address"}],
              "outputs": [{"name": "", "type": "uint256"}],
              "stateMutability": "view"}]

async def get_chain_balances(chain_name: str, config: dict) -> tuple:
    w3 = AsyncWeb3(AsyncWeb3.AsyncHTTPProvider(config["rpc"]))
    results = {}
    for token in ["usdt", "usdc"]:
        contract = w3.eth.contract(
            address=Web3.to_checksum_address(config[token]),
            abi=ERC20_ABI
        )
        raw = await contract.functions.balanceOf(HOT_WALLET).call()
        results[token.upper()] = raw / 10 ** 6  # USDT/USDC: 6 decimals
    return chain_name, results

async def print_dashboard():
    tasks = [get_chain_balances(name, cfg) for name, cfg in CHAINS.items()]
    results = await asyncio.gather(*tasks)
    print("\n=== Hot Wallet 잔고 대시보드 ===")
    for chain, balances in results:
        for token, amount in balances.items():
            print(f"  {chain:12} {token}: {amount:>15,.2f}")

asyncio.run(print_dashboard())
```

---

## 4. 트러블슈팅

### ERC-20 Sweep 시 가스비 부족

**증상**
- USDT 입금 주소에 USDT는 있는데 Sweep이 안 됨
- "insufficient funds for gas" 오류

**원인**
- ERC-20 전송에는 가스비로 ETH 필요
- 입금 주소에 ETH가 없으면 Sweep 불가

**해결 방법**
```python
# Gas Station 패턴: Sweep 전 소량 ETH 전송
GAS_STATION_ETH = w3.to_wei(0.005, "ether")  # 가스비용 ETH

def fund_for_gas(deposit_address: str):
    """ETH가 없는 입금 주소에 가스비 선충전"""
    balance = w3.eth.get_balance(deposit_address)
    if balance < w3.to_wei(0.001, "ether"):
        # Hot Wallet에서 소량 ETH 전송
        send_eth(HOT_WALLET, deposit_address, GAS_STATION_ETH)
```

---

### Nonce 충돌로 출금 TX 실패

**증상**
- 여러 출금이 동시에 처리되다가 일부 TX 실패
- "nonce too low" 오류

**원인**
- 병렬 출금 처리 시 동일 Nonce 할당

**해결 방법**
```python
# Redis를 이용한 원자적 Nonce 관리
import redis

r = redis.Redis()

def get_next_nonce(wallet_address: str) -> int:
    """원자적 Nonce 할당 (race condition 방지)"""
    key = f"nonce:{wallet_address}"
    # 처음 시작 시 온체인 Nonce로 초기화
    if not r.exists(key):
        onchain_nonce = w3.eth.get_transaction_count(wallet_address, "pending")
        r.set(key, onchain_nonce)
    return int(r.incr(key)) - 1  # 현재값 반환 후 증가
```

---

## 5. 모니터링 및 확인

### 5.1 지갑 잔고 비율 확인

```python
def check_wallet_ratio():
    """Hot/Cold Wallet 비율 점검"""
    hot_balance = get_hot_wallet_balance()    # USD 환산
    total_balance = get_total_balance()       # USD 환산

    hot_ratio = hot_balance / total_balance * 100
    print(f"Hot Wallet 비율: {hot_ratio:.1f}%")

    if hot_ratio > 15:
        print("⚠️  Hot Wallet 비율 15% 초과 — Cold로 이전 필요")
    elif hot_ratio < 3:
        print("⚠️  Hot Wallet 비율 3% 미만 — 출금 처리 지연 가능")
```

### 5.2 Prometheus 알림

```yaml
- alert: SweepFailed
  expr: sweep_failure_total{chain="ethereum"} > 0
  for: 5m
  annotations:
    summary: "입금 주소 Sweep 실패 감지"

- alert: DepositAddressETHLow
  expr: deposit_address_eth_balance < 0.002
  for: 10m
  annotations:
    summary: "입금 주소 가스비 ETH 부족 — Sweep 불가"
```

---

## 참고 자료

- [BIP-44: Multi-Account Hierarchy](https://github.com/bitcoin/bips/blob/master/bip-0044.mediawiki)
- [Gnosis Safe Docs](https://docs.safe.global/)
- 관련 문서: `docs/security/wallet-security.md`
- 관련 문서: `docs/exchange-ops/withdrawal-management.md`
