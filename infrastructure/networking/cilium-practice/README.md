[jaegung94.lab](../../../README.md) / [Infrastructure](../../README.md) / [네트워크와 서버](../README.md)

# Cilium

Cilium 정책으로 Pod 간 통신을 제한하고 [Hubble](docs/05-observability/hubble-guide.md)에서 어떤 요청이 허용되거나 차단됐는지 확인합니다.

- **환경**　EKS / Cilium 1.16.x (ENI mode)
- **네임스페이스**　CNI `kube-system` · app `default`

---

## 목차

[예제 파일](examples/) · [원본 AI 작업 지침](assistant-guide.md)

- [학습 순서](#학습-순서)
- [문서 목록](#문서-목록)
  - [Installation](#installation-2-docs)
  - [Architecture](#architecture-1-doc)
  - [Security](#security-3-docs)
  - [Observability](#observability-3-docs)
  - [Networking](#networking-4-docs)
  - [Service Mesh](#service-mesh-1-doc)
  - [Operations](#operations-3-docs)
- [Manifest Structure](#manifest-structure)
- [핵심 개념 요약](#핵심-개념-요약)

---

<a id="learning-path"></a>

## 학습 순서

```
1. Installation      → docs/01-installation/
   ├── Install Cilium on EKS (ENI mode, kube-proxy replacement)
   └── Upgrade Cilium (rolling upgrade, rollback)

2. Core Concepts     → docs/02-architecture/
   └── eBPF, Cilium Agent, Operator, Hubble architecture

3. Advanced Topics
   ├── Security      → docs/04-security/       (NetworkPolicy, WireGuard, FQDN Egress)
   ├── Observability → docs/05-observability/   (Hubble, Prometheus metrics, Grafana)
   ├── Networking    → docs/03-networking/      (BPF LB, Egress Gateway, BGP, ENI mode)
   └── Service Mesh  → docs/06-service-mesh/   (Sidecar-less mTLS, L7 policy)

4. Operations        → docs/07-operations/
   ├── Troubleshooting common issues
   ├── eBPF deep debugging (cilium monitor, BPF maps)
   └── End-to-End hands-on lab
```

---

<a id="documents"></a>

## 문서 목록

### Installation (2 docs)

> Cilium 설치, 업그레이드, Helm 설정

| 파일 | 설명 |
|------|-------------|
| [install.md](./docs/01-installation/install.md) | Install Cilium on EKS via Helm (ENI mode, kube-proxy replacement) |
| [cilium-upgrade.md](./docs/01-installation/cilium-upgrade.md) | Upgrade Cilium — Helm rolling upgrade, rollback, compatibility checks |

---

### Architecture (1 doc)

> eBPF 기반 아키텍처, 컴포넌트 구조, 패킷 흐름

| 파일 | 설명 |
|------|-------------|
| [architecture-guide.md](./docs/02-architecture/architecture-guide.md) | Cilium architecture — eBPF, Agent, Operator, Hubble, ENI mode |

---

### Security (3 docs)

> 네트워크 정책, 암호화, FQDN 기반 Egress 제어

| 파일 | 설명 |
|------|-------------|
| [network-policy-guide.md](./docs/04-security/network-policy-guide.md) | Network policies — K8s NetworkPolicy, CiliumNetworkPolicy, Zero Trust patterns |
| [wireguard-encryption-guide.md](./docs/04-security/wireguard-encryption-guide.md) | WireGuard transparent encryption — node-to-node encryption, key management |
| [fqdn-egress-policy.md](./docs/04-security/fqdn-egress-policy.md) | FQDN-based egress policies — DNS proxy, external API allowlisting |

---

### Observability (3 docs)

> Hubble, Prometheus 메트릭, Grafana 대시보드

| 파일 | 설명 |
|------|-------------|
| [hubble-guide.md](./docs/05-observability/hubble-guide.md) | Hubble — real-time flow observation, UI, Prometheus metrics |
| [prometheus-metrics.md](./docs/05-observability/prometheus-metrics.md) | Prometheus metrics — Cilium Agent/Hubble metrics, alert rules, ServiceMonitor |
| [grafana-dashboard-guide.md](./docs/05-observability/grafana-dashboard-guide.md) | Grafana dashboards — official dashboard import, custom panels, PromQL queries |

---

### Networking (4 docs)

> BPF 로드밸런싱, Egress Gateway, BGP, ENI 모드

| 파일 | 설명 |
|------|-------------|
| [load-balancing-guide.md](./docs/03-networking/load-balancing-guide.md) | BPF load balancing — kube-proxy replacement, DSR, Maglev hashing |
| [egress-gateway-guide.md](./docs/03-networking/egress-gateway-guide.md) | Egress Gateway — route pod traffic through fixed EIP |
| [bgp-guide.md](./docs/03-networking/bgp-guide.md) | BGP Control Plane — advertise LoadBalancer IPs via BGP |
| [eni-mode-guide.md](./docs/03-networking/eni-mode-guide.md) | ENI mode deep dive — IPAM, instance IP limits, prefix delegation, subnet management |

---

### Service Mesh (1 doc)

> 사이드카 없는 eBPF 기반 서비스 메시

| 파일 | 설명 |
|------|-------------|
| [service-mesh-guide.md](./docs/06-service-mesh/service-mesh-guide.md) | Cilium Service Mesh — sidecar-less mTLS, L7 policies, traffic management |

---

### Operations (3 docs)

> 트러블슈팅, E2E 실습, eBPF 디버깅

| 파일 | 설명 |
|------|-------------|
| [troubleshooting-guide.md](./docs/07-operations/troubleshooting-guide.md) | Common issues and diagnostic commands |
| [e2e-practice.md](./docs/07-operations/e2e-practice.md) | End-to-End lab (install → policy → Hubble observation) |
| [cilium-debug-guide.md](./docs/07-operations/cilium-debug-guide.md) | eBPF debugging — cilium monitor, BPF map inspection, packet tracing |

---

## Manifest Structure

```
examples/
├── network-policy.yaml          # K8s NetworkPolicy examples
├── cilium-network-policy.yaml   # CiliumNetworkPolicy examples (L7, FQDN, gRPC)
└── egress-gateway.yaml          # CiliumEgressGatewayPolicy example

helm/
├── values.yaml                  # dev/test Helm values
└── values-prod.yaml             # production Helm values (HA, WireGuard, XDP)
```

---

<a id="key-concept-summary"></a>

## 핵심 개념 요약

**eBPF** is the core technology powering Cilium — programs run in kernel space for packet processing.

```
┌─────────────────────────────────────────────────────────────┐
│                        EKS Node                             │
│                                                             │
│  Pod A ──eBPF hook──▶ Cilium Agent ──▶ Policy Engine        │
│                            │                                │
│                     eBPF Map (kernel)                       │
│                            │                                │
│  Pod B ◀──eBPF hook────────┘                                │
│                                                             │
│  Hubble (Observer) ──▶ Hubble Relay ──▶ Hubble UI / CLI    │
└─────────────────────────────────────────────────────────────┘

Cilium Operator ──▶ IPAM (ENI 모드) ──▶ AWS EC2 ENI API
```

| Component | Role |
|-----------|------|
| **Cilium Agent** | Per-node daemon: loads eBPF programs, enforces policies |
| **Cilium Operator** | IPAM management, CRD handling, garbage collection |
| **eBPF Maps** | Kernel-space state for packet forwarding and filtering |
| **Hubble** | eBPF-based network flow observation (L3/L4/L7) |
| **Hubble Relay** | Aggregates flows across the entire cluster |
| **Hubble UI** | Real-time service map visualization |

---

## References

- [Cilium Documentation](https://docs.cilium.io/en/stable/)
- [Cilium GitHub](https://github.com/cilium/cilium)
- [Cilium Helm Chart](https://github.com/cilium/cilium/tree/main/01-installation/kubernetes/cilium)
- [Cilium on EKS](https://docs.cilium.io/en/stable/installation/k8s-install-helm/)
- [eBPF Documentation](https://ebpf.io/)

[주제별 문서](docs/README.md)

<details>
<summary>관련 파일과 참고 자료</summary>

- [Agent: Cilium Doc Writer](agents/doc-writer.md)
- [Agent: Cilium Network Advisor](agents/network-advisor.md)
- [Agent: Cilium Security Reviewer](agents/security-reviewer.md)
- [Agent: Traffic Analyzer](agents/traffic-analyzer.md)
- [Cilium 코드 작성 규칙 (Cilium Code Conventions)](rules/cilium-conventions.md)
- [문서 작성 규칙 (Doc Writing Rules)](rules/doc-writing.md)
- [모니터링 작성 기준 (Monitoring Guidelines)](rules/monitoring.md)
- [보안 체크리스트 (Security Checklist)](rules/security-checklist.md)
- [templates/incident-report.md](templates/incident-report.md)
- [templates/runbook.md](templates/runbook.md)
- [templates/service-doc.md](templates/service-doc.md)
- [진단 명령어](tool-examples/claude/commands/add-troubleshooting.md)
- [tool-examples/claude/commands/new-doc.md](tool-examples/claude/commands/new-doc.md)
- [tool-examples/claude/commands/new-runbook.md](tool-examples/claude/commands/new-runbook.md)
- [tool-examples/claude/commands/review-doc.md](tool-examples/claude/commands/review-doc.md)
- [tool-examples/claude/commands/search-kb.md](tool-examples/claude/commands/search-kb.md)

</details>
