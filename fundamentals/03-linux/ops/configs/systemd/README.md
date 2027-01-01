# systemd unit 예시

`example.service`는 장기 실행 서비스의 기본 구조와 보안 옵션을, `example.timer`는 10분 주기 timer 구조를 보여 준다. 현재 두 파일은 서로 연결되어 있지 않으므로 복사하여 사용할 때 `Unit=`과 대상 service를 의도에 맞게 수정한다.

검증 및 설치 예시:

```bash
# unit 파일 문법 검증
sudo systemd-analyze verify ops/configs/systemd/example.service

# 실제 사용할 이름으로 복사한 뒤 systemd가 다시 읽도록 한다
sudo cp ops/configs/systemd/example.service /etc/systemd/system/example.service
sudo systemctl daemon-reload
sudo systemctl enable --now example.service
```

`User=nobody`, `/tmp`, `python3 -m http.server 8080`은 교육용 값이므로 운영 서비스 값으로 교체해야 한다.
