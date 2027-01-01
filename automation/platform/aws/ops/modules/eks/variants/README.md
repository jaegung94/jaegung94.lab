# EKS 개발망 비교

[모듈 안내](../README.md) · [기본 설정](../envs/dev/main.tf) · [원본 대역 패치](original-dev-cidr.patch)

| 네트워크 | terraform-practice | terraform-aws-eks |
| --- | --- | --- |
| VPC | `10.10.0.0/16` | `10.0.0.0/16` |
| Private | `10.10.10.0/24` · `10.10.11.0/24` | `10.0.1.0/24` · `10.0.2.0/24` |
| Public | `10.10.0.0/24` · `10.10.1.0/24` | `10.0.101.0/24` · `10.0.102.0/24` |

원본 16개 파일 중 14개는 통합 전 내용이 같았습니다. 나머지는 위 세 설정이 다른 `main.tf`와 빈 `terraform.tfvars`입니다. 기존 운영 환경의 네트워크 대역을 바꾸면 리소스가 교체될 수 있습니다.

## 사본에서 비교하기

`ops/modules/eks`에서 실행하면 빈 임시 폴더에 패치를 적용하고 원본 대역이 있는 파일 경로를 출력합니다. Terraform은 실행하지 않습니다.

```sh
work=$(mktemp -d)
mkdir -p "$work/envs/dev"
cp envs/dev/main.tf "$work/envs/dev/main.tf"
patch -d "$work" -p1 < variants/original-dev-cidr.patch
printf '%s\n' "$work/envs/dev/main.tf"
```
