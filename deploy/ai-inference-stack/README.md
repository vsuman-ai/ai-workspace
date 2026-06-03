# AI Inference Stack — Setup Guide

End-to-end guide for deploying the FastAPI sentiment service + NVIDIA Triton inference server on a single-node K3s cluster with GPU support.

---

## Architecture

```
curl → Traefik Ingress (fastapi.local:80)
         │
         ▼
sentiment-classification pod (FastAPI, port 3000)
  image: ai-sentiment:latest
  env:   TRITON_INFERENCE_URL=triton:8001
         SENTIMENT_MODEL_ID=bertweet_sentiment_onnx
         │
         │ gRPC :8001
         ▼
triton pod (nvcr.io/nvidia/tritonserver:24.12-py3)
  model: vsuman-ai/bertweet-sentiment-triton-onnx (HuggingFace)
  GPU:   nvidia.com/gpu: 1
```

The init container inside the triton pod downloads the ONNX model from HuggingFace before Triton starts. The model is stored in an `emptyDir` volume shared between the init container and the Triton container.

---

## Prerequisites

### Hardware
- Machine with an NVIDIA GPU (tested on RTX 4070 Laptop GPU)
- Min 16 GB RAM, 50 GB free disk (model + Triton image is ~10 GB)

### Software versions used
| Tool | Version |
|---|---|
| OS | Ubuntu 24.04.2 LTS |
| Kernel | 6.17.0-22-generic |
| K3s | v1.34.6+k3s1 |
| Helm | v3.20.2 |
| NVIDIA Driver | 580.126.09 |
| NVIDIA Container Toolkit | latest |
| Docker | (for building the sentiment image) |

---

## Part 1 — K3s Setup

### 1.1 Install NVIDIA drivers

Skip if already installed. Verify with:

```bash
nvidia-smi
```

If not installed:

```bash
sudo apt update
sudo apt install -y ubuntu-drivers-common
sudo ubuntu-drivers autoinstall
sudo reboot
```

### 1.2 Install NVIDIA Container Toolkit

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt update && sudo apt install -y nvidia-container-toolkit
```

### 1.3 Configure containerd for NVIDIA (required before K3s)

```bash
sudo nvidia-ctk runtime configure --runtime=containerd
sudo systemctl restart containerd 2>/dev/null || true
```

### 1.4 Install K3s

K3s ships with Traefik (ingress) and containerd built-in. The `--default-runtime` flag is critical for GPU pods.

```bash
curl -sfL https://get.k3s.io | sh -s - \
  --default-runtime=nvidia
```

Wait for K3s to come up:

```bash
sudo k3s kubectl get nodes
# Expected: NAME  STATUS Ready  ROLES control-plane,master
```

### 1.5 Set up kubeconfig for your user

```bash
mkdir -p ~/.kube
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown $USER ~/.kube/config
```

Add to `~/.bashrc` or `~/.zshrc`:

```bash
export KUBECONFIG=~/.kube/config
```

Reload:

```bash
source ~/.bashrc
```

Verify:

```bash
kubectl get nodes -o wide
```

### 1.6 Install the NVIDIA Device Plugin

The device plugin advertises GPU resources to the Kubernetes scheduler.

```bash
kubectl apply -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/v0.19.1/deployments/static/nvidia-device-plugin.yml
```

Wait for it to be ready:

```bash
kubectl rollout status daemonset nvidia-device-plugin -n nvidia-device-plugin
```

**Critical:** The device plugin must run privileged to access `/dev/nvidia*`. If you see `ERROR_NO_PERMISSION` in its logs and `nvidia.com/gpu` shows `0` in allocatable, patch it:

```bash
kubectl patch daemonset nvidia-device-plugin -n nvidia-device-plugin --type=json -p='[
  {"op": "add",     "path": "/spec/template/spec/containers/0/securityContext/privileged",              "value": true},
  {"op": "replace", "path": "/spec/template/spec/containers/0/securityContext/allowPrivilegeEscalation","value": true},
  {"op": "remove",  "path": "/spec/template/spec/containers/0/securityContext/capabilities"}
]'
```

Verify the GPU is allocatable:

```bash
kubectl describe node | grep -A 6 "Allocatable:"
# nvidia.com/gpu: 1  ← must be 1, not 0
```

### 1.7 Install Helm

```bash
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
```

Verify:

```bash
helm version --short
```

---

## Part 2 — Build the Sentiment Image

The sentiment service is built locally with Pants and must be imported into K3s's containerd (K3s does not use the Docker daemon).

### 2.1 Build with Pants

From the repo root:

```bash
pants package ai/sentiment:sentiment-cpu
```

This calls `docker build` internally and tags the image as `ai-sentiment:latest` in Docker.

Verify:

```bash
docker images | grep ai-sentiment
# ai-sentiment   latest   <id>   ...   ~1.1GB
```

### 2.2 Import into K3s containerd

K3s uses containerd, not Docker. You must import the image:

```bash
docker save ai-sentiment:latest | sudo k3s ctr images import -
```

Verify:

```bash
sudo k3s ctr images list | grep ai-sentiment
```

> **Note:** You must re-run this import every time you rebuild the image with `pants package`.

---

## Part 3 — Deploy the AI Inference Stack

### 3.1 Create the HuggingFace token secret

The Triton init container downloads the model from a private HuggingFace repo. Create a K8s secret with your HF token:

```bash
kubectl create namespace ai

kubectl create secret generic hf-token-secret \
  --from-literal=HF_TOKEN=<your_huggingface_token> \
  -n ai
```

Get your token at: https://huggingface.co/settings/tokens

### 3.2 Review values.yaml

Key configuration in `deploy/ai-inference-stack/values.yaml`:

```yaml
namespace: ai

sentiment-classification:
  image:
    repository: ai-sentiment
    tag: latest
    pullPolicy: Never        # Never pull from registry — use local containerd image
  containerPort: 3000
  env:
    TRITON_INFERENCE_URL: "triton:8001"
    SENTIMENT_MODEL_ID: "bertweet_sentiment_onnx"

triton:
  image:
    repository: nvcr.io/nvidia/tritonserver
    tag: "24.12-py3"
  runtimeClassName: nvidia  # required for GPU scheduling
  modelRepository:
    hfRepo: "vsuman-ai/bertweet-sentiment-triton-onnx"
    hfTokenSecret: "hf-token-secret"
    mountPath: /models

ingress:
  enabled: true
  className: traefik
  host: fastapi.local
```

### 3.3 Install the Helm chart

From the repo root:

```bash
helm install ai-inference ./deploy/ai-inference-stack
```

### 3.4 Watch the deployment

```bash
kubectl get pods -n ai -w
```

Expected progression:

```
triton-xxx   0/1   Init:0/1   0   10s    ← downloading model (~30–60s)
triton-xxx   0/1   PodInitializing   0   60s
triton-xxx   1/1   Running    0   90s    ← Triton ready
sentiment-classification-xxx   1/1   Running   0   30s
```

If you need to debug the model download:

```bash
kubectl logs <triton-pod> -n ai -c model-downloader -f
```

### 3.5 Configure local DNS

Add the cluster IP to your `/etc/hosts`:

```bash
echo "192.168.29.196  fastapi.local" | sudo tee -a /etc/hosts
```

Replace `192.168.29.196` with your node's IP if different:

```bash
kubectl get nodes -o wide   # check INTERNAL-IP column
```

---

## Part 4 — Verify the Stack

### 4.1 Check all pods are Running

```bash
kubectl get pods -n ai
```

```
NAME                                     READY   STATUS    RESTARTS
sentiment-classification-xxx             1/1     Running   0
triton-xxx                               1/1     Running   0
```

### 4.2 Check the ingress

```bash
kubectl get ingress -n ai
```

```
NAME                   CLASS     HOSTS           ADDRESS          PORTS
ai-inference-ingress   traefik   fastapi.local   192.168.29.196   80
```

### 4.3 Verify Triton has the model loaded

```bash
curl -s http://fastapi.local/v2/models/bertweet_sentiment_onnx/ready
# Expected: HTTP 200 (empty body = ready)
```

Or check via Triton directly:

```bash
kubectl exec -n ai deploy/triton -- \
  curl -s http://localhost:8000/v2/models/bertweet_sentiment_onnx 2>&1 | python3 -m json.tool
```

---

## Part 5 — API Test

### Single request

```bash
curl -X POST http://fastapi.local/sentiment/predict \
  -H 'Content-Type: application/json' \
  -d '{"content": "hello world how are you?", "platform": "TWITTER"}'
```

Expected response:

```json
[{
  "text": "hello world how are you?",
  "label": "NEU",
  "score": 0.669,
  "logits": [-2.975, 2.049, 1.329],
  "probabilities": {
    "NEG": 0.004,
    "NEU": 0.669,
    "POS": 0.326
  }
}]
```

Test a few sentiment examples:

```bash
# Positive
curl -s -X POST http://fastapi.local/sentiment/predict \
  -H 'Content-Type: application/json' \
  -d '{"content": "This product is absolutely amazing, best purchase ever!", "platform": "TWITTER"}' \
  | python3 -m json.tool

# Negative
curl -s -X POST http://fastapi.local/sentiment/predict \
  -H 'Content-Type: application/json' \
  -d '{"content": "Terrible experience, completely broken and useless.", "platform": "TWITTER"}' \
  | python3 -m json.tool
```

---

## Part 6 — Load Test

### 6.1 Install hey

```bash
# Linux
curl -Lo hey https://hey-release.s3.us-east-2.amazonaws.com/hey_linux_amd64
chmod +x hey && sudo mv hey /usr/local/bin/
```

### 6.2 Basic load test — 200 requests, 10 concurrent

```bash
hey -n 200 -c 10 \
  -m POST \
  -H "Content-Type: application/json" \
  -d '{"content": "This is a great day!", "platform": "TWITTER"}' \
  http://fastapi.local/sentiment/predict
```

### 6.3 Sustained load test — 30 seconds, 20 concurrent

```bash
hey -z 30s -c 20 \
  -m POST \
  -H "Content-Type: application/json" \
  -d '{"content": "This is a great day!", "platform": "TWITTER"}' \
  http://fastapi.local/sentiment/predict
```

Expected output shape:

```
Summary:
  Total:        30.0s
  Slowest:      0.3s
  Fastest:      0.02s
  Average:      0.05s
  Requests/sec: ~380

Status code distribution:
  [200] XXXX responses
```

### 6.4 Check HPA kicked in under load

The chart has autoscaling enabled (1–5 replicas, 70% CPU target). During the load test:

```bash
kubectl get hpa -n ai -w
```

```
NAME                       MINPODS   MAXPODS   REPLICAS   CPU
sentiment-classification   1         5         3          85%
```

### 6.5 Load test with mixed payloads (realistic)

Save to `loadtest_payloads.txt`:

```
{"content": "I love this!", "platform": "TWITTER"}
{"content": "This is terrible.", "platform": "TWITTER"}
{"content": "Just an average day.", "platform": "TWITTER"}
{"content": "Best thing ever made!", "platform": "TWITTER"}
{"content": "Completely disappointed with the result.", "platform": "TWITTER"}
```

Run with `xargs`:

```bash
cat loadtest_payloads.txt | xargs -I{} -P 20 \
  curl -s -X POST http://fastapi.local/sentiment/predict \
  -H 'Content-Type: application/json' \
  -d '{}' -o /dev/null -w "%{http_code}\n"
```

---

## Part 7 — Upgrade Workflow

### Rebuild and redeploy the sentiment image

```bash
# 1. Rebuild
pants package ai/sentiment:sentiment-cpu

# 2. Re-import into k3s
docker save ai-sentiment:latest | sudo k3s ctr images import -

# 3. Restart the pod to pick up the new image
kubectl rollout restart deployment/sentiment-classification -n ai
```

### Upgrade the Helm chart

```bash
helm upgrade ai-inference ./deploy/ai-inference-stack
```

> The Triton deployment uses `strategy: Recreate` — on upgrade it terminates the old GPU pod before scheduling the new one, preventing GPU contention.

---

## Troubleshooting

### `nvidia.com/gpu: 0` in Allocatable

```bash
kubectl logs -n nvidia-device-plugin -l name=nvidia-device-plugin --tail=10
```

If you see `ERROR_NO_PERMISSION`, the device plugin needs to run privileged:

```bash
kubectl patch daemonset nvidia-device-plugin -n nvidia-device-plugin --type=json -p='[
  {"op": "add",     "path": "/spec/template/spec/containers/0/securityContext/privileged",               "value": true},
  {"op": "replace", "path": "/spec/template/spec/containers/0/securityContext/allowPrivilegeEscalation", "value": true},
  {"op": "remove",  "path": "/spec/template/spec/containers/0/securityContext/capabilities"}
]'
```

### Sentiment pod `ImagePullBackOff`

The `ai-sentiment:latest` image is local-only. Make sure it has been imported:

```bash
docker save ai-sentiment:latest | sudo k3s ctr images import -
sudo k3s ctr images list | grep ai-sentiment
```

### Triton init container fails

```bash
kubectl logs <triton-pod> -n ai -c model-downloader
```

Common causes:
- `HF_TOKEN` secret missing → `kubectl get secret hf-token-secret -n ai`
- Invalid token → regenerate at https://huggingface.co/settings/tokens
- Network issue downloading model (~1.5 GB)

### GPU pod stuck Pending after upgrade

Triton uses `strategy: Recreate` but if the old pod wasn't cleaned up:

```bash
kubectl delete pod -n ai -l app.kubernetes.io/name=triton
```

### Check full stack health

```bash
kubectl get pods,svc,ingress,hpa -n ai
```
