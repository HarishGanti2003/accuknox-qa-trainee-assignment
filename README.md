# AccuKnox QA Trainee Practical Assessment — Harish Ganti

Submission for the AccuKnox QA Trainee practical assessment (assignment PDF:
*Accuknox-QA-Trainee-Practical-Assessment_2024.pdf*, linked from the
assignment form).

## Problem 1: Containerise and deploy Wisecow on Kubernetes

Wisecow is a tiny bash web server (from
[nyrahul/wisecow](https://github.com/nyrahul/wisecow), Apache-2.0 — see
`LICENSE.wisecow`) that serves a `fortune` quote through `cowsay` on port
**4499** using `nc`.

### Architecture

```
GitHub push to main
      │
      ▼
GitHub Actions (.github/workflows/docker-build.yml)
  build image ──► push ghcr.io/<github-username>/wisecow:latest (+ :<commit-sha>)
      │
      ▼
Kubernetes
  Deployment wisecow (2 replicas, readiness/liveness TCP probes on 4499)
      │
  Service wisecow (LoadBalancer, port 80 ──► 4499)
      │
  Ingress wisecow (challenge: TLS via cert-manager + Let's Encrypt)
```

### Files

| File | Purpose |
|---|---|
| `wisecow.sh` | Application source (upstream, unmodified) |
| `Dockerfile` | Ubuntu 22.04 image with `fortune-mod`, `cowsay`, `netcat-openbsd`; exposes 4499 |
| `k8s/deployment.yaml` | 2-replica Deployment with probes and resource requests/limits |
| `k8s/service.yaml` | LoadBalancer Service, 80 → 4499 |
| `k8s/ingress-tls.yaml` | Challenge goal: HTTPS Ingress (ingress-nginx + cert-manager) |
| `.github/workflows/docker-build.yml` | CI: build + push image to GHCR on every push to `main` |
| `scripts/system_health.py` | Problem 2, objective 1 |
| `scripts/app_health.py` | Problem 2, objective 4 |
| `test-cases.csv` | Test cases with actual results where run |
| `RESULTS.md` | Commands actually run and their real output |

### Build and run locally

```bash
docker build -t wisecow .
docker run --rm -p 4499:4499 wisecow
# open http://localhost:4499  (or: curl http://localhost:4499)
python3 scripts/app_health.py http://localhost:4499
```

Note: Ubuntu installs `fortune`/`cowsay` under `/usr/games`, which is not on
the default `PATH`; the Dockerfile adds it, otherwise `wisecow.sh` fails its
own prerequisite check inside the container.

### CI (GitHub Actions)

Every push to `main` (or a manual *workflow_dispatch* run) builds the image
and pushes it to GitHub Container Registry as
`ghcr.io/<github-username>/wisecow:latest` and `.../wisecow:<commit-sha>`,
using the built-in `GITHUB_TOKEN` (`packages: write`). No extra secrets are
needed for the build/push step.

### Deploy to Kubernetes

```bash
# 1. In k8s/deployment.yaml replace your-github-username with your GitHub
#    username. If the GHCR package is private, set it to public in GitHub
#    (Packages → wisecow → Package settings) or add imagePullSecrets.
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl rollout status deployment/wisecow
kubectl get pods,svc -l app=wisecow
# open the Service external IP in a browser
```

### Challenge goals — status and honest limitations

- **Continuous Deployment:** not wired to a live cluster (no cluster or
  kubeconfig was available while preparing this). The workflow documents the
  deploy step: store a kubeconfig as the `KUBECONFIG` GitHub secret and run
  `kubectl set image deployment/wisecow wisecow=ghcr.io/<username>/wisecow:<sha>`
  after a successful build. I have **not** claimed a live CD deployment.
- **TLS:** `k8s/ingress-tls.yaml` is ready to apply, but it needs an
  ingress-nginx controller, cert-manager with a `letsencrypt-prod`
  ClusterIssuer, and a real domain pointing at the ingress. Replace
  `wisecow.example.com` with that domain. No live HTTPS endpoint is claimed.
- Docker/Kubernetes execution was not available in the environment where
  this pack was assembled, so image build, rollout, Service and TLS rows in
  `test-cases.csv` are marked **Not Run** with reasons; YAML syntax, shell
  syntax and both Python scripts were validated/executed (see `RESULTS.md`).

## Problem 2: two objectives chosen (Python)

### 2.1 System Health Monitoring — `scripts/system_health.py`

Checks CPU %, memory %, disk % and top processes (reads `/proc`, no
third-party packages). Prints `ALERT: ...` for each metric over its threshold
(default 80%) and exits 1 if any alert fired, else 0.

```bash
python3 scripts/system_health.py                 # defaults: 80/80/80, path /
python3 scripts/system_health.py --cpu 90 --disk 70 --path /home
```

### 2.4 Application Health Checker — `scripts/app_health.py`

Reports **UP** (HTTP 2xx/3xx, exit 0) or **DOWN** (4xx/5xx, timeout or
connection error, exit 1), with optional retries.

```bash
python3 scripts/app_health.py http://localhost:4499
python3 scripts/app_health.py https://example.com --timeout 5 --retries 2
```

Real outputs from running both scripts are in `RESULTS.md`.

## Test cases

`test-cases.csv` is sheet-ready (import into Google Sheets): ID, Scenario,
Steps, Expected Result, Actual Result, Status, Priority, Severity. Actual
results are filled only for tests that were actually executed.

## Attribution

`wisecow.sh` is from https://github.com/nyrahul/wisecow under the Apache
License 2.0 (`LICENSE.wisecow`). Everything else in this repo was written for
this assessment.
