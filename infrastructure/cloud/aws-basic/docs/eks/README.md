# EKS Docs

EKS 클러스터, 노드, 네트워크, 스토리지, 보안, 오토스케일링 운영 문서를 모아둔 폴더입니다.

## 범위

- VPC CNI, Cilium, CoreDNS, Network Policy 운영
- Managed Node Group, Karpenter, Cluster Autoscaler 비교
- IRSA, Secrets, Pod Security, 리소스 요청/제한 설계
- EBS/EFS CSI, 업그레이드, 드레인/코든 운영

## 문서 목록

| 문서 | 설명 |
|------|------|
| [eks-cilium-cni.md](eks-cilium-cni.md) | Cilium CNI 도입과 VPC CNI 대체 전략 |
| [eks-coredns-tuning.md](eks-coredns-tuning.md) | CoreDNS 성능 튜닝과 장애 대응 |
| [eks-efs-csi-storageclass.md](eks-efs-csi-storageclass.md) | EFS CSI Driver와 StorageClass 운영 |
| [eks-eip-ip-strategy.md](eks-eip-ip-strategy.md) | 노드 EIP 한도와 IP 주소 전략 |
| [eks-hpa-vpa.md](eks-hpa-vpa.md) | HPA/VPA 기반 Pod 오토스케일링 |
| [eks-imagepullpolicy.md](eks-imagepullpolicy.md) | ImagePullPolicy 설정과 배포 영향 |
| [eks-irsa.md](eks-irsa.md) | IRSA 기반 Pod 단위 AWS 권한 부여 |
| [eks-karpenter-iam-deep-dive.md](eks-karpenter-iam-deep-dive.md) | Karpenter IAM 권한과 노드 프로비저닝 원리 |
| [eks-karpenter-nodepool-schedule.md](eks-karpenter-nodepool-schedule.md) | NodePool 스케줄 기반 비용 절감 |
| [eks-karpenter-vs-cluster-autoscaler.md](eks-karpenter-vs-cluster-autoscaler.md) | Karpenter와 Cluster Autoscaler 비교 |
| [eks-managed-nodegroup.md](eks-managed-nodegroup.md) | 관리형 노드그룹과 자체 관리 노드그룹 비교 |
| [eks-network-policy.md](eks-network-policy.md) | Network Policy 적용과 격리 전략 |
| [eks-networking-vpc-cni.md](eks-networking-vpc-cni.md) | VPC CNI 동작과 Pod IP 고갈 문제 |
| [eks-node-drain-cordon.md](eks-node-drain-cordon.md) | 노드 드레인/코든과 PDB 운영 |
| [eks-persistent-volume.md](eks-persistent-volume.md) | EBS/EFS CSI 기반 PersistentVolume 운영 |
| [eks-pod-security.md](eks-pod-security.md) | Pod Security Admission과 SecurityContext |
| [eks-resource-requests-limits.md](eks-resource-requests-limits.md) | CPU/Memory Requests와 Limits 설계 |
| [eks-secrets-management.md](eks-secrets-management.md) | External Secrets와 Secrets Manager 연동 |
| [eks-upgrade-strategy.md](eks-upgrade-strategy.md) | EKS 클러스터 버전 업그레이드 전략 |
| [eks-vpc-cni-custom-networking.md](eks-vpc-cni-custom-networking.md) | Custom Networking으로 Pod IP 대역 분리 |

## 함께 볼 문서

- `../../ops/cli/eks-queries.sh`
- `../../ops/sdk/eks_queries.py`
