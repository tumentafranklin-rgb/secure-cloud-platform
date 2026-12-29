# Supply Readiness Tracker

![ci](https://github.com/tumentafranklin-rgb/secure-cloud-platform/actions/workflows/ci.yml/badge.svg)

A small API that answers three questions: what equipment do we have, what is
running low, and how much of it is ready to use? The focus of the project is
building and delivering it securely.

Personal project. All data is made up.

## How it works

```mermaid
flowchart LR
    push[Push to GitHub] --> test[Tests, Bandit, pip-audit]
    push --> infra[Terraform validate and scan]
    test --> image[Build and scan container]
    image --> run[Start with locks on]
```

The AWS design, written in Terraform:

```mermaid
flowchart LR
    subgraph vpc[Private network, no internet access]
        app[App on ECS Fargate]
        doors[VPC endpoints]
    end
    app --> doors
    doors --> ecr[Image registry]
    doors --> logs[CloudWatch logs]
```

## Try it

```bash
docker build -t secure-cloud-platform:local .
docker run --rm -p 127.0.0.1:8090:8090 --read-only --tmpfs /tmp \
  --cap-drop ALL --security-opt no-new-privileges \
  secure-cloud-platform:local
```

| Address | What it shows |
|---|---|
| `GET /health` | Is the app running? |
| `GET /equipment` | All equipment |
| `POST /equipment` | Add an item |
| `GET /low-stock` | Items below their minimum, and how many to order |
| `GET /readiness` | Percent of equipment ready to use |

## Security choices

- The container runs as a normal user with read-only files and no extra Linux powers.
- The pipeline fails on high or critical findings in the container or the Terraform.
- GitHub Actions are pinned to exact commits, because version tags can be moved.
- The app has no route to the internet and no AWS permissions of its own.
- Image tags in AWS cannot be overwritten.

## Problems I solved

**The scan blocked my build.** Trivy found CVE-2025-47273 in `setuptools`, which
was not in my requirements. It came from pip inside the base image. The app does
not need pip to run, so I removed it instead of ignoring the finding.

**A security lock caused an error.** Gunicorn tried to write a control file to a
read-only disk. I kept the lock and turned off the feature I did not need.

## Status and limits

- The Terraform is validated and scanned, but **not deployed to AWS yet**.
- Equipment is kept in memory, so it resets when the app restarts.
- There is no login. A real system would need one, plus a database.

I built this with an AI assistant as a guide, running and checking each step myself.