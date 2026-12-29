[jaegung94.lab](../../../../README.md) / [Infrastructure](../../../infrastructure/README.md) / [네트워크와 서버](../../README.md) / [NGINX](../README.md)

# Nginx Docs

Nginx 학습 문서는 목적별 폴더로 나누고, 파일 번호로 전체 읽는 순서를 유지합니다.

## 번호 규칙

- 폴더 번호: 학습 목적별 영역의 권장 진행 순서
- 파일 번호: 전체 커리큘럼에서의 문서 순서
- 파일명 형식: `{번호}_{주제}.md`

예: [02-configuration/17_rewrite_redirect.md](02-configuration/17_rewrite_redirect.md)는 설정 영역의 문서이고, 전체 순서에서는 17번째입니다.

## 목적별 폴더

| 폴더 | 내용 |
|------|------|
| [01-foundations/](01-foundations/) | 설치, Master/Worker 구조, 이벤트 처리 |
| [02-configuration/](02-configuration/) | nginx.conf 구조, context, server/location, 변수, rewrite, 자주 쓰는 모듈 |
| [03-proxy-routing/](03-proxy-routing/) | upstream, reverse proxy, FastCGI, WebSocket, TCP/UDP stream |
| [04-security/](04-security/) | TLS, 보안 헤더, rate limiting |
| [05-performance/](05-performance/) | 캐싱, gzip, OS/Nginx 튜닝 |
| [06-operations/](06-operations/) | 로깅, 모니터링, 설정 분리, 부하 대응, 배포, 업그레이드 |

처음 읽을 문서는 [01. Nginx 설치 및 업그레이드](01-foundations/01_installation.md)입니다.

## 전체 읽기 순서

1. [Nginx 설치 및 업그레이드](01-foundations/01_installation.md)
2. [Nginx 아키텍처](01-foundations/02_architecture.md)
3. [nginx.conf 구조와 Context 계층](02-configuration/03_config_structure.md)
4. [Core 지시어](02-configuration/04_core_directives.md)
5. [Events 모듈](01-foundations/05_events_module.md)
6. [HTTP 모듈](02-configuration/06_http_module.md)
7. [Server 블록](02-configuration/07_server_blocks.md)
8. [Location 블록](02-configuration/08_location_blocks.md)
9. [Upstream & 로드밸런싱](03-proxy-routing/09_upstream.md)
10. [Reverse Proxy](03-proxy-routing/10_proxy.md)
11. [SSL/TLS 설정](04-security/11_ssl_tls.md)
12. [캐싱](05-performance/12_caching.md)
13. [로깅](06-operations/13_logging.md)
14. [압축](05-performance/14_gzip.md)
15. [보안](04-security/15_security.md)
16. [Rate Limiting](04-security/16_rate_limiting.md)
17. [Rewrite, Redirect, map](02-configuration/17_rewrite_redirect.md)
18. [FastCGI & PHP-FPM](03-proxy-routing/18_fastcgi_php.md)
19. [WebSocket 프록시](03-proxy-routing/19_websocket.md)
20. [Stream 모듈](03-proxy-routing/20_stream_module.md)
21. [내장 변수](02-configuration/21_variables.md)
22. [성능 튜닝](05-performance/22_performance_tuning.md)
23. [모니터링](06-operations/23_monitoring.md)
24. [실전 성능 최적화와 conf 파일 분리](06-operations/24_practical_tuning_and_split_conf.md)
25. [운영 중 부하 발생 시 대응 방법](06-operations/25_production_overload_response.md)
26. [무중단 배포와 빠른 롤백 운영](06-operations/26_zero_downtime_release.md)
27. [자주 쓰는 Nginx 모듈 정리](02-configuration/27_common_modules.md)
28. [Nginx 업그레이드 절차](06-operations/28_nginx_upgrade.md)

## 운영 중심으로 볼 문서

- [24. 설정 분리와 운영 튜닝](06-operations/24_practical_tuning_and_split_conf.md)
- [25. 운영 중 부하 발생 시 대응 방법](06-operations/25_production_overload_response.md)
- [26. 무중단 배포와 빠른 롤백 운영](06-operations/26_zero_downtime_release.md)
- [28. Nginx 업그레이드 절차](06-operations/28_nginx_upgrade.md)
