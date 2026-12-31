# SSH hardening 예시

`sshd_config.hardening.example`은 root 로그인과 비밀번호 인증을 끄고, 공개키 인증과 세션 keepalive를 사용하는 최소 보안 예시다.

원격 서버에서 적용할 때는 기존 SSH 세션을 유지하고 별도 터미널에서 다음 순서로 검증한다.

```bash
# 설정 문법 검사
sudo sshd -t

# 배포판별 서비스 이름 확인 후 reload
sudo systemctl reload sshd
```

`AllowTcpForwarding no`는 터널링 기능도 차단한다. Bastion, 배포 자동화, 포트 포워딩 요구사항을 먼저 확인한다.
