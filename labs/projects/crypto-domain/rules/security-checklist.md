# 보안 체크리스트 (Security Checklist)

문서 작성 및 코드 예제에서 보안 항목을 검토할 때 사용하는 체크리스트.

---

## 1. 키 관리 (Key Management)

- [ ] 개인키(Private Key)를 평문으로 저장하지 않음
- [ ] 개인키를 환경 변수에 직접 저장하지 않음 (`.env` 파일도 위험)
- [ ] AWS KMS 또는 HSM을 통해 서명 (키가 외부로 나오지 않음)
- [ ] 키 로테이션 절차 문서화
- [ ] 개인키 백업 — 다중 위치, 암호화 (AES-256 이상)

## 2. RPC 엔드포인트 보안

- [ ] RPC 포트(8545, 18332 등)를 인터넷에 직접 노출하지 않음
- [ ] `--http.addr 0.0.0.0` 설정 시 방화벽 규칙으로 내부망만 허용
- [ ] RPC 인증 토큰 또는 JWT 사용 (Geth v1.10+)
- [ ] HTTP 대신 IPC 소켓 우선 사용 (로컬 서버)

```bash
# ⚠️ 위험한 설정 (절대 프로덕션 사용 금지)
geth --http --http.addr 0.0.0.0 --http.vhosts "*"

# ✅ 안전한 설정 (내부망 제한)
geth --http --http.addr 127.0.0.1  # 또는 VPC 내부 IP
```

## 3. 지갑 아키텍처

- [ ] Hot Wallet은 전체 자산의 5~10% 이내로 유지
- [ ] Cold Wallet은 인터넷과 물리적으로 분리 (Air-gap)
- [ ] 대량 출금(임계값 이상)은 수동 승인 프로세스
- [ ] Multi-sig 적용 (최소 2-of-3 이상 권장)
- [ ] Hot Wallet 잔고 알림 설정 (최저 임계값 미달 시 경고)

## 4. 네트워크 격리

```bash
# iptables 기본 패턴
# RPC는 내부망만 허용
iptables -A INPUT -p tcp --dport 8545 -s 10.0.0.0/8 -j ACCEPT
iptables -A INPUT -p tcp --dport 8545 -j DROP

# P2P 포트는 외부 허용 (필수)
iptables -A INPUT -p tcp --dport 30303 -j ACCEPT  # Ethereum
iptables -A INPUT -p tcp --dport 8333  -j ACCEPT  # Bitcoin
```

- [ ] 노드 서버는 Private Subnet에 배치
- [ ] Bastion Host를 통한 접근만 허용
- [ ] 출금 서버 IP는 화이트리스트로 관리

## 5. 입출금 처리 보안

- [ ] 출금 주소 화이트리스트 검증
- [ ] USDT/USDC 블랙리스트(Freeze) 주소 사전 체크
- [ ] ERC-20 입금 시 Transfer 이벤트 파싱 (TX `to` 주소만 보면 놓침)
- [ ] Confirmation 수 확인 후 입금 처리 (Bitcoin: 3~6, Ethereum: 12~20)
- [ ] Chain Reorg 감지 로직 구현 — 확정된 입금 취소 가능성 대비
- [ ] Nonce 충돌 방지 로직 (중복 출금 방어)

## 6. 코드 예제 보안 검토 항목

문서에 코드 예제 추가 시 반드시 확인:

| 항목 | 확인 내용 |
|------|----------|
| 개인키 노출 | 하드코딩된 개인키 없는지 확인 |
| RPC URL | `<RPC_URL>` 플레이스홀더 사용 여부 |
| 주소 검증 | checksum 주소 사용 여부 |
| Decimals | 토큰별 decimals 상수 사용 여부 |
| 에러 핸들링 | 네트워크 오류 시 재시도 로직 여부 |
| 로깅 | 개인키/서명 데이터를 로그에 출력하지 않는지 |

## 7. 참고: 거래소 해킹 사례와 교훈

| 거래소 | 연도 | 원인 | 교훈 |
|--------|------|------|------|
| Mt. Gox | 2014 | Hot Wallet 개인키 평문 저장 → 탈취 | KMS/HSM 필수, Cold Wallet 비율 확대 |
| Binance | 2019 | API 키 + 2FA 동시 탈취 | 출금 화이트리스트, 이상 거래 탐지 |
| Ronin (Axie) | 2022 | 9개 중 5개 검증자 키 탈취 | 검증자 분산화, 다중 인증 |
| Wormhole | 2022 | 스마트 컨트랙트 서명 검증 버그 | 서명 검증 로직 강화, 감사 |
| Nomad | 2022 | 브릿지 메시지 검증 취약점 | 크로스체인 브릿지 신뢰 위험 |
