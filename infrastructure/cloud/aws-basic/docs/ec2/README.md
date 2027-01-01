# EC2 Docs

EC2 인스턴스, AMI, EBS, 네트워크, 백업, 마이그레이션, 장애 대응 문서를 모아둔 폴더입니다.

## 범위

- 인스턴스 타입, 배치 그룹, Spot, Dedicated Instance 선택 기준
- AMI, Launch Template, UserData, cloud-init 운영
- EBS 성능, LVM, 스냅샷, AWS Backup 복구
- SSM Session Manager, 상태 체크 실패, 롤링 작업 대응

## 문서 목록

| 문서 | 설명 |
|------|------|
| [ec2-al2-al2023.md](ec2-al2-al2023.md) | Amazon Linux 2와 Amazon Linux 2023 차이 |
| [ec2-al2023-migration.md](ec2-al2023-migration.md) | AL2에서 AL2023으로 마이그레이션하는 절차 |
| [ec2-ami-instance-recovery.md](ec2-ami-instance-recovery.md) | AMI 백업 기반 인스턴스 복구 |
| [ec2-ami-management.md](ec2-ami-management.md) | Golden AMI와 AMI 생명주기 관리 |
| [ec2-autoscaling-stop-start.md](ec2-autoscaling-stop-start.md) | Auto Scaling 환경의 인스턴스 중지/시작 고려사항 |
| [ec2-aws-backup-restore.md](ec2-aws-backup-restore.md) | AWS Backup 기반 EC2 백업과 복구 |
| [ec2-dedicated-instance.md](ec2-dedicated-instance.md) | Dedicated Instance 사용 기준 |
| [ec2-ebs-lvm-mount.md](ec2-ebs-lvm-mount.md) | EBS를 LVM으로 구성하고 영구 마운트하는 방법 |
| [ec2-ebs-performance.md](ec2-ebs-performance.md) | EBS 볼륨 타입별 성능과 튜닝 |
| [ec2-enhanced-networking.md](ec2-enhanced-networking.md) | Enhanced Networking과 네트워크 대역폭 |
| [ec2-gpu-telemetry-capturing.md](ec2-gpu-telemetry-capturing.md) | GPU 인스턴스 텔레메트리 수집 |
| [ec2-instance-types.md](ec2-instance-types.md) | 워크로드별 인스턴스 타입 선택 |
| [ec2-launch-template.md](ec2-launch-template.md) | Launch Template 버전과 변경 관리 |
| [ec2-physical-host-change.md](ec2-physical-host-change.md) | 물리 호스트 변경 상황과 영향 |
| [ec2-placement-group.md](ec2-placement-group.md) | Placement Group 유형과 선택 기준 |
| [ec2-rhel-upgrade.md](ec2-rhel-upgrade.md) | RHEL 마이너/메이저 업그레이드 절차 |
| [ec2-rolling-maintenance.md](ec2-rolling-maintenance.md) | Target Group 연동 EC2 롤링 점검 |
| [ec2-snapshot-root-volume-recovery.md](ec2-snapshot-root-volume-recovery.md) | EBS 스냅샷으로 루트 볼륨 복구 |
| [ec2-spot-instance.md](ec2-spot-instance.md) | Spot 인스턴스 운영과 중단 대응 |
| [ec2-ssm-session-manager.md](ec2-ssm-session-manager.md) | Bastion 없이 Session Manager로 EC2 접근 |
| [ec2-status-check-failure.md](ec2-status-check-failure.md) | EC2 상태 체크 실패 원인과 조치 |
| [ec2-userdata-cloud-init.md](ec2-userdata-cloud-init.md) | UserData와 cloud-init 디버깅 |

## 함께 볼 문서

- `../../ops/cli/ec2-queries.sh`
- `../../ops/sdk/ec2_queries.py`
