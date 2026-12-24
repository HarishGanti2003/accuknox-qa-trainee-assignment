# Results — commands actually run

Environment: Linux VM, Python 3, 2026-12-24 19:19 UTC (2026-12-25 00:49 IST).
Docker and kubectl were **not available** in this environment, so the image
build and Kubernetes deployment were not executed here (see test-cases.csv,
rows TC01–TC06 marked Not Run). The assignment PDF itself was read and
verified: Problem 1 = Wisecow containerisation + Kubernetes + GitHub Actions
CI/CD (CD and TLS are challenge goals), public GitHub repo; Problem 2 = any
two of four script objectives (this pack does 2.1 and 2.4 in Python).

## Syntax validation

```
$ bash -n wisecow.sh
bash -n wisecow.sh OK

$ python3 -m py_compile scripts/system_health.py scripts/app_health.py
py_compile OK

$ python3 -c "yaml.safe_load(...) for each manifest/workflow"
YAML OK .github/workflows/docker-build.yml
YAML OK k8s/deployment.yaml
YAML OK k8s/ingress-tls.yaml
YAML OK k8s/service.yaml

$ command -v docker kubectl
docker: not available
kubectl: not available
```

`wisecow.sh` was fetched unmodified from
https://raw.githubusercontent.com/nyrahul/wisecow/master/wisecow.sh
(port 4499, needs `fortune`, `cowsay`, `nc` — all installed by the
Dockerfile, with `/usr/games` added to PATH). Upstream licence: Apache-2.0
(`LICENSE.wisecow`).

## Problem 2.1 — system health

```
$ python3 scripts/system_health.py
CPU: 7.0%  Memory: 85.8%  Disk /: 0.6%
Top processes by CPU:
      PID COMMAND         %CPU %MEM
     2094 python3          5.4  0.1
      706 hatch            4.7  4.3
        1 systemd          0.0  0.1
      732 hatch-execd      0.0  0.0
       17 systemd-journal  0.0  0.1
ALERT: Memory 85.8% exceeds threshold 80%
exit=1
```

The memory alert is genuine for this VM (85.8% > 80% default threshold), so
exit code 1 is the correct behaviour.

Alert path forced with zero thresholds:

```
$ python3 scripts/system_health.py --cpu 0 --memory 0 --disk 0
CPU: 1.5%  Memory: 85.6%  Disk /: 0.6%
...
ALERT: CPU 1.5% exceeds threshold 0%
ALERT: Memory 85.6% exceeds threshold 0%
ALERT: Disk 0.6% exceeds threshold 0%
exit=1
```

## Problem 2.4 — application health

```
$ python3 scripts/app_health.py https://example.com
UP: https://example.com returned HTTP 200
exit=0

$ python3 scripts/app_health.py http://localhost:9
DOWN: http://localhost:9 -> unreachable (<urlopen error [Errno 111] Connection refused>)
exit=1

$ python3 scripts/app_health.py https://example.com/does-not-exist-404
DOWN: https://example.com/does-not-exist-404 -> HTTP 404
exit=1
```
