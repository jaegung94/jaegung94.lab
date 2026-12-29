[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# ERC-20 토큰 가이드

## 1. 개요

ERC-20은 Ethereum 블록체인에서 대체 가능한 토큰(Fungible Token)의 표준 인터페이스.
USDT, USDC, DAI 등 대부분의 거래소 취급 토큰이 이 표준을 따름.
거래소 관점에서는 **Transfer 이벤트 로그 파싱**, **decimals 처리**, **Blacklist 주소 체크**가 핵심.

---

## 2. 개념 설명

### 2.1 ERC-20 표준 인터페이스

```solidity
interface IERC20 {
    // 총 발행량
    function totalSupply() external view returns (uint256);

    // 주소 잔액 조회
    function balanceOf(address account) external view returns (uint256);

    // 전송 (호출자가 직접 전송)
    function transfer(address to, uint256 value) external returns (bool);

    // 위임 전송 한도 조회
    function allowance(address owner, address spender) external view returns (uint256);

    // 위임 전송 한도 승인
    function approve(address spender, uint256 value) external returns (bool);

    // 위임 전송 (spender가 owner 대신 전송)
    function transferFrom(address from, address to, uint256 value) external returns (bool);

    // 이벤트
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
}
```

### 2.2 Transfer 이벤트 구조

```
이벤트 로그 (Log):
  address: 토큰 컨트랙트 주소
  topics[0]: 0xddf252ad...  (Transfer 시그니처 keccak256)
  topics[1]: from 주소      (indexed, 32바이트 패딩)
  topics[2]: to 주소        (indexed, 32바이트 패딩)
  data:      전송 금액      (uint256, 32바이트)
```

**파싱 방법**:
```python
# topics[2]에서 to 주소 추출
to_address = "0x" + log["topics"][2].hex()[-40:]  # 마지막 40자 = 20바이트 주소

# data에서 금액 추출
amount_raw = int(log["data"].hex(), 16)
```

### 2.3 Decimals (소수점 자릿수)

> ⚠️ WARNING: decimals를 잘못 처리하면 금액 오류 발생. 특히 DAI(18)와 USDT/USDC(6) 혼동 주의.

```
주요 토큰 decimals:
  USDT (모든 체인): 6
  USDC (모든 체인): 6
  DAI:             18  ← USDT와 다름!
  WBTC:            8
  ETH:             18

금액 변환:
  raw값 1,000,000       → USDT 1.0 (6 decimals)
  raw값 1,000,000,000,000,000,000 → DAI 1.0 (18 decimals)
```

**실수 사례**: USDT $1,000 출금 시 `10^18` 대신 `10^6` 사용해야 함.
`10^18`을 사용하면 $1,000,000,000,000 출금 시도 → 잔고 부족 오류 또는 이상 출금.

### 2.4 USDT vs USDC 주요 차이

| 항목 | USDT (Tether) | USDC (Circle) |
|------|---------------|---------------|
| 발행사 | Tether Ltd. | Circle Internet |
| 주요 규제 | 제한적 | 미국 규제 준수 |
| Freeze 기능 | isBlackListed() | blacklist() |
| 프록시 구조 | 있음 | 있음 (upgradeable) |
| transfer() 반환값 | 없음 (비표준!) | 있음 (bool) |
| 주요 체인 | ETH, TRX, 등 20+ | ETH, L2 중심 |

> ⚠️ WARNING: USDT는 `transfer()` 반환값이 없음. 표준 ERC-20 ABI로 처리하면 오류 발생.

---

## 3. 실습 / 코드 예제

### 3.1 ERC-20 잔액 조회

```python
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("<RPC_URL>"))

ERC20_ABI = [
    {"name": "balanceOf", "type": "function",
     "inputs": [{"name": "account", "type": "address"}],
     "outputs": [{"name": "", "type": "uint256"}],
     "stateMutability": "view"},
    {"name": "decimals", "type": "function",
     "inputs": [],
     "outputs": [{"name": "", "type": "uint8"}],
     "stateMutability": "view"},
]

# USDT (Ethereum Mainnet)
USDT_ADDRESS = Web3.to_checksum_address("0xdAC17F958D2ee523a2206206994597C13D831ec7")
USDT_DECIMALS = 6  # 상수로 관리 (런타임 조회 금지)

usdt = w3.eth.contract(address=USDT_ADDRESS, abi=ERC20_ABI)

raw_balance = usdt.functions.balanceOf(Web3.to_checksum_address("<HOT_WALLET_ADDRESS>")).call()
balance = raw_balance / 10 ** USDT_DECIMALS
print(f"Hot Wallet USDT 잔고: {balance:,.2f} USDT")
```

### 3.2 Decimals 변환 유틸리티

```python
from decimal import Decimal

TOKEN_DECIMALS = {
    "ETH":  18,
    "BTC":  8,
    "USDT": 6,
    "USDC": 6,
    "DAI":  18,
    "WBTC": 8,
}

def to_raw(amount: float, token: str) -> int:
    """사람이 읽는 금액 → 컨트랙트 raw값 (정밀도 손실 방지)"""
    decimals = TOKEN_DECIMALS[token]
    return int(Decimal(str(amount)) * Decimal(10 ** decimals))

def from_raw(raw: int, token: str) -> float:
    """컨트랙트 raw값 → 사람이 읽는 금액"""
    decimals = TOKEN_DECIMALS[token]
    return raw / 10 ** decimals

# 테스트
assert to_raw(1000.0, "USDT") == 1_000_000_000   # 1000 × 10^6
assert to_raw(1.0, "DAI") == 10**18               # 1 × 10^18
assert from_raw(1_000_000, "USDC") == 1.0         # 1,000,000 → 1 USDC
```

### 3.3 Blacklist (동결) 주소 체크

```python
# USDT Blacklist 체크
USDT_ABI_BLACKLIST = [
    {"name": "isBlackListed", "type": "function",
     "inputs": [{"name": "_maker", "type": "address"}],
     "outputs": [{"name": "", "type": "bool"}],
     "stateMutability": "view"},
]

usdt_bl = w3.eth.contract(address=USDT_ADDRESS, abi=USDT_ABI_BLACKLIST)

def check_blacklist(token_contract, address: str) -> bool:
    """출금/입금 전 동결 주소 여부 확인"""
    checksum_addr = Web3.to_checksum_address(address)
    return token_contract.functions.isBlackListed(checksum_addr).call()

# 출금 전 반드시 체크
withdrawal_address = "<USER_ADDRESS>"
if check_blacklist(usdt_bl, withdrawal_address):
    raise ValueError(f"동결된 주소: {withdrawal_address} — 출금 불가")
```

### 3.4 ERC-20 출금 (Hot Wallet에서)

```python
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("<RPC_URL>"))

USDC_TRANSFER_ABI = [
    {"name": "transfer", "type": "function",
     "inputs": [{"name": "to", "type": "address"},
                {"name": "value", "type": "uint256"}],
     "outputs": [{"name": "", "type": "bool"}],
     "stateMutability": "nonpayable"},
]

USDC_ADDRESS = Web3.to_checksum_address("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48")
usdc = w3.eth.contract(address=USDC_ADDRESS, abi=USDC_TRANSFER_ABI)

HOT_WALLET = Web3.to_checksum_address("<HOT_WALLET_ADDRESS>")
RECIPIENT  = Web3.to_checksum_address("<RECIPIENT_ADDRESS>")
AMOUNT_USDC = 100.0  # 100 USDC

# Blacklist 체크 먼저 (USDC도 Blacklist 있음)
# if is_blacklisted(RECIPIENT): raise ...

# Nonce는 항상 온체인에서 조회
nonce = w3.eth.get_transaction_count(HOT_WALLET, "pending")

# EIP-1559 가스비 설정
base_fee = w3.eth.get_block("latest")["baseFeePerGas"]
max_fee = int(base_fee * 1.5)   # baseFee의 1.5배 버퍼
priority_fee = w3.to_wei(2, "gwei")

tx = usdc.functions.transfer(
    RECIPIENT,
    to_raw(AMOUNT_USDC, "USDC"),
).build_transaction({
    "from": HOT_WALLET,
    "nonce": nonce,
    "gas": 100_000,
    "maxFeePerGas": max_fee,
    "maxPriorityFeePerGas": priority_fee,
    "chainId": 1,  # Ethereum Mainnet
})

# 서명은 KMS에서 처리 (개인키 직접 사용 금지)
# signed_tx = kms.sign(tx)
# tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
```

---

## 4. 트러블슈팅

### USDT `transfer()` 호출 시 ABI 디코딩 오류

**증상**
```
Error: could not decode result data (could not decode value of type bool)
```

**원인**
- USDT는 표준 ERC-20과 달리 `transfer()` 함수가 반환값 없음
- 표준 ERC-20 ABI로 반환값 디코딩 시도 시 오류 발생

**해결 방법**
```python
# USDT 전용 ABI (반환값 없음)
USDT_ABI = [
    {"name": "transfer", "type": "function",
     "inputs": [{"name": "_to", "type": "address"},
                {"name": "_value", "type": "uint256"}],
     "outputs": [],  # 반환값 없음
     "stateMutability": "nonpayable"},
]
```

---

### ERC-20 이벤트 로그 누락

**증상**
- 특정 블록의 ERC-20 입금이 스캐너에 잡히지 않음

**원인**
- `eth_getLogs` 호출 시 `fromBlock`/`toBlock` 범위가 너무 넓으면 RPC 노드가 결과 제한

**해결 방법**
```python
# 한 번에 최대 2000블록씩 나눠서 조회
BATCH_SIZE = 2000

def get_logs_batched(from_block: int, to_block: int, **kwargs) -> list:
    all_logs = []
    for start in range(from_block, to_block + 1, BATCH_SIZE):
        end = min(start + BATCH_SIZE - 1, to_block)
        logs = w3.eth.get_logs({"fromBlock": start, "toBlock": end, **kwargs})
        all_logs.extend(logs)
    return all_logs
```

---

### `decimals` 런타임 조회 성능 이슈

**증상**
- 대량 입금 처리 시 속도 저하

**원인**
- 매 트랜잭션마다 `decimals()` RPC 호출 → 병목

**해결 방법**
```python
# 상수로 미리 정의 (런타임 조회 금지)
TOKEN_DECIMALS = {"USDT": 6, "USDC": 6, "DAI": 18}
```

---

## 5. 모니터링 및 확인

### 5.1 컨트랙트 직접 조회

```bash
# USDT Ethereum Mainnet 잔액 조회 (curl)
# balanceOf(address) = 0x70a08231 + 주소 32바이트 패딩
curl -s -X POST -H "Content-Type: application/json" \
  --data '{
    "jsonrpc":"2.0",
    "method":"eth_call",
    "params":[{
      "to":"0xdAC17F958D2ee523a2206206994597C13D831ec7",
      "data":"0x70a08231000000000000000000000000<ADDRESS_WITHOUT_0x>"
    },"latest"],"id":1}' \
  http://localhost:8545 | jq -r '.result' | xargs printf '%d\n'
```

### 5.2 Prometheus: Hot Wallet 잔고 알림

```yaml
groups:
  - name: erc20_hot_wallet
    rules:
      - alert: USDTHotWalletLow
        expr: hot_wallet_balance{token="USDT", chain="ethereum"} < 100000
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Ethereum USDT Hot Wallet 잔고 부족: {{ $value }} USDT"
          action: "Cold Wallet → Hot Wallet 충전 필요"

      - alert: USDCHotWalletLow
        expr: hot_wallet_balance{token="USDC"} < 50000
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "USDC Hot Wallet 잔고 {{ $value }} USDC"
```

---

## 참고 자료

- [ERC-20 Token Standard (EIP-20)](https://eips.ethereum.org/EIPS/eip-20)
- [USDT 컨트랙트 (Etherscan)](https://etherscan.io/address/0xdac17f958d2ee523a2206206994597c13d831ec7)
- 관련 문서: `docs/exchange-ops/deposit-detection.md`
- 관련 문서: `docs/tokens-and-defi/stablecoin-overview.md`
