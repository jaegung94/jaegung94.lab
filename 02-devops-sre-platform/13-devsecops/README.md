[← DevOps · SRE · Platform](../README.md) · [운영 방법론](../METHODS.md) · [실습실](../../labs/README.md) · [Lab](../../README.md)

# 클라우드 보안과 DevSecOps

클라우드 보안 설계는 보호할 데이터와 그 데이터를 바꿀 수 있는 권한에서 시작한다. DevSecOps는 필요한 보안 검사를 개발, 빌드, 배포와 운영 과정에 배치하고 발견한 문제를 다시 설계에 반영하는 방식이다. 정책마다 검사하는 위치와 실패했을 때 조치할 팀을 정해야 한다.

소프트웨어 개발 절차에는 [NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final), AWS 계정과 보안 서비스 구성에는 [AWS Security Reference Architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/architecture.html)를 기준으로 삼을 수 있다. 각 조직은 직접 운영하는 영역과 관리형 서비스 공급자가 담당하는 영역을 구분해 적용 범위를 정한다.

## 1. 데이터 흐름과 신뢰 경계

신뢰 경계는 요청을 받아들일 때 신원이나 권한을 다시 판단해야 하는 지점이다. 외부와 내부 네트워크의 경계 외에도 계정 전환, 소프트웨어 게시, 백업 복원과 관리자 접근이 포함된다.

| 보호 대상 | 설계할 통제 | 운영 중 검증할 증거 |
| --- | --- | --- |
| 운영 계정 | 일상 접근과 비상 접근 분리, 역할 사용 기한 | 실제 로그인 주체, 사용한 역할, 승인과 회수 이력 |
| 사용자 데이터 | 분류별 읽기·수정·삭제 권한과 암호화 | 데이터 접근 기록, 키 사용 권한, 복구 시험 결과 |
| 코드와 빌드 결과물 | 검토 규칙, 실행 환경 격리, 게시 권한 | 검토된 소스와 배포 결과물의 연결 |
| 감사 자료 | 수집 계정과 보관 권한 분리, 보존 기간 | 최근 도착 시각, 누락된 계정·리전과 설정 변경 이력 |

데이터 흐름도에는 정상 이용 경로뿐 아니라 관리, 복제, 분석과 폐기 경로도 포함한다. 같은 데이터를 내려받아 별도 위치에 저장할 수 있다면 그 사본의 접근과 삭제 조건도 설계 대상이다.

## 2. 계정·역할·네트워크 정책

AWS에서는 [IAM 권장 방식](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)에 따라 사람은 통합된 신원으로 로그인하고 워크로드는 목적별 역할에서 단기 자격 증명을 받도록 설계한다. 역할을 누가 인수할 수 있는지 정하는 신뢰 정책과 인수 후 허용할 작업을 구분한다.

권한 검토 시에는 호출 주체, 작업, 대상 자원과 요청 조건을 먼저 고정한다. 그다음 [IAM 정책 평가 규칙](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)에 따라 신원 정책, 자원 정책, 권한 경계와 조직 정책을 대조한다. 적용되는 명시적 거부는 허용보다 우선한다. [조직 서비스 제어 정책](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)은 적용 대상이 가질 수 있는 권한을 제한하며 실제 허용은 별도 정책에서 부여한다.

[네트워크 접근](../02-aws/README.md)은 신원 권한과 별도로 시험한다. 업무에 필요한 호출이 지정된 경로에서 성공하는지 확인하고, 허용하지 않은 역할과 경로는 비민감 시험 자원을 대상으로 거부 결과를 확인한다. 실패 이유가 이름 해석인지, 연결 제한인지, 서비스의 권한 거부인지 기록한다.

## 3. 개발과 배포 단계의 보안 검사

### 변경 검토와 빌드

저장소에 코드를 제출할 권한이 운영 자격 증명을 사용할 권한으로 이어지지 않도록 한다. [GitHub Actions 보안 지침](https://docs.github.com/en/actions/reference/security/secure-use)을 적용할 때는 외부 기여자의 코드 실행, 워크플로 정의 변경, 의존하는 액션의 판본과 작업별 토큰 권한을 함께 검토한다. 빌드 전용 실행기에 운영 배포 권한을 남기지 않는다.

### 배포 자격과 산출물 검증

[GitHub Actions와 AWS의 OIDC 연동](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)은 실행 작업의 신원 정보를 바탕으로 임시 권한을 발급하는 방식이다. AWS 역할의 신뢰 조건에는 토큰 대상과 허용한 저장소, 브랜치 또는 환경에 맞는 주체 조건을 둔다. 환경을 쓰는 작업은 해당 환경의 승인·배포 제한도 확인한다.

[SLSA 1.1의 빌드 출처 명세](https://slsa.dev/spec/v1.1/provenance)는 결과물, 빌드 정의와 실행 환경의 관계를 기록한다. 배포 전에는 다음 세 항목을 별도로 판정한다.

1. 실제 반영할 파일의 다이제스트가 검증 대상과 일치한다.
2. [빌드 증명](https://docs.github.com/en/actions/concepts/security/artifact-attestations)의 서명 주체, 저장소와 빌드 경로가 승인 조건을 충족한다.
3. 현재 정책에서 요구하는 취약점 검사와 예외 검토를 통과했다.

출처가 확인된 이미지에도 취약한 패키지가 들어갈 수 있다. 인증된 빌드인지와 해당 버전을 운영에 허용할지는 서로 다른 판단이다.

## 4. 탐지와 취약점 대응

[조직 CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html)로 여러 계정의 관리 활동을 모을 수 있다. 객체 읽기처럼 개별 데이터에 대한 사건은 [데이터 이벤트](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html)의 지원 범위와 수집 설정을 따로 확인한다. 추적과 이벤트 데이터 저장소에서 데이터 이벤트는 기본 수집 대상이 아니며 비용이 발생할 수 있다.

경보를 조사할 때는 실제 세션, 호출 시각과 대상, 변경 전후 권한, 영향을 받은 데이터 범위를 한 기록으로 연결한다. 신규 역할 발급을 제한하더라도 기존 세션의 유효성을 따로 확인한다. [역할 세션 철회](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html)는 정상 작업에 사용 중인 세션에도 영향을 줄 수 있어 복구 접근 수단을 먼저 준비한다.

취약점은 [검사 도구의 심각도](https://docs.aws.amazon.com/inspector/latest/user/findings-understanding-severity.html)에 운영 노출 여부, 실행 중인 버전, 데이터 민감도와 대체 통제를 더해 우선순위를 정한다. 수정판을 배포한 후에는 운영 중인 모든 대상과 복구용 이미지의 판본을 확인한다. 수정을 미루면 책임자, 만료일과 보완 통제의 동작을 기록한다.

## 5. 키와 비밀값의 수명 관리

[AWS KMS 키 교체](https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html)는 같은 논리적 키 아래의 키 구성 요소를 갱신한다. 이미 저장한 데이터를 새 키로 재암호화하는 작업과 구별한다. 반면 [비밀값 교체](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)는 대상 시스템의 자격 증명과 사용자가 읽는 값이 맞아야 한다.

교체 직후에는 기존 연결을 재사용한 결과와 새로 인증한 결과를 나눠 확인한다. 새 자격으로 서비스가 동작하고 이전 접근이 정책대로 종료됐는지 점검한다. 데이터 보존 기간이 끝나기 전에 복구 사본이 사용하는 키를 폐기하지 않도록 백업 목록과 키 수명도 대조한다.

[실습 · AWS 보안 아키텍처 설계](../../labs/aws-security-architecture.md) · [배포 절차와 승인 지점](../07-ci-cd/README.md)

[다음 · FinOps와 클라우드 비용 관리](../14-finops/README.md)
