[← DevOps & Platform](../README.md) · [Lab](../../README.md)

# Terraform 상태와 변경 설계

네트워크 코드를 별도 모듈로 옮겼을 뿐인데 검토 화면에 서브넷 삭제와 생성이 한 줄씩 나타난다. 이름과 주소 대역이 똑같아도 Terraform이 두 선언을 같은 대상으로 인식할 근거가 사라졌기 때문이다. 코드 정리를 시작하기 전에 어떤 주소가 어떤 실제 자원을 가리키는지부터 적어 두면 이 변경을 설명할 수 있다.

Terraform CLI 1.1 이상에서 같은 상태 파일 안의 리소스를 모듈로 옮기는 경우를 다룬다. 예시는 AWS 공급자의 서브넷 한 개이며 서로 다른 상태 저장소 사이의 이전에는 별도 절차가 필요하다.

## 주소가 바뀌어도 같은 자원으로 남기기

[상태 파일](https://developer.hashicorp.com/terraform/language/state/purpose)은 구성의 리소스 인스턴스 주소와 원격 객체를 연결한다. 루트에 있던 `aws_subnet.app`을 `network` 모듈 안으로 옮긴다고 하자. 새 선언과 함께 루트 모듈에 다음 기록을 남긴다.

```hcl
moved {
  from = aws_subnet.app
  to   = module.network.aws_subnet.app
}
```

Terraform은 [이동 기록](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring)을 이용해 이전 주소의 객체를 새 주소에 대응시킨 뒤 차이를 계산한다. 주소만 바꿨다면 계획에서 이동 사실과 함께 생성·수정·삭제가 모두 0건인지 확인한다. 모듈의 기본값이나 공급자 설정이 달라지면 이동과 교체가 한꺼번에 나타날 수 있다. 이 경우 두 변경을 분리한다. 이전 버전을 쓰는 환경이 있다면 이동 기록도 유지한다.

## 상태 파일을 어디서 나눌까

한 상태에 많은 자원을 넣으면 의존 관계가 한눈에 보이지만 작은 변경에도 확인할 객체가 많아지고 다른 팀이 잠금을 기다린다. 변경 주기와 복구 책임이 다른 공유 네트워크와 애플리케이션은 상태를 분리할 만하다. 이때는 어느 출력값을 누가 제공하고, 소비자가 이전 값을 쓰는 동안 언제까지 유지할지 정해야 한다.

## 실행이 중간에 멈췄다면

[잠금](https://developer.hashicorp.com/terraform/language/state/locking)을 지원하는 백엔드에서도 실행 주체가 살아 있는지 먼저 확인한다. 잠금이 오래됐다는 이유만으로 해제하면 두 작업이 같은 상태를 덮어쓸 수 있다. 마지막 성공 로그와 원격 객체, 상태의 주소를 대조한 뒤 [새 계획](https://developer.hashicorp.com/terraform/cli/commands/plan)에서 남은 변경을 읽는다.

예를 들어 실제 서브넷은 존재하는데 상태에 연결된 주소가 없고 계획이 생성을 제안한다면 진행을 멈춘다. 객체의 소유 환경과 식별자를 대조하고 가져오기 가능 여부를 검토한다. 반대로 예전 주소가 남아 있다면 이동 기록의 출발지부터 확인한다. 두 상황을 구분해야 중복 생성과 불필요한 재구축을 피할 수 있다.

[다음 · Ansible 구성 관리와 순차 변경](../04-configuration-management/README.md)
