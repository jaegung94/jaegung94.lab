[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 블록체인 노드 Kubernetes 배포 가이드

## 1. 개요

블록체인 노드는 대용량 디스크, 재시작 후 데이터 유지 요구사항 때문에 StatefulSet으로 배포.
PVC(PersistentVolumeClaim)로 체인 데이터를 영구 보존하고, Headless Service로 개별 Pod 접근.
거래소 프로덕션에서는 노드를 Kubernetes 외부(전용 서버)에 배치하는 경우도 많음 — 디스크 I/O가 핵심 성능 요소이기 때문.

---

## 2. 개념 설명

### 2.1 왜 StatefulSet인가

| 항목 | Deployment | StatefulSet |
|------|-----------|-------------|
| Pod 이름 | 무작위 | 고정 (`geth-0`, `geth-1`) |
| 볼륨 | 공유 불가 | Pod별 독립 PVC |
| 재시작 순서 | 무작위 | 순서 보장 |
| 블록체인 노드 적합도 | 낮음 | 높음 |

### 2.2 배포 아키텍처

```
[StatefulSet: geth]
  ├── Pod: geth-0
  │     ├── Container: geth (execution client)
  │     ├── Container: prysm (consensus client)
  │     └── PVC: geth-data-0 (2TB SSD)
  │
  └── Pod: geth-1 (archive 노드)
        ├── Container: geth --syncmode archive
        └── PVC: geth-data-1 (16TB SSD)

[Service: geth-rpc] → geth-0:8545 (내부망 RPC)
[Headless Service: geth-headless] → Pod 직접 접근
```

---

## 3. 실습 / 코드 예제

### 3.1 Geth StatefulSet

```yaml
# geth-statefulset.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: geth
  namespace: blockchain
spec:
  serviceName: geth-headless
  replicas: 1
  selector:
    matchLabels:
      app: geth
  template:
    metadata:
      labels:
        app: geth
    spec:
      securityContext:
        runAsUser: 1000
        fsGroup: 1000
      initContainers:
        # JWT 시크릿 생성 (최초 1회)
        - name: init-jwt
          image: alpine
          command: ["/bin/sh", "-c"]
          args:
            - |
              if [ ! -f /data/jwt.hex ]; then
                apk add openssl
                openssl rand -hex 32 > /data/jwt.hex
              fi
          volumeMounts:
            - name: geth-data
              mountPath: /data
      containers:
        - name: geth
          image: ethereum/client-go:stable
          args:
            - --http
            - --http.addr=0.0.0.0
            - --http.port=8545
            - --http.api=eth,net,web3,debug
            - --http.vhosts=*
            - --ws
            - --ws.addr=0.0.0.0
            - --ws.port=8546
            - --ws.api=eth,net,web3
            - --datadir=/data/geth
            - --syncmode=snap
            - --metrics
            - --metrics.addr=0.0.0.0
            - --metrics.port=6060
            - --authrpc.jwtsecret=/data/jwt.hex
            - --authrpc.addr=0.0.0.0
            - --authrpc.port=8551
          ports:
            - name: rpc
              containerPort: 8545
            - name: ws
              containerPort: 8546
            - name: p2p
              containerPort: 30303
              protocol: TCP
            - name: p2p-udp
              containerPort: 30303
              protocol: UDP
            - name: metrics
              containerPort: 6060
            - name: engine-api
              containerPort: 8551
          resources:
            requests:
              memory: "8Gi"
              cpu: "2"
            limits:
              memory: "16Gi"
              cpu: "4"
          volumeMounts:
            - name: geth-data
              mountPath: /data
          readinessProbe:
            exec:
              command:
                - /bin/sh
                - -c
                - |
                  result=$(wget -qO- --post-data='{"jsonrpc":"2.0","method":"eth_syncing","params":[],"id":1}' \
                    --header='Content-Type: application/json' http://localhost:8545)
                  echo $result | grep -q '"result":false'
            initialDelaySeconds: 60
            periodSeconds: 30
  volumeClaimTemplates:
    - metadata:
        name: geth-data
      spec:
        accessModes: ["ReadWriteOnce"]
        storageClassName: gp3  # AWS EBS gp3 (SSD)
        resources:
          requests:
            storage: 2000Gi  # Snap sync: ~1.2TB + 여유분
---
apiVersion: v1
kind: Service
metadata:
  name: geth-rpc
  namespace: blockchain
spec:
  selector:
    app: geth
  ports:
    - name: rpc
      port: 8545
      targetPort: 8545
  type: ClusterIP  # 클러스터 내부에서만 접근
---
apiVersion: v1
kind: Service
metadata:
  name: geth-headless
  namespace: blockchain
spec:
  clusterIP: None  # Headless
  selector:
    app: geth
  ports:
    - port: 8545
```

### 3.2 Namespace 및 NetworkPolicy

```yaml
# namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: blockchain
---
# 블록체인 네임스페이스로의 RPC 접근은 exchange 네임스페이스에서만 허용
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: geth-rpc-policy
  namespace: blockchain
spec:
  podSelector:
    matchLabels:
      app: geth
  policyTypes:
    - Ingress
  ingress:
    # RPC: exchange 네임스페이스에서만 허용
    - from:
        - namespaceSelector:
            matchLabels:
              name: exchange
      ports:
        - protocol: TCP
          port: 8545
    # P2P: 외부 허용 (필수)
    - ports:
        - protocol: TCP
          port: 30303
        - protocol: UDP
          port: 30303
```

### 3.3 StorageClass 설정 (AWS EKS)

```yaml
# storageclass.yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: gp3
provisioner: ebs.csi.aws.com
parameters:
  type: gp3
  iops: "16000"      # 최대 IOPS (블록체인 I/O 집약적)
  throughput: "1000"  # MB/s
volumeBindingMode: WaitForFirstConsumer
allowVolumeExpansion: true
```

---

## 4. 트러블슈팅

### Pod가 재시작 루프에 빠짐 (CrashLoopBackOff)

**증상**
- `kubectl get pods -n blockchain`에서 `CrashLoopBackOff` 상태

**진단 명령어**
```bash
kubectl logs -n blockchain geth-0 --previous
kubectl describe pod -n blockchain geth-0
```

**원인 및 해결**
- JWT 시크릿 없음 → initContainer 로그 확인
- 디스크 가득 참 → PVC 용량 확장
- OOMKilled → 메모리 limits 증가

---

### PVC 용량 부족

**증상**
- `kubectl get events -n blockchain`에 `FailedMount` 또는 디스크 풀 경고

**해결 방법**
```bash
# PVC 용량 확장 (gp3 StorageClass에서만 가능)
kubectl patch pvc geth-data-0 -n blockchain \
  -p '{"spec":{"resources":{"requests":{"storage":"3000Gi"}}}}'

# 확인
kubectl get pvc -n blockchain
```

---

### P2P 피어가 연결 안 됨 (Kubernetes 환경)

**증상**
- `net.peerCount == 0`

**원인**
- P2P 포트(30303)가 Pod 외부에서 접근 불가

**해결 방법**
```yaml
# P2P를 위한 NodePort 또는 LoadBalancer Service 추가
apiVersion: v1
kind: Service
metadata:
  name: geth-p2p
  namespace: blockchain
spec:
  selector:
    app: geth
  ports:
    - name: p2p-tcp
      port: 30303
      targetPort: 30303
      protocol: TCP
    - name: p2p-udp
      port: 30303
      targetPort: 30303
      protocol: UDP
  type: LoadBalancer  # 외부 IP 할당
```

---

## 5. 모니터링 및 확인

### 5.1 Pod 상태 확인

```bash
# Pod 목록 및 상태
kubectl get pods -n blockchain -o wide

# 동기화 상태 확인 (Pod 내부에서)
kubectl exec -n blockchain geth-0 -c geth -- \
  wget -qO- --post-data='{"jsonrpc":"2.0","method":"eth_syncing","params":[],"id":1}' \
  --header='Content-Type: application/json' http://localhost:8545

# 로그 실시간 확인
kubectl logs -n blockchain geth-0 -c geth -f

# 리소스 사용량
kubectl top pods -n blockchain
```

### 5.2 PVC 용량 모니터링

```yaml
- alert: GethPVCAlmostFull
  expr: |
    kubelet_volume_stats_available_bytes{
      namespace="blockchain",
      persistentvolumeclaim=~"geth-data-.*"
    } / kubelet_volume_stats_capacity_bytes{
      namespace="blockchain",
      persistentvolumeclaim=~"geth-data-.*"
    } < 0.15
  for: 5m
  labels:
    severity: critical
  annotations:
    summary: "Geth PVC 15% 미만 남음 — 즉시 확장 필요"
```

---

## 참고 자료

- [Kubernetes StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [AWS EKS EBS CSI Driver](https://docs.aws.amazon.com/eks/latest/userguide/ebs-csi.html)
- 관련 문서: `docs/node-operations/ethereum-node-guide.md`
- 관련 문서: `docs/monitoring/prometheus-setup.md`
