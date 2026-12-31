# 외부 자료와 고지

[전체 목차](README.md) · [통합 출처](SOURCES.md)

다음 표의 원본 링크는 검토한 커밋으로 고정했습니다. 포함된 외부 차트와 템플릿 부분에는 [Apache License 2.0](infrastructure/containers/third_party/charts/LICENSE)이 적용됩니다. 표의 라이선스 파일은 각 프로젝트에서 받은 전문입니다. 동일한 두 전문은 한 곳에 두었습니다. 이 고지는 저장소의 자체 작성 자료 전체에 라이선스를 부여하지 않습니다.

| 소스 | 비교한 릴리스 | 원문 |
| --- | --- | --- |
| [karpenter](https://github.com/aws/karpenter-provider-aws/tree/3298d9152423198feef64bb1d02036ac6fdd65e5/charts/karpenter) | [v1.1.1](https://github.com/aws/karpenter-provider-aws/tree/3298d9152423198feef64bb1d02036ac6fdd65e5) | [LICENSE](infrastructure/containers/third_party/karpenter/LICENSE) · [NOTICE](infrastructure/containers/third_party/karpenter/NOTICE) |
| [cert-manager](https://github.com/cert-manager/cert-manager/tree/33df0f22ab5753b942ce2deb36d7e452bc78e49d/deploy/charts/cert-manager) | [v1.16.2](https://github.com/cert-manager/cert-manager/tree/33df0f22ab5753b942ce2deb36d7e452bc78e49d) | [LICENSE](infrastructure/containers/third_party/charts/LICENSE) |
| [kube-prometheus-stack](https://github.com/prometheus-community/helm-charts/tree/de8665b03244e3234d32cbe903afe26ffb76f2af/charts/kube-prometheus-stack) | [kube-prometheus-stack-66.3.1](https://github.com/prometheus-community/helm-charts/tree/de8665b03244e3234d32cbe903afe26ffb76f2af) | [LICENSE](infrastructure/containers/third_party/charts/LICENSE) |
| [Helm](https://github.com/helm/helm/blob/cfd07493f46efc9debd9cc1b02a0961186df7fdf/pkg/chartutil/create.go) | [v3.16.3](https://github.com/helm/helm/tree/cfd07493f46efc9debd9cc1b02a0961186df7fdf) | [LICENSE](infrastructure/containers/third_party/helm/LICENSE) |
| [Kubebuilder](https://github.com/kubernetes-sigs/kubebuilder/tree/6c08ed1db5804042509a360edd971ebdc4ae04d8/pkg/plugins/golang/v4/scaffolds/internal/templates) | [v4.0.0](https://github.com/kubernetes-sigs/kubebuilder/tree/6c08ed1db5804042509a360edd971ebdc4ae04d8) | [LICENSE](infrastructure/containers/third_party/kubebuilder/LICENSE) |

## 실습용 차트에서 바뀐 점

[인프라 예제](infrastructure/containers/helm-practice/ops/infra/)의 아래 세 디렉터리는 선택한 파일을 축약·수정한 학습 자료입니다. 원본 배포판과 파일 구성 및 기본값이 다릅니다. 통합 과정에서 변경 고지를 추가하고, 개인 연락처 및 인증 예시를 정리했으며, 일부 설명을 바로잡았습니다. 모든 하위 차트와 실행 이미지를 포함하지는 않습니다.

- [Karpenter](infrastructure/containers/helm-practice/ops/infra/karpenter/base/)는 배포, 접근 제어, 서비스 계정 및 중단 예산의 일부를 다룹니다. 로컬 버전은 1.1.1이며 비교한 AWS v1.1.1 태그의 소스 차트에는 1.1.0이 적혀 있습니다. AWS의 [원본 고지](infrastructure/containers/third_party/karpenter/NOTICE)를 함께 보관합니다.
- [cert-manager](infrastructure/containers/helm-practice/ops/infra/cert-manager/base/)는 컨트롤러와 CA injector, 웹훅의 배포 예제입니다. [Jetstack의 v1.16.2 패키지](https://charts.jetstack.io/charts/cert-manager-v1.16.2.tgz)와 해당 태그의 소스 템플릿을 참조했습니다.
- [kube-prometheus-stack](infrastructure/containers/helm-practice/ops/infra/monitoring/kube-prometheus-stack/base/)은 Prometheus와 Alertmanager 리소스의 일부입니다. [66.3.1 패키지](https://github.com/prometheus-community/helm-charts/releases/download/kube-prometheus-stack-66.3.1/kube-prometheus-stack-66.3.1.tgz)와 대조했습니다. 의존 차트와 잠금 파일은 제공하지 않습니다.

## 개발 도구의 기본 양식

- [애플리케이션 차트](infrastructure/containers/helm-practice/ops/charts/)와 [서비스 차트](infrastructure/containers/helm-practice/ops/apps/services/)에서 Helm 기본 양식과 겹치는 템플릿 부분에 적용됩니다. 차트 이름, 리소스, 레이블, 환경 변수와 설명이 실습에 맞게 다릅니다. **Copyright The Helm Authors.** Helm의 LICENSE 부록에 있는 Kubernetes 저작권 문구도 보존했습니다.
- [WebApp 예제](infrastructure/containers/k8s-basic/ops/operator-example/)는 Kubebuilder의 프로젝트 구조와 공통 초기화 방식을 사용합니다. WebApp 타입과 조정 로직은 예제에 맞게 바뀌었고 개인 모듈 경로를 대체했습니다. 기본 양식에 표시된 저작권 문구도 보존했습니다. **Copyright 2022 The Kubernetes Authors.**
- 두 도구의 태그는 양식을 대조한 기준입니다. 원본 작성 시 사용한 도구의 정확한 버전은 알려져 있지 않습니다.

## 다시 배포할 때

[Apache License 2.0 제4조](https://www.apache.org/licenses/LICENSE-2.0)를 참고하세요. 적용 대상과 함께 라이선스 전문과 원본의 관련 고지를 유지하고, 파일을 수정했다면 파일에 변경 사실을 명시하세요. Karpenter 부분과 함께 NOTICE도 전달하세요. 자료에 적힌 상표는 출처 식별을 위한 것입니다.

설치 명령, 링크 또는 의존성 선언만 있는 외부 소프트웨어는 이 트리로 배포하지 않습니다. 별도 패키지를 내려받거나 `update-charts.sh`로 예제를 교체하면 해당 버전과 하위 의존성의 고지를 다시 확인해야 합니다.
