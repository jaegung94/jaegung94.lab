# 보안 실습

`file-permission-lab.sh`는 임시 디렉터리에 비공개 파일(`600`)과 일반 파일(`644`)을 만들고 `ls -l` 결과로 접근 권한 차이를 확인한다.

```bash
# 기본 경로 /tmp/permission-lab에 생성
bash ops/labs/security/file-permission-lab.sh

# 다른 임시 경로 지정
bash ops/labs/security/file-permission-lab.sh /tmp/my-permission-lab
```

실습이 끝나면 스크립트가 출력하는 경로를 확인한 뒤 삭제한다. 정리 명령은 자동 실행되지 않는다.
