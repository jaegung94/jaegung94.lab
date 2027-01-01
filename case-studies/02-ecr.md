# 같은 이미지를 배포했는데 왜 새 서브넷에서만 멈출까

오전 9시 40분, 기존 서브넷 B1의 주소가 부족해 새 서브넷 B2와 라우팅 테이블 RT-NEW를 만들었다. 오전 10시에는 ECS 서비스의 네트워크 설정에 B2를 추가했다. 태스크 정의 리비전과 이미지 다이제스트는 그대로였지만 [네트워크 설정을 바꾸면 새 배포가 시작된다](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_UpdateService.html). 10분 뒤에도 오류율은 그대로였고, 사용자 요청은 계속 처리됐다. 그런데 새로 올린 태스크 몇 개가 애플리케이션 로그를 한 줄도 남기지 못하고 사라졌다.

이때 내가 먼저 보고 싶은 것은 **지금 실행 중인 태스크가 마지막으로 이미지를 받은 시각**이다. 어제부터 일하던 서버가 오늘도 응답한다는 사실은, 지금 그 서버를 같은 이미지로 다시 띄울 수 있다는 보증이 될까?

이 글은 위 질문을 풀기 위해 만든 가상 장애 기록이다. 시각과 건수, 리소스 이름은 설명용이며 실제 AWS 계정에서 수집한 값이 아니다. AWS가 문서화한 동작과 이 사례에서 선택한 운영 기준을 구분해서 읽어 보자.

## 첫 10분에 확보할 것

환경은 Amazon ECS의 **Linux Fargate 플랫폼 1.4.0**, 단일 리전의 프라이빗 Amazon ECR 저장소, IPv4 전용 VPC다. 이미 사설 저장소에 들어 있는 Linux 이미지를 다이제스트로 지정했다. 퍼블릭 IP, NAT, 인터넷으로 나가는 별도 프록시는 없다. 이미지를 가져올 때 외부 레지스트리를 처음으로 경유하는 풀스루 캐시와 Windows 외부 레이어는 이 조건에서 제외한다. 두 경우에는 [추가 송신 경로가 필요할 수 있다](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html).

애플리케이션은 8개 태스크로 운영 중이다. 기존에는 가용 영역 A의 A1 서브넷과 영역 B의 B1을 사용했다. 이번에 추가한 B2 역시 영역 B에 있다. 운영팀은 ECR의 두 인터페이스 엔드포인트와 S3 게이트웨이 엔드포인트를 이미 갖고 있어 네트워크 변경이 작을 것으로 예상했다. 문제는 “엔드포인트가 있다”는 말이 빠뜨린 범위다.

다음 표는 같은 태스크 정의와 이미지 다이제스트로 시작한 **신규 시도만** 묶은 가상 기록이다. 시도 누계에는 앞서 중지된 태스크와 그 뒤에 시작한 대체 태스크가 모두 들어 있다. 동시에 열두 개를 추가로 실행한 상황은 아니다.

| 배치 위치 | 새로 시작한 시도 | 정상 시작 | 이미지 확보 중 중단 |
| --- | ---: | ---: | ---: |
| A1 | 4 | 4 | 0 |
| B1 | 3 | 3 | 0 |
| B2 | 5 | 0 | 5 |

표에서 B1을 빼면 가용 영역 장애가 꽤 그럴듯해진다. B1을 남기면 이야기가 달라진다. 같은 영역 안에서 결과가 갈리므로 서브넷과 그에 연결된 설정부터 대조할 이유가 생긴다. 여전히 표본은 작다. B2에만 다른 네트워크 ACL이 연결됐거나,, B2의 다섯 시도가 한 번의 짧은 장애와 겹쳤을 가능성도 남는다.

먼저 추가 변경을 보류하고 정상 태스크를 보존한다. 같은 배포에서 쓰는 [서브넷 목록과 보안 그룹 목록](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_AwsVpcConfiguration.html)은 서비스 네트워크 설정 한 곳에 함께 지정된다. 다음으로 각 시도에서 태스크 ARN, 태스크 정의 리비전, 실행 역할, 서브넷, 태스크 네트워크 인터페이스, 실패 시각, 중단 사유를 모은다. 이미지 태그만 남은 과거 기록은 같은 바이트를 사용했다는 증거가 약하다. 이 사례에서는 시작 전에 다이제스트를 고정했기 때문에 그 변수를 먼저 지울 수 있다.

## 애플리케이션에 도착하기 전에 일어나는 일

컨테이너가 시작하려면 이미지에 어떤 레이어가 필요한지 알아내고, 각 레이어를 내려받아 준비해야 한다. 이 두 단계에서 접속하는 목적지가 다르다. [Amazon ECR의 VPC 엔드포인트 문서](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html)를 기준으로 호출의 역할을 나누면 다음과 같다. 아래 순서는 의존 관계를 설명하며 한 번의 네트워크 캡처 순서를 뜻하지 않는다.

| 하려는 일 | 필요한 경로 | 확인한 뒤에도 남는 질문 |
| --- | --- | --- |
| ECR 인증 정보와 API 접근 | `com.amazonaws.<region>.ecr.api` 인터페이스 엔드포인트 | 레지스트리에 접속 가능한가? |
| 레지스트리에서 이미지 정보 요청 | `com.amazonaws.<region>.ecr.dkr` 인터페이스 엔드포인트 | 실제 레이어의 바이트를 내려받을 수 있는가? |
| 레이어 다운로드 | 같은 리전의 S3 게이트웨이 엔드포인트 경로 | 이 테이블과 정책에서 ECR이 쓰는 저장소가 허용되는가? |
| `awslogs` 로그 드라이버 사용 | 외부 송신이 없다면 CloudWatch Logs 인터페이스 엔드포인트 | 로그 그룹과 스트림을 쓰는 데 필요한 권한도 있는가? |

Linux Fargate 1.4.0에서는 ECR 로그인 정보 요청과 이미지 다운로드 모두 [태스크 ENI를 통과한다](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-task-networking.html). 이전 버전인 1.3.0 이하에서는 일부 요청이 Fargate 소유 ENI를 사용했다. 이전에 보던 흐름 로그에서 특정 요청이 안 보였다는 이유로, 1.4.0에서도 같은 수집 경계를 가정하면 안 된다.

이미지 다운로드에 필요한 AWS 권한은 [태스크 실행 역할](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)을 먼저 확인한다. 실행 역할은 ECS와 Fargate 에이전트가 작업을 준비할 때 쓴다. 애플리케이션이 실행된 뒤 사용하는 태스크 역할에 넓은 S3 권한을 추가해도, 이 사례처럼 서브넷에 경로가 빠진 문제는 그대로 남는다. 로그가 없을 때도 프로세스가 기동 전에 멈춘 경우와 [로그 전송 경로](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/cloudwatch-logs-and-interface-VPC.html)가 막힌 경우를 나눠야 한다.

## 종료된 태스크 한 건에서 읽을 수 있는 범위

다음은 이미 조회 권한을 갖춘 환경에서 운영 기록을 확인할 때 쓸 수 있는 AWS CLI v2 예시다. 변수에는 대상 리전, 클러스터, 확인할 태스크 ARN을 넣는다. 실제 명령을 실행하지 않았다. [DescribeTasks의 명령 형식](https://docs.aws.amazon.com/cli/latest/reference/ecs/describe-tasks.html)에 따르면 중지된 태스크는 적어도 한 시간 동안 결과에 나타난다. 당일 저녁까지 남아 있을 것으로 기대하고 수집을 미루지 않는다.

```bash
aws ecs describe-tasks \
  --region "$AWS_REGION" \
  --cluster "$CLUSTER" \
  --tasks "$TASK_ARN" \
  --query '{tasks:tasks[].{zone:availabilityZone,state:lastStatus,code:stopCode,why:stoppedReason,containers:containers[].{name:name,why:reason}},failures:failures}' \
  --output json --no-cli-pager
```

아래는 위 선택식이 만드는 JSON 모양을 따라 만든 가상 예다. 긴 오류 문장은 의미를 남겨 줄였다. 오류 본문에 나타날 수 있는 주소, 서명된 URL과 요청 매개변수는 공유 자료에서 뺀다.

```json
{
  "tasks": [
    {
      "zone": "ap-northeast-2b",
      "state": "STOPPED",
      "code": "TaskFailedToStart",
      "why": "CannotPullContainerError: ...",
      "containers": [
        {"name": "api", "why": null}
      ]
    }
  ],
  "failures": []
}
```

두 가지가 자주 헷갈린다. `failures`가 비어 있어도 반환된 태스크는 중지 상태일 수 있다. 반대로 `tasks`가 비었다면 잘못된 클러스터나 식별자, 조회 가능 기간을 먼저 대조한다. 컨테이너별 `reason`은 선택적인 필드여서 위 선택식에서는 값이 없을 때 `null`로 보일 수 있다. [태스크의 상태](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_Task.html)와 [컨테이너의 상태](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_Container.html)를 함께 보는 이유다.

첫 질문으로 돌아가자. 기존 정상 태스크도 조회해 선택식으로 줄이기 전 응답의 `pullStartedAt`과 `pullStoppedAt`을 배포 시각과 나란히 놓는다. 두 필드는 선택 사항이다. 이미지 수신이 끝난 시각이 오전 10시 전이라면 그 태스크가 새 경로를 거쳤다는 근거로 삼을 수 없다. 이후에 끝났더라도 준비 검사와 실제 배치 위치를 함께 봐야 한다.

위 출력은 간단하게 줄였기 때문에 B1과 B2를 구분할 수 없다. 전체 응답의 `attachments`에서 네트워크 인터페이스에 해당하는 항목과 `details`의 `subnetId`, `networkInterfaceId`가 남아 있는지 확인한다. 중지 후 이미 사라진 정보는 당시 저장한 태스크 상태 변경 이벤트나 배포 기록과 대조한다. 영역 이름만으로 서브넷을 채워 넣지 않는다. [Fargate 1.4의 길이 제한](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_cannot_pull_image.html) 때문에 오류 문자열 끝에서 목적지가 잘리는 경우도 있다.

## ECR 인증은 됐는데 어디서 막혔을까

ECR의 두 인터페이스 엔드포인트는 VPC에 사설 주소를 가진 네트워크 인터페이스를 둔다. [Private DNS가 적용되는 조건](https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html)을 만족하면 평소 쓰던 서비스 이름을 통해 그 주소에 접근할 수 있다. DNS가 어떤 주소를 돌려줬는지, 태스크에서 그 주소로 TCP 443 송신이 가능한지, 엔드포인트 보안 그룹이 해당 출발지를 허용하는지를 차례로 본다.

가상의 B2에서는 다음 세 가지 근거를 추가로 확보했다고 하자.

1. A1·B1·B2 모두 같은 태스크 실행 역할과 보안 그룹 조합을 사용했다. 같은 시각대에 A1과 B1에서 새 태스크가 성공했다.
2. B2에서 두 ECR 엔드포인트의 사설 주소로 향하는 양방향 통신이 보였다. [ECR의 CloudTrail 기록](https://docs.aws.amazon.com/AmazonECR/latest/userguide/logging-using-cloudtrail.html)에도 실패 시도와 연결해 볼 수 있는 이미지 조회와 레이어 URL 요청이 남았다.
3. 해당 태스크가 사용한 목적지를 살펴보니 레이어의 실제 수신 완료를 입증하는 기록은 없었다. B2에 연결한 라우팅 테이블만 다른 두 곳과 달랐다.

여기서 `GetDownloadUrlForLayer`가 성공한 것은 다운로드 주소를 받았다는 뜻이다. 그 주소로 접속해서 마지막 바이트를 받았는지는 다른 질문이다. [VPC Flow Logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html)의 `ACCEPT` 역시 관측한 지점의 허용 결과다. 샘플에 `SKIPDATA`가 보이면 관측 누락부터 고려하고, 같은 역할이 동시에 여러 태스크를 시작했다면 시간만 겹치는 CloudTrail 기록을 특정 태스크의 것으로 단정하지 않는다.

## 한 줄의 경로가 빠진 테이블

다음은 태스크가 실제로 붙었던 서브넷을 기준으로 정리한 가상 구성이다. 모두 같은 VPC에 있고, 별도로 빠져나가는 기본 경로나 프록시는 없다. `local` 경로는 이 VPC의 주소 범위를 가리킨다.

| 비교 항목 | A1 | B1 | B2 |
| --- | --- | --- | --- |
| 실제 테이블 | RT-A | RT-B | RT-NEW |
| VPC 내부 `local` | 있음 | 있음 | 있음 |
| 같은 리전의 S3 관리형 접두사 목록 → 게이트웨이 엔드포인트 | 있음 | 있음 | 없음 |
| `0.0.0.0/0` | 없음 | 없음 | 없음 |

이 표에서 B2는 ECR 엔드포인트로 가는 패킷과 S3로 가는 패킷을 다르게 처리한다. 전자는 VPC 안의 사설 주소가 목적지다. 후자는 이 구성에서 일반적인 S3 서비스 주소를 사용하며, 그 주소를 포함하는 관리형 접두사 목록을 통해 S3 게이트웨이 엔드포인트를 찾아야 한다. 두 번째 행에 해당하는 `local`만으로 S3 서비스 주소까지 갈 수 없다.

결정적인 차이는 **게이트웨이 엔드포인트를 만들 때 선택한 라우팅 테이블**이다. [AWS가 관리하는 엔드포인트 경로](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)는 선택한 테이블에 추가된다. 나중에 만든 RT-NEW가 자동으로 기존 선택에 포함된다고 가정하면 이 현상을 놓친다. 테이블의 이름과 태그만 보고 고르지 말고 [기본 테이블을 암묵적으로 쓰는 서브넷](https://docs.aws.amazon.com/vpc/latest/userguide/RouteTables.html)까지 확인한다.

이제 B2의 실패를 설명할 수 있는 구성상 결함이 하나 확인됐다. 변경 제안은 기존 S3 게이트웨이 엔드포인트에 RT-NEW를 연결하는 것이다. ECR의 이미지와 실행 역할을 동시에 바꾸면 어떤 조치가 원인을 제거했는지 검증하기 어려워진다.

### 기본 경로가 있었다면 결론도 달라진다

표의 마지막 칸만 `NAT-B`로 바꿔 보자. 정상적인 퍼블릭 NAT와 인터넷 게이트웨이가 있고 나머지 정책도 허용한다면, B2는 S3 경로가 빠져 있어도 이미지를 받을 수 있다. 평소에는 성공하기 때문에 다음과 같이 더 늦게 발견될 수 있다.

- B2에 배치되는 태스크가 늘면서 NAT의 처리 데이터와 비용이 증가한다.
- NAT를 제거하거나 외부 송신을 제한한 직후에 새 배포가 실패한다.
- S3 접근이 특정 엔드포인트를 경유해야 한다는 정책 때문에 네트워크 연결 뒤 접근이 거부된다.

반대로 엔드포인트를 연결한 뒤에는 [더 구체적인 S3 경로](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)가 기본 경로보다 우선한다. 기존 NAT로 다니던 다른 워크로드의 접근 조건까지 달라질 수 있다. 이때는 비용 절감 작업과 장애 복구 작업의 영향 범위가 겹친다. 변경할 테이블을 공유하는 모든 서브넷과 버킷 의존성을 확인한다.

## 같은 화면에서 출발하는 세 가지 반례

### 인증 정보조차 못 받았다면

중단 사유가 [레지스트리 인증 정보 요청 중의 연결 오류](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/resource-initialization-error.html)라면 레이어 다운로드 단계까지 왔다고 볼 수 없다. 태스크에서 보이는 ECR API의 이름 해석 결과, 엔드포인트의 443 수신 규칙과 태스크 실행 역할을 먼저 확인한다. 다른 서브넷에서 보던 주소를 그대로 사용하면 해당 태스크의 DNS 경로가 달랐던 문제를 놓친다.

### 경로를 추가했더니 이번에는 접근이 거부된다면

응답을 반환한 서비스부터 확인한다. 같은 리전의 사내 S3 버킷을 읽을 수 있더라도 ECR이 레이어를 보관하는 버킷은 별도다. AWS 문서의 [ECR 레이어 버킷 접근 조건](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html)에 따르면 제한된 S3 엔드포인트 정책에서 리전별 `prod-<region>-starport-layer-bucket`의 객체 읽기 범위를 검토해야 한다. [엔드포인트 정책](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)은 다른 IAM 정책이나 리소스 정책과 함께 평가된다. 모든 버킷 접근을 열어 오류를 없애면 어느 요청이 왜 허용됐는지 설명할 수 없다.

이 경우에는 태스크의 S3 송신 규칙과 네트워크 ACL도 별도로 본다. 보안 그룹 규칙에는 [S3 관리형 접두사 목록을 참조](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html)할 수 있지만, 네트워크 ACL에서는 같은 방식으로 목록 ID를 쓸 수 없다. 주소 범위를 관리하는 위치와 갱신 책임을 구분해 둔다.

### 이미지가 준비된 뒤 로그만 보이지 않는다면

태스크가 `RUNNING`에 도달했는지, 로그 드라이버 초기화가 실패했는지, 애플리케이션이 부팅 직후 종료됐는지를 구분한다. 이 환경은 별도 인터넷 송신이 없으므로 `awslogs`를 쓸 때 Logs 엔드포인트와 실행 역할의 로그 권한이 필요하다. 애플리케이션 로그 화면 하나를 보고 ECR, S3, 로그 경로를 모두 다시 만드는 것은 조사 범위를 불필요하게 넓힌다.

## 몇 개를 동시에 바꿀 수 있을까

배포를 마무리하기 위해 기존 태스크를 먼저 내려서 주소를 비우자는 의견이 나왔다고 하자. 여기서는 [ECS 롤링 배포](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html)를 쓰고, 원하는 태스크 수가 8개, `minimumHealthyPercent`가 100, `maximumPercent`가 125라고 가정한다.

| 계산 | 결과 | 운영상 의미 |
| --- | ---: | --- |
| 정상 태스크 하한 | `ceil(8 × 1.00) = 8` | 정상 8개만 있는 상황에서 기존 정상 태스크를 먼저 줄일 여유가 없다. |
| 배포 중 태스크 상한 | `floor(8 × 1.25) = 10` | 현재 상한에 포함되는 태스크가 8개라면 추가로 2개가 들어갈 자리다. |
| 서비스 배포 중 B2에 추가 가능한 수 | `min(2, 1) = 1` | 안전하게 사용할 수 있는 주소가 한 개뿐인 검증 서브넷을 가정한 상한이다. |

마지막 줄은 스케줄러가 반드시 그 서브넷에 한 개를 놓겠다는 의미가 아니다. 검증 대상이 B2라면 어느 서브넷에서 시작했는지 최종 배치 기록까지 확인한다. 실행 자원과 ENI, 보안 정책 또는 서비스 할당량이 부족하면 계산한 상한보다 더 적게 시작할 수 있다.

B2에 한정해 [독립 태스크](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/standalone-tasks.html)를 따로 띄우는 경우도 생각해 보자. 서비스의 `maximumPercent`는 이 태스크의 개수를 제한하지 않는다. 다만 같은 주소와 ENI, 계정의 가용 자원을 두고 서비스와 경쟁한다. B2에서 마지막 한 자리를 검증에 쓴다면 그사이 서비스가 새 태스크를 띄울 자리가 사라질 수 있다. 검증 종료 후에는 주소가 실제로 반환됐는지도 확인한다.

구성만 바꿔서 `maximumPercent`를 110으로 낮추면 어떻게 될까? `floor(8 × 1.10) = 8`이다. 하한도 8이므로 정상 8개 상태에서 한 개를 더 시작하거나 기존 정상 태스크 한 개를 먼저 중단할 여유가 없다. 배포 이벤트가 더 이상 진행되지 않는 경우에는 해당 [배포 설정의 반올림 규칙](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_DeploymentConfiguration.html)부터 점검할 만하다.

## 복구의 마지막 증거는 새로운 시작이다

변경 전에는 RT-NEW를 쓰는 다른 서비스와 진행 중인 S3 전송을 확인한다. [엔드포인트 연결 전환은 열린 연결을 끊을 수 있다](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html). 원래 테이블 연결 상태와 정책을 기록하고, 재시도가 안전한 전송인지 확인한다. 검증 작업은 기존 서비스와 같은 이미지·실행 역할·보안 그룹을 쓰되 실제 큐 소비나 외부 발송이 일어나지 않는 승인된 경로를 사용한다.

복구 판단에는 세 번의 관찰이 필요하다.

1. **경로가 바뀌었는가.** B2의 실제 테이블에 해당 리전의 S3 엔드포인트 경로가 생겼고, 의도하지 않은 테이블까지 바뀌지 않았는지 본다.
2. **새 태스크가 끝까지 시작하는가.** B2에서 같은 다이제스트로 시작한 태스크가 이미지 확보를 마치고 애플리케이션 준비 검사와 대표 읽기 요청을 통과하는지 확인한다. 다른 영역의 대체 태스크가 성공한 결과와 구분한다.
3. **다른 서비스의 경로도 살아 있는가.** 같은 테이블을 공유하는 허용된 버킷 접근과 기존 제한 정책, 진행 중이던 다운로드, 로그 전송을 비교한다. 정상 서비스에 새 거부가 생기면 배포 확대를 멈추고 어떤 정책에 의존했는지 확인한다.

문제가 생겨 연결을 되돌리면 B2의 원래 배포 실패도 돌아올 수 있다. 따라서 기존 정상 태스크를 보존하고 대체 서브넷의 여유를 확인한 상태에서 복귀 범위를 결정한다. [ECS 배포 회로 차단기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html)가 직전 배포를 다시 선택하더라도 별도로 변경한 VPC 라우팅 테이블이 자동으로 복원되지는 않는다. 이전 이미지도 새로 받을 수 없는 환경이라면 이미지 버전만 되돌려서는 배포가 끝나지 않는다.

다음 점검 때 남길 질문은 하나다. **이 서브넷에 실행 중인 태스크가 하나도 없을 때, 지금 가진 구성으로 첫 태스크를 띄울 수 있는가?** 그 답을 정기적으로 확인해 두면 살아 있는 태스크에 가려졌던 배포 경로의 장애를 훨씬 구체적으로 다룰 수 있다.

---

[사례집 목차](README.md) · [수치 바꿔 보기](index.html#exercise02)

정상 태스크를 몇 개나 줄일 수 있을까? 용량을 누가 정하는지도 확인한다. [수동으로 늘린 서버를 다음 Terraform 배포가 다시 줄인다면](05-terraform.md)
