# 대량 데이터 전송 전략: rsync, 병렬 전송, 파이프라인

## 1. 개요

수십~수백 GB 이상의 데이터를 전송할 때 단순 `cp`나 `scp`는 한계가 있다. 단일 스트림은 CPU 1코어와 네트워크 대역폭을 낭비 없이 활용하지 못하고, 중단 후 재시작 시 처음부터 다시 복사해야 한다. 이 문서는 `rsync`의 핵심 동작 원리, 멀티프로세스 병렬화, `tar` 파이프라인, 클라우드 환경에서의 고속 전송 전략을 다룬다.

---

## 2. 설명

### 2.1 rsync 핵심 원리

rsync는 **델타 전송 알고리즘**을 사용한다. 파일 전체를 보내지 않고, 송신측·수신측의 청크(chunk) 해시를 비교해 변경된 블록만 전송한다.

```
[송신측]                          [수신측]
파일 → 블록 분할 → 해시 요청 → 수신측 해시와 비교 → 변경 블록만 전송
```

**기본 옵션 정리**

```bash
rsync -avz \
  --progress \          # 파일별 진행상황 출력
  --stats \             # 전송 완료 후 통계 출력
  /src/dir/ user@remote:/dst/dir/
# -a: archive 모드 (권한/소유자/타임스탬프/심볼릭링크 유지)
# -v: verbose
# -z: 전송 중 gzip 압축 (CPU-bound vs 네트워크-bound 상황에 따라 선택)
```

> **주의**: `/src/dir`와 `/src/dir/`는 다르다. 슬래시 없으면 디렉토리 자체를, 슬래시 있으면 디렉토리 *내용*을 복사한다.

**자주 쓰는 고급 옵션**

```bash
rsync -avz \
  --partial \           # 중단된 파일을 부분 저장 (재시작 시 이어받기)
  --append-verify \     # 파일 끝에 추가 후 체크섬 검증
  --checksum \          # 타임스탬프 대신 MD5로 변경 감지 (정확하지만 느림)
  --exclude='*.log' \   # 특정 파일 제외
  --exclude='.git/' \   # 디렉토리 제외
  --bwlimit=100000 \    # 대역폭 제한 (KB/s), 운영 중 서버에서 유용
  --delete \            # 수신측에만 있는 파일 삭제 (미러링)
  /src/ user@remote:/dst/
```

**SSH 터널 최적화**

```bash
rsync -avz \
  -e "ssh -T -c aes128-ctr -o Compression=no -x" \
  # -T: pseudo-tty 비활성화
  # aes128-ctr: 암호화 오버헤드 최소화 (AES-NI 하드웨어 가속 활용)
  # Compression=no: rsync -z와 이중 압축 방지
  /src/ user@remote:/dst/
```

---

### 2.2 멀티프로세스 병렬 전송

rsync는 기본적으로 **단일 스트림**이다. 파일이 많고 네트워크 대역폭이 충분하면 병렬화로 전송 속도를 크게 높일 수 있다.

#### 방법 1: GNU Parallel + rsync

```bash
# 디렉토리 목록을 나눠 병렬 rsync 실행
ls /src/ | parallel -j 4 \
  rsync -avz /src/{}/ user@remote:/dst/{}/
# -j 4: 동시에 4개 rsync 프로세스 실행
# {}: parallel이 치환하는 입력값
```

```bash
# 파일 목록을 직접 분산하는 방법 (대용량 단일 디렉토리)
find /src -maxdepth 1 -mindepth 1 -type d | \
  parallel -j 8 rsync -az {} user@remote:/dst/
```

#### 방법 2: xargs + rsync

GNU Parallel이 없는 환경에서 사용한다.

```bash
find /src -maxdepth 1 -mindepth 1 -type d -print0 | \
  xargs -0 -P 4 -I{} \
  rsync -az {}/ user@remote:/dst/{}/
# -P 4: 최대 4개 프로세스 병렬 실행
# -I{}: 입력값 치환 문자열
```

#### 방법 3: rsync --files-from으로 파일 목록 분할

```bash
# 전체 파일 목록 생성 후 N등분
find /src -type f > /tmp/all_files.txt
split -n l/4 /tmp/all_files.txt /tmp/chunk_
# l/4: 줄 단위로 4등분

# 각 청크를 별도 rsync로 병렬 실행
for chunk in /tmp/chunk_*; do
  rsync -avz \
    --files-from="$chunk" \
    /src/ user@remote:/dst/ &   # 백그라운드 실행
done
wait   # 모든 백그라운드 작업 완료 대기
echo "전송 완료"
```

---

### 2.3 tar 파이프라인 전송

소켓 오버헤드를 최소화하고 단일 스트림으로 최대 처리량을 내야 할 때 유용하다. 파일 수가 수백만 개인 경우 rsync보다 `tar` 파이프가 빠를 수 있다 (rsync는 파일마다 메타데이터 교환 비용이 발생).

#### tar + SSH

```bash
# 송신측에서 실행
tar -cf - /src/ | \
  ssh user@remote "tar -xf - -C /dst/"
# -cf -: stdout으로 tar 스트림 출력
# -xf -: stdin에서 tar 스트림 수신

# 압축 추가 (CPU 여유 있고 네트워크가 병목일 때)
tar -czf - /src/ | \
  ssh -C user@remote "tar -xzf - -C /dst/"
```

#### tar + netcat (SSH 오버헤드 제거, 동일 VPC/내부망)

```bash
# 수신측에서 먼저 실행
nc -l 9999 | tar -xf - -C /dst/

# 송신측에서 실행
tar -cf - /src/ | nc remote-host 9999
```

> **주의**: netcat은 암호화가 없다. 외부 인터넷이나 보안이 필요한 구간에서는 반드시 SSH 터널을 사용한다.

#### pv로 진행상황 모니터링

```bash
tar -cf - /src/ | \
  pv -s $(du -sb /src/ | awk '{print $1}') | \  # 예상 크기 기반 진행률
  ssh user@remote "tar -xf - -C /dst/"
# pv: pipe viewer, 처리량·남은 시간 실시간 출력
```

---

### 2.4 멀티스트림 병렬 압축 전송

#### pigz (병렬 gzip)

```bash
tar -cf - /src/ | \
  pigz -p 8 | \          # 8코어로 병렬 압축
  ssh user@remote "pigz -d | tar -xf - -C /dst/"
# pigz: parallel gzip, 단일 gzip보다 N코어만큼 빠름
```

#### lz4 (초고속 압축, 낮은 CPU 비용)

```bash
tar -cf - /src/ | \
  lz4 | \                # 압축률보다 속도 우선 (gzip의 5~10배 빠름)
  ssh user@remote "lz4 -d | tar -xf - -C /dst/"
```

**압축 알고리즘 선택 기준**

| 상황 | 추천 |
|---|---|
| 네트워크가 병목 (100Mbps 이하) | `gzip -1` 또는 `lz4` |
| 네트워크 충분, CPU가 병목 | 압축 없음 (`-z` 제거) |
| CPU 충분, 네트워크 느림 | `pigz -p N` (고압축) |
| 텍스트/로그 대용량 | `zstd -T8` (압축률+속도 균형) |

---

### 2.5 클라우드 환경 고속 전송

#### S3: s5cmd (병렬 업로드)

```bash
# aws cli보다 수십 배 빠른 Go 기반 S3 클라이언트
s5cmd cp \
  --concurrency 64 \    # 동시 업로드 수
  --part-size 50        # 멀티파트 파트 크기 (MB)
  /src/* s3://my-bucket/dst/

# 디렉토리 전체 동기화
s5cmd sync /src/ s3://my-bucket/dst/
```

#### rclone (멀티클라우드 전송)

```bash
# S3 → GCS, S3 → S3, 로컬 → 클라우드 등 다양한 조합
rclone copy \
  --transfers 32 \      # 동시 전송 파일 수
  --checkers 16 \       # 동시 체크섬 검증 수
  --s3-upload-concurrency 8 \  # S3 멀티파트 병렬도
  --progress \
  /src/ remote:bucket/dst/

# 로컬 → S3 (AWS 프로파일 사용)
rclone sync \
  --transfers 16 \
  --fast-list \          # 목록 조회 API 호출 수 최소화
  /src/ s3:my-bucket/dst/
```

#### AWS DataSync (완관리형 대용량 마이그레이션)

```bash
# Terraform으로 DataSync 태스크 생성
resource "aws_datasync_task" "migration" {
  source_location_arn      = aws_datasync_location_nfs.src.arn
  destination_location_arn = aws_datasync_location_s3.dst.arn

  options {
    verify_mode        = "ONLY_FILES_TRANSFERRED"  # 전송 파일만 검증
    posix_permissions  = "PRESERVE"                # 권한 보존
    bytes_per_second   = 104857600                 # 100MB/s 제한
  }
}
```

---

### 2.6 전송 속도 측정 및 튜닝

**네트워크 처리량 측정 (iperf3)**

```bash
# 수신측
iperf3 -s

# 송신측 (10초간 8스트림 병렬 측정)
iperf3 -c remote-host -P 8 -t 10
```

**rsync 실제 전송률 확인**

```bash
rsync -avz --progress --stats /src/ user@remote:/dst/ 2>&1 | \
  grep -E "bytes|speed|total"
```

**커널 소켓 버퍼 튜닝 (대역폭 × RTT > 기본 버퍼일 때)**

```bash
# 10Gbps × 50ms RTT = 62.5MB → 기본 버퍼(4MB) 부족
sudo sysctl -w net.core.rmem_max=134217728    # 수신 버퍼 128MB
sudo sysctl -w net.core.wmem_max=134217728    # 송신 버퍼 128MB
sudo sysctl -w net.ipv4.tcp_rmem="4096 87380 134217728"
sudo sysctl -w net.ipv4.tcp_wmem="4096 65536 134217728"
# 영구 적용은 /etc/sysctl.conf 에 추가
```

---

### 2.7 실무 시나리오: 8TB 디렉토리를 신규 서버로 이관

8TB 정도의 디렉토리를 신규 서버로 옮길 때는 "한 번에 복사하고 끝"으로 접근하면 실패할 가능성이 높다.
특히 파일 수가 수백만~수천만 개라면 병목은 총 용량보다 **파일 개수, inode 순회, 메타데이터 비교, 네트워크 재시도**에서 더 자주 발생한다.

권장 흐름은 아래와 같다.

```text
1. 사전 조사: 용량, 파일 수, inode, 변경 발생 여부, 권한/ACL/xattr 확인
2. 대상 서버 준비: 디스크, 파일시스템, inode, mount option, 사용자/그룹 UID/GID 정합성 확인
3. 1차 동기화: 운영 중 rsync로 대부분의 데이터 선복사
4. 증분 동기화: 변경분만 여러 번 반복
5. 최종 전환: 쓰기 중지 또는 서비스 점검 모드 후 마지막 rsync
6. 검증: 파일 수, 용량, 샘플 checksum, rsync dry-run 비교
7. 롤백 기준: 원본 보존 기간과 재전환 절차 확정
```

#### 1단계: 사전 조사

먼저 원본의 실제 규모를 파악한다.

```bash
# 전체 용량
du -sh /data/bigdir

# 바이트 단위 용량
du -sb /data/bigdir

# 파일/디렉토리 개수
find /data/bigdir -xdev -type f | wc -l
find /data/bigdir -xdev -type d | wc -l

# inode 사용률
df -i /data/bigdir

# 파일시스템과 mount 옵션
df -Th /data/bigdir
findmnt /data/bigdir
```

파일 수가 매우 많으면 `find | wc -l` 자체도 오래 걸린다.
운영 중인 서버에서는 `ionice`와 `nice`로 우선순위를 낮춰서 실행한다.

```bash
ionice -c2 -n7 nice -n 19 find /data/bigdir -xdev -type f | wc -l
```

권한 보존 범위도 미리 정한다.

```bash
# ACL 사용 여부
getfacl -R /data/bigdir >/tmp/bigdir.acl.sample 2>/tmp/getfacl.err

# xattr 사용 여부
getfattr -R -d /data/bigdir >/tmp/bigdir.xattr.sample 2>/tmp/getfattr.err

# hardlink가 많은지 확인
find /data/bigdir -xdev -type f -links +1 | head
```

판단 기준:

| 조건 | rsync 옵션 |
|------|------------|
| 일반 파일/디렉토리 권한 보존 | `-a` |
| UID/GID 숫자 그대로 보존 | `--numeric-ids` |
| ACL 보존 | `-A` |
| xattr 보존 | `-X` |
| hardlink 보존 | `-H` |
| sparse file 보존 | `-S` |

`-H`는 hardlink 정보를 전체 파일 목록 기준으로 추적하기 때문에 파일 수가 매우 많으면 메모리 사용량이 커질 수 있다.
hardlink가 거의 없다면 빼는 편이 빠르고 안정적이다.

#### 2단계: 대상 서버 준비

대상 서버의 파일시스템과 inode 여유를 먼저 확인한다.

```bash
df -Th /data
df -i /data
lsblk -f
```

파일 수가 매우 많은 워크로드는 inode와 디렉토리 성능을 고려해 XFS를 많이 사용한다.
ext4도 가능하지만, 생성 시 inode 비율이 부족하면 나중에 용량은 남았는데 inode가 먼저 고갈될 수 있다.

대상 경로를 만들고 UID/GID 정합성을 확인한다.

```bash
sudo mkdir -p /data/bigdir

# 원본/대상 서버에서 같은 UID/GID인지 비교
id appuser
getent passwd appuser
getent group appgroup
```

원본의 소유자를 이름이 아니라 숫자로 유지해야 한다면 `rsync --numeric-ids`를 사용한다.
서버마다 같은 계정명이 다른 UID를 가리키는 환경에서는 이 옵션이 특히 중요하다.

#### 3단계: 1차 동기화

서비스를 계속 운영하면서 먼저 대부분의 데이터를 복사한다.
이 단계에서는 checksum 비교를 하지 않는다. 8TB 전체에 `--checksum`을 걸면 양쪽 서버가 모든 파일을 읽어야 해서 매우 느리다.

```bash
rsync -aHAX \
  --numeric-ids \
  --info=progress2 \
  --stats \
  --partial \
  --partial-dir=.rsync-partial \
  -e "ssh -T -o Compression=no -x" \
  /data/bigdir/ new-server:/data/bigdir/
```

옵션 기준:

| 옵션 | 이유 |
|------|------|
| `-aHAX` | 권한, 소유자, 시간, hardlink, ACL, xattr 보존 |
| `--numeric-ids` | UID/GID를 이름 매핑 없이 숫자로 보존 |
| `--partial` | 중단된 대용량 파일 이어받기 |
| `--partial-dir` | 미완료 파일을 별도 디렉토리에 보관 |
| `--info=progress2` | 전체 진행률 확인 |
| `--stats` | 완료 후 전송량/속도/파일 수 통계 확인 |
| `Compression=no` | 이미 압축된 파일이 많거나 LAN/VPC 내부망이면 SSH 압축 비활성 |

운영 서버 부하를 제한해야 하면 대역폭을 제한한다.

```bash
# 200MB/s 정도로 제한 (KB/s 단위)
rsync -aHAX --numeric-ids --bwlimit=200000 /data/bigdir/ new-server:/data/bigdir/
```

#### 4단계: 파일 수가 매우 많을 때 병렬화

rsync 단일 프로세스는 안전하지만 파일 수가 많으면 메타데이터 순회가 병목이 된다.
최상위 디렉토리가 여러 개로 나뉘어 있다면 디렉토리 단위로 병렬 전송한다.

```bash
# 원본 서버에서 실행
find /data/bigdir -mindepth 1 -maxdepth 1 -type d -print0 | \
  xargs -0 -P 4 -I{} \
  rsync -aHAX --numeric-ids --info=progress2 \
    -e "ssh -T -o Compression=no -x" \
    "{}/" "new-server:{}/"
```

위 방식은 원본과 대상의 절대 경로를 동일하게 유지할 때 단순하다.
대상 경로가 다르면 최상위 디렉토리 이름을 따로 계산해야 한다.

```bash
find /data/bigdir -mindepth 1 -maxdepth 1 -type d -print0 | \
  while IFS= read -r -d '' dir; do
    printf '%s\0' "$dir"
  done | \
  xargs -0 -P 4 -I{} sh -c '
    base=$(basename "$1")
    rsync -aHAX --numeric-ids --info=progress2 \
      -e "ssh -T -o Compression=no -x" \
      "$1/" "new-server:/data/bigdir/$base/"
  ' sh {}
```

단일 디렉토리 안에 파일이 수백만 개 몰려 있으면 `fpart/fpsync`가 더 적합하다.
파일 목록을 크기 기준으로 나눠 여러 rsync 작업으로 전송할 수 있다.

```bash
# RHEL/AL2023 계열은 EPEL 필요할 수 있음
sudo dnf install -y fpart

# 8개 병렬 rsync 작업으로 분할 전송
fpsync \
  -n 8 \
  -o "-aHAX --numeric-ids --info=progress2 -e 'ssh -T -o Compression=no -x'" \
  /data/bigdir/ \
  new-server:/data/bigdir/
```

병렬도를 너무 크게 잡으면 대상 디스크와 원본 디스크가 random I/O로 포화된다.
처음에는 `-P 4` 또는 `fpsync -n 4` 정도로 시작하고, `iostat`, `sar`, `iftop`으로 병목을 보면서 올린다.

```bash
iostat -x 1
sar -n DEV 1
ss -tin dst <new-server-ip>
```

#### 5단계: 증분 동기화 반복

1차 동기화가 끝나면 같은 명령을 다시 실행한다.
두 번째부터는 변경된 파일과 새 파일만 주로 전송된다.

```bash
rsync -aHAX \
  --numeric-ids \
  --info=progress2 \
  --stats \
  --delete-delay \
  --partial \
  --partial-dir=.rsync-partial \
  -e "ssh -T -o Compression=no -x" \
  /data/bigdir/ new-server:/data/bigdir/
```

`--delete-delay`는 원본에서 삭제된 파일을 대상에서도 삭제하되, 삭제 작업을 전송 후반으로 미룬다.
운영 중에는 실수 위험이 있으므로 처음부터 `--delete`를 쓰지 말고, 반드시 `--dry-run`으로 확인한다.

```bash
rsync -aHAXn \
  --numeric-ids \
  --delete-delay \
  /data/bigdir/ new-server:/data/bigdir/
```

#### 6단계: 최종 전환

최종 전환 시점에는 원본 디렉토리에 쓰기가 발생하지 않게 해야 한다.
방법은 서비스 구조에 따라 다르다.

```text
방법 A: 애플리케이션 점검 모드 전환
방법 B: 업로드/쓰기 API만 중지
방법 C: systemd service stop
방법 D: 원본 디렉토리를 read-only bind mount로 전환
```

예시:

```bash
# 애플리케이션 중지 예시
sudo systemctl stop app.service

# 마지막 동기화
rsync -aHAX \
  --numeric-ids \
  --delete-delay \
  --info=progress2 \
  --stats \
  -e "ssh -T -o Compression=no -x" \
  /data/bigdir/ new-server:/data/bigdir/

# 차이가 남아 있는지 dry-run 확인
rsync -aHAXn \
  --numeric-ids \
  --delete-delay \
  /data/bigdir/ new-server:/data/bigdir/
```

dry-run 결과에 전송/삭제 대상이 거의 없거나 예상한 임시 파일만 남아야 전환한다.

#### 7단계: 검증

전체 8TB에 대해 매번 checksum을 계산하는 것은 매우 오래 걸린다.
실무에서는 빠른 검증과 깊은 검증을 나눠서 수행한다.

빠른 검증:

```bash
# 원본
du -sb /data/bigdir
find /data/bigdir -xdev -type f | wc -l
find /data/bigdir -xdev -type d | wc -l

# 대상
ssh new-server 'du -sb /data/bigdir'
ssh new-server 'find /data/bigdir -xdev -type f | wc -l'
ssh new-server 'find /data/bigdir -xdev -type d | wc -l'
```

rsync 기준 검증:

```bash
# 변경 대상이 남는지 확인
rsync -aHAXn --numeric-ids --delete-delay \
  /data/bigdir/ new-server:/data/bigdir/
```

샘플 checksum 검증:

```bash
# 원본에서 샘플 파일 1000개 추출
find /data/bigdir -xdev -type f | shuf -n 1000 > /tmp/bigdir-sample.txt

# 원본 checksum
cd /
sha256sum $(cat /tmp/bigdir-sample.txt) > /tmp/bigdir-src.sha256

# 대상 checksum
scp /tmp/bigdir-sample.txt new-server:/tmp/
ssh new-server 'cd / && sha256sum $(cat /tmp/bigdir-sample.txt)' > /tmp/bigdir-dst.sha256

# 비교
diff -u /tmp/bigdir-src.sha256 /tmp/bigdir-dst.sha256
```

파일명이 공백이나 특수문자를 많이 포함한다면 위 샘플 checksum 방식은 깨질 수 있다.
그 경우에는 NUL 구분을 처리하는 별도 스크립트나 `rsync --checksum --dry-run`을 제한된 하위 경로에만 사용한다.

```bash
# 특정 중요 하위 경로만 checksum 비교
rsync -aHAXn --numeric-ids --checksum \
  /data/bigdir/critical/ new-server:/data/bigdir/critical/
```

#### 8단계: 전환 후 원본 보존

전환 직후 원본을 바로 삭제하지 않는다.
최소 며칠~몇 주 동안 read-only 상태로 보관하고, 애플리케이션 로그와 사용자 오류를 확인한다.

```bash
# 원본 디렉토리 쓰기 방지 예시
sudo chmod -R a-w /data/bigdir
```

> **주의**: `chmod -R`은 파일 수가 많으면 매우 오래 걸리고 inode 쓰기 부하가 크다.
> 가능하면 서비스 레벨에서 쓰기를 막거나, 마운트/볼륨 단위 read-only 전환을 우선 검토한다.

롤백 기준:

```text
- 신규 서버에서 애플리케이션이 정상 기동하지 않음
- 파일 권한/소유자 문제로 주요 기능 실패
- 대상 디스크 성능이 원본 대비 현저히 낮음
- 검증에서 누락 파일 또는 대량 checksum 불일치 발견
```

롤백은 DNS, LB, 애플리케이션 설정을 원본 서버로 되돌리는 방식으로 준비한다.
원본 데이터를 삭제했거나 쓰기 재개 후 양쪽에 쓰기가 갈라지면 롤백 난이도가 급격히 올라간다.

#### 8TB 이관 체크리스트

```text
[ ] 원본 총 용량과 파일 수 확인
[ ] 원본/대상 inode 여유 확인
[ ] 대상 파일시스템 타입과 mount 옵션 확인
[ ] UID/GID, ACL, xattr, hardlink 보존 필요 여부 결정
[ ] iperf3로 원본-대상 네트워크 처리량 확인
[ ] 1차 rsync 실행
[ ] 증분 rsync 1회 이상 반복
[ ] --delete 적용 전 dry-run 확인
[ ] 최종 전환 시 쓰기 중지 절차 확정
[ ] 마지막 rsync 후 dry-run 결과 확인
[ ] 파일 수, 용량, 샘플 checksum 검증
[ ] 신규 서버 애플리케이션 기동 확인
[ ] 원본 보존 기간과 롤백 절차 확정
```

---

## 3. 자주 하는 실수

| 실수 | 올바른 방법 |
|---|---|
| `rsync -z`를 항상 사용 | 이미 압축된 파일(jpg, gz, mp4)은 `-z` 제거. CPU만 낭비하고 속도는 동일 |
| 병렬 rsync 프로세스 수를 무한정 늘림 | 대역폭 / (파일당 평균 크기) 기준으로 산정. 수천 개의 소파일은 I/O 병목 발생 |
| 대용량 단일 파일을 tar+pipe로 전송 | 단일 큰 파일은 `rsync --partial`이 유리. 중단 시 이어받기 가능 |
| `--delete` 없이 rsync로 미러링 | 수신측에 삭제된 파일이 누적됨. 미러링 목적이면 반드시 `--delete` 추가 |
| netcat을 외부 인터넷 구간에 사용 | netcat은 평문 전송. 외부 구간은 SSH 터널 또는 TLS 래핑 필수 |
| 소켓 버퍼 튜닝 없이 고대역폭 WAN 사용 | BDP(대역폭×지연) 계산 후 `tcp_rmem/wmem` 확장 필요 |
| `aws s3 cp`로 수만 개 파일 업로드 | `s5cmd` 또는 `rclone`으로 대체. aws cli는 직렬 처리라 10~50배 느림 |
| 전송 완료 후 무결성 검증 생략 | `rsync --checksum` 재실행 또는 `md5sum`/`sha256sum` 비교로 검증 필수 |
| 8TB 이관을 한 번의 점검 시간에 끝내려 함 | 운영 중 1차/증분 동기화를 먼저 하고, 최종 점검 시간에는 마지막 delta만 반영 |
| 파일 수가 많은데 rsync 단일 프로세스만 사용 | 최상위 디렉토리 단위 병렬화 또는 `fpart/fpsync` 사용 |
| 최종 전환 전에 쓰기를 막지 않음 | 서비스 점검 모드, 쓰기 API 중지, read-only 전환 등으로 마지막 rsync 중 변경 차단 |
| 원본을 전환 직후 삭제 | 검증과 안정화 기간이 끝날 때까지 read-only 또는 백업 상태로 보존 |
