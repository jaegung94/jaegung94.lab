# 블록체인 기술 규칙 (Blockchain Conventions)

코드 예제, 설정 파일, 명령어 작성 시 따라야 할 기술 규칙.

---

## 1. 체인 식별자 표기

| 체인 | 네트워크 | Chain ID | 표기 |
|------|----------|----------|------|
| Ethereum | Mainnet | 1 | `ethereum-mainnet` |
| Ethereum | Sepolia | 11155111 | `ethereum-sepolia` |
| Bitcoin | Mainnet | - | `bitcoin-mainnet` |
| Bitcoin | Testnet4 | - | `bitcoin-testnet` |
| Arbitrum | One | 42161 | `arbitrum-one` |
| Tron | Mainnet | - | `tron-mainnet` |

## 2. 주요 컨트랙트 주소 (항상 체인명 명시)

```
# Ethereum Mainnet
USDT: 0xdAC17F958D2ee523a2206206994597C13D831ec7
USDC: 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
DAI:  0x6B175474E89094C44Da98b954EedeAC495271d0F

# Arbitrum One
USDT: 0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9
USDC: 0xaf88d065e77c8cC2239327C5EDb3A432268e5831

# Tron Mainnet (Base58)
USDT: TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t
```

> ⚠️ WARNING: 컨트랙트 주소는 하드코딩 금지. 환경 변수 또는 설정 파일로 관리.

## 3. Decimals 표준

```python
# 표준 decimals 상수 (런타임 조회 금지 - 성능 이슈)
TOKEN_DECIMALS = {
    "ETH":  18,
    "BTC":  8,
    "USDT": 6,   # 모든 체인 동일
    "USDC": 6,   # 모든 체인 동일
    "DAI":  18,  # 주의! USDT/USDC와 다름
}

def to_raw(amount: float, token: str) -> int:
    return int(amount * 10 ** TOKEN_DECIMALS[token])

def from_raw(raw: int, token: str) -> float:
    return raw / 10 ** TOKEN_DECIMALS[token]
```

## 4. RPC 호출 패턴

### Ethereum JSON-RPC
```bash
# 기본 호출 형식
curl -s -X POST \
  -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"<METHOD>","params":[<PARAMS>],"id":1}' \
  <RPC_URL>

# 응답 파싱 (jq 활용)
curl -s ... | jq '.result'
```

### Bitcoin JSON-RPC
```bash
# 기본 호출 형식
bitcoin-cli -rpcuser=<USER> -rpcpassword=<PASS> -rpcport=<PORT> <COMMAND> [ARGS]

# curl로 직접 호출
curl -s -u <USER>:<PASS> \
  -d '{"method":"<COMMAND>","params":[<ARGS>]}' \
  http://127.0.0.1:<PORT>/
```

## 5. 트랜잭션 이벤트 시그니처

```python
# 자주 사용하는 이벤트 시그니처 (Keccak-256 해시)
TRANSFER_SIG  = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
# Transfer(address indexed from, address indexed to, uint256 value)

APPROVAL_SIG  = "0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925"
# Approval(address indexed owner, address indexed spender, uint256 value)
```

## 6. Python 코드 스타일

```python
# 임포트 순서
from web3 import Web3
from web3.middleware import geth_poa_middleware
import asyncio
from typing import Optional

# Web3 연결
w3 = Web3(Web3.HTTPProvider("<RPC_URL>"))

# PoA 체인 (BSC, Polygon 등) 미들웨어 적용
w3.middleware_onion.inject(geth_poa_middleware, layer=0)

# 주소는 항상 checksum 형식
address = Web3.to_checksum_address("<ADDRESS>")
```

## 7. 명령어 플레이스홀더 형식

| 플레이스홀더 | 의미 |
|-------------|------|
| `<DATADIR>` | 체인 데이터 저장 경로 |
| `<RPC_URL>` | JSON-RPC 엔드포인트 |
| `<CHAIN_ID>` | EVM Chain ID |
| `<CONTRACT_ADDRESS>` | 컨트랙트 주소 |
| `<HOT_WALLET_ADDRESS>` | 거래소 Hot Wallet 주소 |
| `<TX_HASH>` | 트랜잭션 해시 |
| `<BLOCK_NUMBER>` | 블록 번호 |
| `<USER_ADDRESS>` | 사용자 입금 주소 |
