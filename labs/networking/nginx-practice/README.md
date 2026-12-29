[jaegung94.lab](../../../README.md) / [네트워크와 서버](../README.md)

# NGINX

> **첫 질문**　[요청 경로가 프록시를 지나면서 어떻게 바뀔까?](docs/03-proxy-routing/10_proxy.md)

Amazon Linux 2023 환경을 기준으로 Nginx 설치, 설정, 프록시, 보안, 성능, 운영을 정리한 학습 공간입니다.

## 시작하기

| 목적 | 위치 |
|------|------|
| 처음 읽기 | [01. Nginx 설치 및 업그레이드](docs/01-foundations/01_installation.md) |
| 전체 문서 지도 | [docs/README.md](docs/README.md) |
| 운영 보조 자료 | [ops/README.md](ops/README.md) |
| AI 작업 지침 | [원본 작업 가이드](assistant-guide.md) |

## 문서 번호 규칙

[docs/](docs/README.md) 아래 폴더 번호는 학습 목적별 영역의 권장 진행 순서이고, 문서 파일 번호는 전체 커리큘럼의 읽는 순서입니다.

예를 들어 `02-configuration/17_rewrite_redirect.md`는 설정 영역에 속하지만, 전체 학습 순서에서는 17번째 문서입니다.

## 구조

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
