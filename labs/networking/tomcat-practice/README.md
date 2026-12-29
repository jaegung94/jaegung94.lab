[jaegung94.lab](../../../README.md) / [Infrastructure](../../infrastructure/README.md) / [네트워크와 서버](../README.md)

# Apache Tomcat

[Connector](docs/02-architecture-runtime/08_connector.md)의 연결 수와 스레드 설정을 확인하고, 요청이 몰릴 때 대기하는 위치를 살펴봅니다.

[전체 문서](docs/README.md) · [Tomcat 설치](docs/01-installation/01_installation_AL2023.md) · [업그레이드 문서](docs/01-installation/02_upgrade_AL2023.md) · [실습 자료](ops/README.md) · [AI 작업 지침](assistant-guide.md)

## 빠른 명령

```bash
$CATALINA_HOME/bin/configtest.sh
systemctl restart tomcat
tail -f /opt/tomcat/current/logs/catalina.out
```
