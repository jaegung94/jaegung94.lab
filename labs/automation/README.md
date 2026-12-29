[jaegung94.lab](../../README.md)

# Automation

설정 변경이 영향을 주는 서비스를 찾고, 작업 대상과 실제 처리 결과를 대조합니다.

## 인프라 변경과 배포

| 영역 | 실습 |
| --- | --- |
| [Terraform 모듈](../cloud/terraform-practice/README.md) | [환경별 입력값과 공통 리소스 분리](../cloud/terraform-practice/docs/01-guide/module-build-guide.md) |
| [저장소 설계](../cloud/terraform-test-1/README.md) | [공유 네트워크 변경 시 검증 대상 선택](../cloud/terraform-test-1/README.md#결제-승인과-정산을-따라가기) |
| [CI/CD](../foundations/devops-basic/README.md) | [이미지 빌드부터 GitOps 배포까지](../foundations/devops-basic/docs/01-cicd/jenkins-argocd-cicd.md) |

**로컬 검증** · 결제 서비스의 이미지 저장소 설정만 바꾸면 결제만 검사합니다. 공유 VPC의 엔드포인트를 바꾸면 같은 환경의 정산 서비스도 검사합니다. [변경 감지 테스트](../cloud/terraform-test-1/service-template/tests/test_changed_roots.py)는 임시 Git 저장소에서 두 조건을 재현합니다.

저장소 최상단에서 Python 3.11 이상과 Git으로 실행합니다.

```sh
python3 -B -m unittest discover -s labs/cloud/terraform-test-1/service-template/tests -v
```

`test_service_change`와 `test_shared_network_change`가 모두 `ok`인지 확인합니다. [선택 로직](../cloud/terraform-test-1/service-template/select-roots.py)에서 두 경우를 구분하는 기준은 `SHARED_WORKLOAD_FIELDS`입니다.

## 서버 운영

1. **대상 선택** · [EC2 태그](../cloud/terraform-test-1/docs/ansible-inventory.md)와 [Ansible 인벤토리](../cloud/ansible-practice/docs/01-basics/02_inventory.md)로 서비스와 환경을 구분합니다.
2. **누락 확인** · [자산 수집 결과](../cloud/ansible-test-1/collection.md)를 원장과 대조해 재시도 대상을 정합니다.
3. **중단과 복구** · [커널 패치 사례](../cloud/ansible-test-1/scenarios/kernel-patch.md)에서는 재부팅 후 상태 검사가 통과해도 거래 조회가 실패하면 다음 서버의 패치를 중단합니다.

[Ansible 구성](../cloud/ansible-practice/README.md) · [서버 운영 실습](../cloud/ansible-test-1/README.md) · [변경 전 점검표](../cloud/terraform-practice/docs/03-operations/pre-apply-checklist.md)
