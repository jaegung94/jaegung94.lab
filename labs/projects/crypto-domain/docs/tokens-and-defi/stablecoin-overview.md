[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 스테이블코인 개요 (Stablecoin Overview)

## 1. 개요

스테이블코인(Stablecoin)은 달러 등 법정화폐에 가치를 고정(Peg)시킨 암호화폐.
거래소에서 취급하는 자산의 대부분을 차지하며, 입금 처리 로직이 ETH/BTC와 완전히 다름.
USDT와 USDC가 전체 스테이블코인 시장의 80% 이상을 점유하며, 체인별로 컨트랙트 주소와 특성이 다름.

---

## 2. 개념 설명

### 2.1 스테이블코인 분류

| 유형 | 메커니즘 | 예시 | 리스크 |
|------|----------|------|--------|
| 법정화폐 담보 | 실제 달러 보유 | USDT, USDC | 중앙화, 규제 |
| 암호화폐 담보 | ETH 등 초과 담보 | DAI | 담보 가격 급락 |
| 알고리즘 | 무담보 알고리즘 | (UST → 붕괴) | 디페깅 위험 |
| 하이브리드 | 부분 담보 + 알고리즘 | FRAX | 복잡성 |

### 2.2 USDT vs USDC 핵심 비교

| 항목 | USDT (Tether) | USDC (Circle) |
|------|---------------|---------------|
| 발행사 | Tether Limited (홍콩) | Circle Internet (미국) |
| 규제 | 제한적 | 미국 규제 준수 (MSB 라이선스) |
| 준비금 공개 | 분기별 보고서 | 월간 감사 (Big 4) |
| 지원 체인 수 | 20+ | 15+ |
| Tron 도미넌스 | 높음 (~50% 이상) | 낮음 |
| Decimals | 6 (모든 체인) | 6 (모든 체인) |
| transfer() 반환값 | 없음 (비표준!) | 있음 (bool) |
| Freeze 기능 | isBlackListed() | blacklist() |
| 시가총액 (2025) | ~1400억 달러 | ~430억 달러 |

### 2.3 체인별 USDT 컨트랙트

| 체인 | 컨트랙트 주소 | 특이사항 |
|------|--------------|---------|
| Ethereum | `0xdAC17F958D2ee523a2206206994597C13D831ec7` | 표준 ERC-20 |
| Tron | `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t` | TRC-20, 가스비 저렴 |
| Arbitrum | `0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9` | Bridged |
| Polygon | `0xc2132D05D31c914a87C6611C10748AEb04B58e8F` | Bridged |
| BNB Chain | `0x55d398326f99059fF775485246999027B3197955` | BEP-20 |

> ⚠️ WARNING: 컨트랙트 주소는 체인마다 다름. 잘못된 체인으로 출금 시 자산 손실.

### 2.4 Tron(TRX)에서 USDT가 많은 이유

```
Ethereum USDT 전송 수수료: $5~50 (네트워크 혼잡에 따라)
Tron USDT 전송 수수료:    ~$0.1~1 (Energy 모델)

Tron Energy 모델:
  - TRX를 스테이킹하면 Energy 획득
  - USDT 전송에 약 65,000 Energy 소모
  - Energy 충분하면 무료 전송
  - Energy 부족 시 TRX로 직접 소모
```

거래소 입장에서는 수수료 때문에 Tron USDT 출금 수요가 높음.

### 2.5 Native USDC vs Bridged USDC (Circle의 구분)

```
Native USDC:
  Circle이 직접 해당 체인에서 발행
  CCTP(Cross-Chain Transfer Protocol)로 체인 간 이동 가능
  체인: Ethereum, Arbitrum, Solana, Base 등

Bridged USDC (USDC.e):
  Ethereum USDC를 브릿지로 래핑
  Circle의 직접 보증 없음
  체인: 일부 구버전 L2
```

---

## 3. 실습 / 코드 예제

### 3.1 멀티체인 USDT 잔고 조회

```python
from web3 import Web3

USDT_CONTRACTS = {
    "ethereum": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
    "arbitrum": "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9",
    "polygon":  "0xc2132D05D31c914a87C6611C10748AEb04B58e8F",
}

BALANCE_ABI = [{"name": "balanceOf", "type": "function",
                "inputs": [{"name": "a", "type": "address"}],
                "outputs": [{"name": "", "type": "uint256"}],
                "stateMutability": "view"}]

def get_usdt_balances(rpc_urls: dict, wallet: str) -> dict:
    results = {}
    for chain, rpc in rpc_urls.items():
        w3 = Web3(Web3.HTTPProvider(rpc))
        contract = w3.eth.contract(
            address=Web3.to_checksum_address(USDT_CONTRACTS[chain]),
            abi=BALANCE_ABI,
        )
        raw = contract.functions.balanceOf(Web3.to_checksum_address(wallet)).call()
        results[chain] = raw / 10 ** 6  # USDT: 6 decimals
    return results
```

### 3.2 Blacklist 일괄 체크

```python
BLACKLIST_ABI = [
    {"name": "isBlackListed", "type": "function",
     "inputs": [{"name": "_maker", "type": "address"}],
     "outputs": [{"name": "", "type": "bool"}],
     "stateMutability": "view"},
]

def batch_blacklist_check(addresses: list[str], w3, usdt_address: str) -> dict:
    """출금 처리 전 동결 주소 일괄 확인"""
    usdt = w3.eth.contract(
        address=Web3.to_checksum_address(usdt_address),
        abi=BLACKLIST_ABI,
    )
    results = {}
    for addr in addresses:
        checksum = Web3.to_checksum_address(addr)
        results[addr] = usdt.functions.isBlackListed(checksum).call()
    return results
```

---

## 4. 트러블슈팅

### USDT transfer() 반환값 디코딩 오류

**증상**
- 표준 ERC-20 ABI로 USDT transfer 처리 시 오류

**원인**
- USDT는 `transfer()` 반환값 없음 (ERC-20 표준 위반)

**해결 방법**
```python
# USDT 전용 ABI (반환값 outputs=[] 로 설정)
USDT_ABI = [{"name": "transfer", "type": "function",
             "inputs": [{"name": "_to", "type": "address"},
                        {"name": "_value", "type": "uint256"}],
             "outputs": [],  # ← 반환값 없음
             "stateMutability": "nonpayable"}]
```

---

### 잘못된 체인으로 USDT 출금

**증상**
- 사용자가 Ethereum USDT를 요청했는데 Tron으로 출금됨

**원인**
- 출금 코드에서 체인 검증 없이 컨트랙트 주소만 사용

**해결 방법**
```python
# 출금 처리 시 체인 + 컨트랙트 주소 교차 검증
VALID_TOKENS = {
    ("ethereum", "USDT"): "0xdAC17F958D2ee523a2206206994597C13D831ec7",
    ("arbitrum", "USDT"): "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9",
}

def validate_withdrawal(chain: str, token: str, contract_addr: str) -> bool:
    expected = VALID_TOKENS.get((chain, token))
    return expected and expected.lower() == contract_addr.lower()
```

---

## 5. 모니터링 및 확인

### 5.1 스테이블코인 Depeg 감지

```python
import requests

def check_usdt_peg() -> float:
    """Binance API로 USDT/USD 가격 확인"""
    r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=USDTBUSD")
    price = float(r.json()["price"])
    if abs(price - 1.0) > 0.005:  # 0.5% 이상 디페깅
        print(f"⚠️  USDT Depeg 감지: ${price:.4f}")
    return price
```

### 5.2 Prometheus 알림

```yaml
- alert: StablecoinDepeg
  expr: abs(stablecoin_price{token="USDT"} - 1.0) > 0.01
  for: 5m
  labels:
    severity: critical
  annotations:
    summary: "USDT 1% 이상 Depeg: {{ $value }}"
```

---

## 참고 자료

- [Tether 공식 사이트 (USDT)](https://tether.to/)
- [Circle 공식 사이트 (USDC)](https://www.circle.com/usdc)
- 관련 문서: `docs/tokens-and-defi/erc20-guide.md`
- 관련 문서: `docs/exchange-ops/deposit-detection.md`
