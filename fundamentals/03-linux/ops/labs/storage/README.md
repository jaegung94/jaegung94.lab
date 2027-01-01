# 스토리지 실습

| 파일 | 설명 | 정리 |
|---|---|---|
| [loop-device-lvm.md](loop-device-lvm.md) | `/tmp/lvm-lab.img` 파일을 loop device로 연결해 PV → VG → LV → filesystem → mount 흐름을 연습한다 | 문서의 `umount` → `lvremove` → `vgremove` → `pvremove` → `losetup -d` 순서를 따른다 |
| [inode-full-lab.sh](inode-full-lab.sh) | 지정 경로에 작은 파일 1,000개를 생성하여 inode 사용량을 관찰한다 | 기본 경로는 `/tmp/inode-lab`; 결과 확인 후 해당 경로를 직접 삭제한다 |

`loop-device-lvm.md`의 명령은 LVM 메타데이터와 mount 상태를 변경한다. 전용 VM에서만 실행하며 실제 디스크 장치를 인자로 사용하지 않는다.
