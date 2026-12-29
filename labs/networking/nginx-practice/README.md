[jaegung94.lab](../../../README.md) / [Infrastructure](../../infrastructure/README.md) / [네트워크와 서버](../README.md)

# NGINX

Amazon Linux 2023에 NGINX를 설치하고 [리버스 프록시](docs/03-proxy-routing/10_proxy.md)를 통해 백엔드로 전달되는 요청 경로와 헤더를 확인합니다.

[설치와 업그레이드](docs/01-foundations/01_installation.md) · [전체 문서](docs/README.md)

## 작업별 문서

| 경로 | 내용 |
|------|------|
| [docs/01-foundations/](docs/01-foundations/) | 설치, Master/Worker 구조, 이벤트 처리 |
| [docs/02-configuration/](docs/02-configuration/) | nginx.conf 구조, context, server/location, 변수, rewrite, 공통 모듈 |
| [docs/03-proxy-routing/](docs/03-proxy-routing/) | upstream, reverse proxy, FastCGI, WebSocket, TCP/UDP stream |
| [docs/04-security/](docs/04-security/) | TLS, 보안 헤더, rate limiting |
| [docs/05-performance/](docs/05-performance/) | 캐싱, gzip, OS/Nginx 튜닝 |
| [docs/06-operations/](docs/06-operations/) | 로깅, 모니터링, 설정 분리, 부하 대응, 배포, 업그레이드 |
| [ops/](ops/README.md) | 운영 스크립트, 설정 예시, 리팩터링 도구, 프로젝트 메모리 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 빠른 명령

```bash
nginx -t
systemctl reload nginx
systemctl restart nginx
```
