# Spring Boot DevOps GitOps | Full-Stack CI/CD Assessment

![Java](https://img.shields.io/badge/Java-17-orange) ![Spring Boot](https://img.shields.io/badge/Spring%20Boot-3.2.9-green) ![Kubernetes](https://img.shields.io/badge/Kubernetes-Minikube-blue) ![GitOps](https://img.shields.io/badge/GitOps-Argo%20CD-purple)

An end-to-end DevOps assessment project demonstrating a **Spring Boot REST API**, **Maven tests**, **Docker containerization**, **GitHub Actions CI/CD**, **Kubernetes on Minikube**, and **Argo CD automated GitOps deployment**.

- **Source repository:** https://github.com/godevopseasy-collab/springboot-devops-gitops
- **Container registry:** Docker Hub, repository `devops-demo` under the configured `DOCKERHUB_USERNAME`
- **Kubernetes cluster:** `devops-assessment` (local Minikube)
- **Application namespace:** `devops-demo`
- **Argo CD application:** `devops-demo`

> **Verification evidence:** Four GitHub Actions jobs were reported successful; a browser screenshot showed `/actuator/health` with `status: UP`; and the Argo CD UI showed `devops-demo` **Healthy** and **Synced**. Screenshots and command output should be captured from the actual environment and committed to `screenshots/`. These observations do not replace a fresh automated redeployment test.

## 1. Architecture and delivery flow

1. Developer commits application code and pushes to the `main` branch in GitHub.
2. **Build and Test:** GitHub Actions runs `mvn -B clean verify` and uploads the JAR artifact.
3. **Docker Build and Push:** GitHub Actions builds a multi-stage Docker image and publishes `latest` and immutable Git-SHA tags to Docker Hub.
4. **Update GitOps:** The workflow writes the new SHA-tagged image reference into `k8s/deployment.yaml`, commits the change, and pushes it to Git.
5. **Verify Pipeline:** The final GitHub Actions job confirms that its upstream jobs completed successfully. It does **not** independently test the live Kubernetes deployment.
6. **Argo CD:** Watches the `k8s/` path in the GitHub repository and automatically reconciles the desired state into the Minikube cluster.
7. **Kubernetes:** Runs the Spring Boot workload behind a ClusterIP Service. A local `kubectl port-forward` makes it available in a browser.

This is **pull-based GitOps**: GitHub Actions does not directly deploy to Kubernetes. Argo CD pulls the desired manifests from Git.

## 2. Technology stack

| Layer | Technology |
| --- | --- |
| Application | Java 17, Spring Boot 3.2.9, Spring Web, Actuator |
| Build and tests | Maven, Spring Boot Test / MockMvc |
| Container | Docker, multi-stage Dockerfile |
| Registry | Docker Hub |
| CI/CD | GitHub Actions (4 dependent jobs) |
| Kubernetes | Minikube, kubectl, Kustomize |
| GitOps | Argo CD with automated sync, pruning and self-heal |
| Source control | Git and GitHub (`main`) |

## 3. Project structure

```text
springboot-devops-gitops/
├── .github/workflows/ci-cd.yml   # Four-job GitHub Actions pipeline
├── argocd/application.yaml       # Argo CD Application
├── k8s/
│   ├── namespace.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   └── kustomization.yaml
├── scripts/update_image.py       # CI GitOps image-tag update
├── src/main/java/com/example/devops/
│   ├── DevopsApplication.java
│   └── ApiController.java
├── src/main/resources/application.properties
├── src/test/java/com/example/devops/ApiControllerTest.java
├── screenshots/                 # Actual assessment evidence
├── .dockerignore
├── .gitignore
├── Dockerfile
├── pom.xml
└── README.md
```

## 4. REST API endpoints

| Endpoint | Purpose | Expected result |
| --- | --- | --- |
| `GET /` | Welcome/status message | Human-readable response |
| `GET /api/hello` | Sample REST endpoint | JSON greeting with `status: ok` |
| `GET /actuator/health` | Actuator health | JSON with `status: UP` when healthy |
| `GET /actuator/health/liveness` | Kubernetes liveness probe | Health status |
| `GET /actuator/health/readiness` | Kubernetes readiness probe | Health status |

Example browser URLs **while port forwarding is active**:

- http://localhost:8080/
- http://localhost:8080/api/hello
- http://localhost:8080/actuator/health

The health endpoint was observed responding with `UP`. The application is **locally accessible**, not publicly exposed to the internet.

## 5. Prerequisites

- Windows 11 (the assessment was run on Windows 11 Home Single Language), or another supported host OS
- Java 17 and Maven (for local builds)
- Git
- Docker Desktop with Linux container engine running
- Minikube and kubectl
- GitHub repository with Actions enabled
- Docker Hub account and public `devops-demo` repository
- Internet access for GitHub Actions, registry pushes, dependency downloads, and Argo CD Git retrieval

**Resource note:** The assessment machine reported approximately 7.35 GB usable RAM. A previous Minikube profile with ~1.76 GiB memory was unstable. The working `devops-assessment` profile was created with **2 CPUs and 3072 MB memory**. A single Spring Boot replica is recommended for this limited-memory local setup; verify the committed `replicas` value in `k8s/deployment.yaml`.

## 6. Build and test locally

From the repository root:

```powershell
mvn clean verify
mvn spring-boot:run
```

In a browser, open `http://localhost:8080/api/hello` and `http://localhost:8080/actuator/health`. Stop the local application before using port 8080 for Kubernetes port forwarding.

## 7. Docker build and test

Substitute your actual Docker Hub username:

```powershell
docker build -t YOUR_DOCKERHUB_USERNAME/devops-demo:local .
docker run --rm -p 8080:8080 YOUR_DOCKERHUB_USERNAME/devops-demo:local
```

Visit `http://localhost:8080/actuator/health`. The Dockerfile uses a Maven build stage and a Java runtime stage, and runs the application as a non-root user.

## 8. GitHub Actions CI/CD configuration

The workflow is located at `.github/workflows/ci-cd.yml` and has four jobs:

| Job | Function |
| --- | --- |
| `build-test` | Checkout, Java 17 setup, Maven verification, upload JAR |
| `docker-build-push` | Build and publish SHA-tagged and `latest` Docker images |
| `update-gitops` | Update Kubernetes image reference in Git |
| `verify-pipeline` | Confirm previous jobs succeeded |

### Repository secrets

In GitHub, open **Settings → Secrets and variables → Actions** and configure:

| Secret | Meaning |
| --- | --- |
| `DOCKERHUB_USERNAME` | Actual Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub access token with image-push permission |

Do **not** commit tokens or passwords. The workflow also requires permission to write the GitOps manifest commit to `main` (`contents: write`, subject to repository rules and branch protection).

### Trigger and verification

Push a source change to `main`. Open the repository's **Actions** tab and confirm all four jobs succeed. Pull requests run the build/test job; image publishing is limited to pushes. GitOps-only commits should not cause an endless workflow loop.

Verify Docker Hub has both `latest` and a Git-SHA image tag. Then inspect the `image:` field in `k8s/deployment.yaml` and confirm it references the published SHA tag.

## 9. Create and verify Minikube cluster

The successful local cluster used a separate profile to avoid the resource constraints of the original `minikube` profile:

```powershell
minikube start -p devops-assessment --driver=docker --memory=3072 --cpus=2
kubectl config use-context devops-assessment
kubectl get nodes
kubectl get pods -n kube-system
```

Expected: the `devops-assessment` node is `Ready`, and Kubernetes system pods are running. Confirm resource usage with:

```powershell
docker stats --no-stream devops-assessment
```

If your PC has limited RAM, stop unused Minikube profiles rather than running multiple clusters concurrently. Do not delete a cluster that contains resources you want to preserve.

## 10. Install Argo CD

The standard installation includes the Argo CD web UI:

```powershell
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl get pods -n argocd
kubectl rollout status deployment/argocd-server -n argocd --timeout=300s
```

The assessment environment showed all seven standard Argo CD pods as `1/1 Running` with zero restarts.

### Connect the Git repository

Confirm `argocd/application.yaml` contains:

```yaml
source:
  repoURL: https://github.com/godevopseasy-collab/springboot-devops-gitops.git
  targetRevision: main
  path: k8s
```

Also confirm `syncPolicy.automated` is enabled with `prune: true` and `selfHeal: true`. Then apply:

```powershell
kubectl apply -f argocd/application.yaml
kubectl get applications -n argocd
```

The observed Argo CD dashboard showed application **`devops-demo` Healthy and Synced**, tracking the `main` branch and `k8s` path in the `devops-demo` namespace.

### Argo CD dashboard

In a separate terminal:

```powershell
kubectl port-forward svc/argocd-server -n argocd 8081:443
```

Open https://localhost:8081. A self-signed local certificate warning may appear.

Retrieve the initial administrator password in **another** PowerShell terminal (do not include the result in screenshots):

```powershell
$password = kubectl get secret argocd-initial-admin-secret -n argocd -o jsonpath="{.data.password}"
[System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($password))
```

Login as `admin` using that password. Change the initial password for continued use.

## 11. Verify Kubernetes application deployment

```powershell
kubectl get pods -n devops-demo
kubectl get deployments -n devops-demo
kubectl get svc -n devops-demo
kubectl rollout status deployment/devops-demo -n devops-demo --timeout=300s
kubectl get applications -n argocd
```

Check that the deployment's Ready count matches the committed replica count (preferably `1/1` on the 3 GB cluster), and that Argo CD reports `Synced` and `Healthy`.

Expose the application locally:

```powershell
kubectl port-forward svc/devops-demo 8080:80 -n devops-demo
```

Keep the terminal open, then browse to:

- http://localhost:8080/
- http://localhost:8080/api/hello
- http://localhost:8080/actuator/health

The browser health-check screenshot showed `status: UP` and the `liveness` and `readiness` groups.

## 12. End-to-end GitOps change demonstration

To demonstrate automated delivery, rather than just a healthy initial deployment:

1. Edit the greeting returned by `src/main/java/com/example/devops/ApiController.java`.
2. Commit and push the change to `main`.
3. Confirm **all four GitHub Actions jobs** succeed.
4. Confirm Docker Hub contains the new SHA-tagged image.
5. Confirm `k8s/deployment.yaml` was updated by the GitOps job.
6. Confirm Argo CD synchronizes the new desired state and returns to `Synced` and `Healthy`.
7. Refresh `http://localhost:8080/api/hello` and confirm the new greeting appears.

Capture actual evidence of each step. This final change test is recommended and should not be claimed as completed unless performed.

## 13. Required screenshot evidence (12 screenshots)

Save real, labeled screenshots under `screenshots/`. Include timestamps or clear labels and hide secrets.

| # | File | What it should show |
| --- | --- | --- |
| 01 | `01-source-code.png` | Spring Boot source tree / controller |
| 02 | `02-maven-build.png` | Successful Maven build |
| 03 | `03-maven-tests.png` | Passing test results |
| 04 | `04-docker-image.png` | Docker Hub image and tags |
| 05 | `05-github-actions.png` | Four successful GitHub Actions jobs |
| 06 | `06-minikube.png` | Minikube context and Ready node |
| 07 | `07-kubernetes-pods.png` | Spring Boot pod Ready |
| 08 | `08-kubernetes-deployment.png` | Deployment Ready status |
| 09 | `09-kubernetes-service.png` | Service details |
| 10 | `10-rest-api.png` | `/api/hello` browser response |
| 11 | `11-health-check.png` | `/actuator/health` with `UP` |
| 12 | `12-argocd.png` | Argo CD application `Healthy` and `Synced` |

The screenshots are **not** embedded here until the real files have been captured and committed.

## 14. Troubleshooting

| Symptom | Suggested check |
| --- | --- |
| `PROVIDER_DOCKER_NOT_RUNNING` | Open Docker Desktop; verify `docker version` and `docker ps` |
| Kubernetes TLS handshake timeout | Check `minikube status`, API readiness, Docker memory, and `minikube logs --problems` |
| `apiserver: Stopped` | Inspect control-plane logs and node memory pressure; avoid blindly deleting the cluster |
| Pod `0/1 Running` | `kubectl describe pods -n devops-demo` and `kubectl logs deployment/devops-demo -n devops-demo` |
| `ImagePullBackOff` | Verify public Docker Hub repository and exact SHA image tag |
| Argo CD `OutOfSync` | Check repository URL, manifest path, sync policy, and application events |
| Port 8080 already in use | Stop the local server or forward to `8082:80` |

**Resource lesson from this assessment:** The original Minikube container had a memory limit of ~1.76 GiB and experienced API instability. A new `devops-assessment` cluster was created with 3 GiB, and its node/system pods were subsequently verified Ready. Keep the workload small on an approximately 8 GB RAM host.

## 15. Submission checklist

- [x] Spring Boot source code and REST API
- [x] Maven build and automated tests configured
- [x] Dockerfile and `.dockerignore`
- [x] Four-job GitHub Actions workflow
- [x] Kubernetes Deployment, Service, Namespace, and Kustomize manifests
- [x] Argo CD Application manifest with automated sync
- [x] Browser health endpoint observed working
- [x] Argo CD observed Healthy and Synced
- [ ] Commit 10+ genuine, labeled screenshots to `screenshots/`
- [ ] Record and capture a fresh code-change-to-deployment verification
- [ ] Confirm the final repository contents and submission link

**Submission URL:** https://github.com/godevopseasy-collab/springboot-devops-gitops

## References

- [Spring Boot documentation](https://docs.spring.io/spring-boot/docs/3.2.9/reference/html/getting-started.html)
- [GitHub Actions: Publishing Docker images](https://docs.github.com/actions/guides/publishing-docker-images)
- [Minikube documentation](https://minikube.sigs.k8s.io/docs/)
- [Argo CD: Getting Started](https://argo-cd.readthedocs.io/en/stable/getting_started/)
- [Argo CD: Automated Sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
