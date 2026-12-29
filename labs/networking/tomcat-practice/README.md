[jaegung94.lab](../../../README.md) / [네트워크와 서버](../README.md)

# Apache Tomcat

> **첫 질문**　[동시에 받을 수 있는 연결 수는 어디서 정할까?](docs/02-architecture-runtime/08_connector.md)

Apache Tomcat을 설치하고 운영하기 위한 개인 학습 공간입니다.

## 시작하기

- [문서 목차](docs/README.md)
- [첫 문서](docs/01-installation/01_installation_AL2023.md)
- [업그레이드 문서](docs/01-installation/02_upgrade_AL2023.md)
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | 설치, 아키텍처, 설정, 런타임, 연동, 보안, 성능, 운영 문서 |
| [ops/](ops/README.md) | 설정 예시, 운영 메모, 런북을 둘 공간 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 빠른 명령

```bash
$CATALINA_HOME/bin/configtest.sh
systemctl restart tomcat
tail -f /opt/tomcat/current/logs/catalina.out
```
