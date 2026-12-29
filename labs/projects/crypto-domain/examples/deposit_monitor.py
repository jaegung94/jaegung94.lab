"""
거래소 입금 모니터링 스크립트 (Ethereum)
- Sepolia 테스트넷 기준
- 실행: pip install web3 && python deposit_monitor.py
"""

from web3 import Web3
import time
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# 노드 연결
NODE_URL = "http://localhost:8545"
w3 = Web3(Web3.HTTPProvider(NODE_URL))

# 모니터링할 입금 주소 (실제 거래소는 DB에서 조회)
DEPOSIT_ADDRESSES = {
    "0xabc123...".lower(): "user_001",
    "0xdef456...".lower(): "user_002",
}

# 입금 확정에 필요한 Confirmation 수
REQUIRED_CONFIRMATIONS = 12


def wei_to_eth(wei: int) -> float:
    return w3.from_wei(wei, 'ether')


def check_block_for_deposits(block_number: int) -> list:
    """블록 내 입금 트랜잭션을 스캔하고 반환"""
    deposits = []
    try:
        block = w3.eth.get_block(block_number, full_transactions=True)
        for tx in block.transactions:
            to_addr = (tx.get("to") or "").lower()
            if to_addr in DEPOSIT_ADDRESSES:
                deposits.append({
                    "user_id": DEPOSIT_ADDRESSES[to_addr],
                    "tx_hash": tx.hash.hex(),
                    "from": tx["from"],
                    "to": to_addr,
                    "amount_eth": wei_to_eth(tx["value"]),
                    "block_number": block_number,
                })
    except Exception as e:
        logger.error(f"블록 {block_number} 스캔 실패: {e}")
    return deposits


def is_confirmed(tx_block_number: int, current_block: int) -> bool:
    """Confirmation 수 충족 여부 확인"""
    return (current_block - tx_block_number) >= REQUIRED_CONFIRMATIONS


def process_deposit(deposit: dict):
    """입금 확정 처리 (실제 거래소에서는 DB 업데이트)"""
    logger.info(
        f"[입금 확정] user={deposit['user_id']} | "
        f"amount={deposit['amount_eth']:.6f} ETH | "
        f"tx={deposit['tx_hash'][:16]}..."
    )
    # 실제 구현: DB에 입금 완료 기록 + 사용자 잔액 업데이트


def main():
    if not w3.is_connected():
        logger.error("노드에 연결할 수 없습니다.")
        return

    logger.info(f"모니터링 시작 | 체인 ID: {w3.eth.chain_id}")

    # 처리 대기 중인 입금 (블록번호 → 입금 정보)
    pending_deposits: dict[int, list] = {}

    last_block = w3.eth.block_number
    logger.info(f"시작 블록: {last_block}")

    while True:
        try:
            current_block = w3.eth.block_number

            # 새 블록 스캔
            for block_num in range(last_block + 1, current_block + 1):
                deposits = check_block_for_deposits(block_num)
                if deposits:
                    pending_deposits[block_num] = deposits
                    for d in deposits:
                        logger.info(
                            f"[입금 감지] user={d['user_id']} | "
                            f"amount={d['amount_eth']:.6f} ETH | "
                            f"블록={block_num} (확정 대기 중)"
                        )

            # Confirmation 확인 및 확정 처리
            confirmed_blocks = []
            for block_num, deposits in pending_deposits.items():
                if is_confirmed(block_num, current_block):
                    for deposit in deposits:
                        process_deposit(deposit)
                    confirmed_blocks.append(block_num)

            for block_num in confirmed_blocks:
                del pending_deposits[block_num]

            last_block = current_block
            time.sleep(5)

        except KeyboardInterrupt:
            logger.info("모니터링 종료")
            break
        except Exception as e:
            logger.error(f"오류 발생: {e}")
            time.sleep(10)


if __name__ == "__main__":
    main()
