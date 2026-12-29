[jaegung94.lab](../../../README.md) / [네트워크와 서버](../README.md)

# HAProxy

> **첫 질문**　[응답이 없는 서버를 어떻게 감지할까?](docs/04-load-balancing/09_health_checks.md)

HAProxy를 설치하고 운영하기 위한 개인 학습 공간입니다.

## 시작하기

- [문서 목차](docs/README.md)
- [첫 문서](docs/01-installation/01_installation_AL2023.md)
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | 설치, 설정, 라우팅, 로드밸런싱, 보안, 성능, 운영 문서 |
| [ops/](ops/README.md) | 설정 예시, 프로젝트 메모리 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 빠른 명령

```bash
haproxy -c -f /etc/haproxy/haproxy.cfg
systemctl reload haproxy
systemctl restart haproxy
```
