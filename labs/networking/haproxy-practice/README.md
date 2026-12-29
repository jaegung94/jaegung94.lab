[jaegung94.lab](../../../README.md) / [Infrastructure](../../infrastructure/README.md) / [네트워크와 서버](../README.md)

# HAProxy

[백엔드 상태 검사](docs/04-load-balancing/09_health_checks.md)가 실패할 때 서버가 요청 분산 대상에서 빠지는 조건과 복귀 조건을 확인합니다.

[전체 문서](docs/README.md) · [HAProxy 설치](docs/01-installation/01_installation_AL2023.md) · [실습 자료](ops/README.md) · [AI 작업 지침](assistant-guide.md)

## 빠른 명령

```bash
haproxy -c -f /etc/haproxy/haproxy.cfg
systemctl reload haproxy
systemctl restart haproxy
```
