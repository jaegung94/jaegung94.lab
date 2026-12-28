# 로그인 세션 제한 예시

`limits.conf.example`은 PAM으로 생성되는 로그인 세션에 `nofile`과 `nproc` soft/hard limit을 설정하는 예시다.

- `/etc/security/limits.conf` 또는 배포판의 `limits.d/`에 반영한다.
- 새 로그인 세션부터 적용되며 `ulimit -n`, `ulimit -u`로 확인한다.
- systemd 서비스에는 적용되지 않을 수 있다. 해당 서비스 unit에 `LimitNOFILE=` 또는 `LimitNPROC=`를 설정한다.

전역 `*` 규칙은 모든 사용자에 영향을 주므로 서비스 계정별 규칙을 우선 검토한다.
