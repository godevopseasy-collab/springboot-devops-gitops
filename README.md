# Spring Boot CI/CD Kubernetes GitOps Assessment

A Spring Boot REST API with Maven tests, multi-stage Docker build, GitHub Actions CI/CD, Kubernetes manifests and Argo CD automated GitOps.

## Requirements
- Java 17, Maven 3.6.3+, Docker, Git, kubectl, Minikube
- GitHub repository with default branch `main`; Docker Hub account and public `devops-demo` image repository
- Network access for GitHub Actions, Docker Hub and initial dependency/image downloads

## API
- `GET /` human-readable status
- `GET /api/hello` JSON greeting
- `GET /actuator/health` Spring Boot health

## 1. Run and test locally
```sh
mvn clean verify
mvn spring-boot:run
```
Visit http://localhost:8080/api/hello and http://localhost:8080/actuator/health.

## 2. Docker
```sh
docker build -t YOUR_DOCKERHUB_USERNAME/devops-demo:local .
docker run --rm -p 8080:8080 YOUR_DOCKERHUB_USERNAME/devops-demo:local
```
Open http://localhost:8080/ . Stop the container before using port 8080 for another service.

## 3. Configure GitHub and Docker Hub
1. Create a **public** GitHub repository and Docker Hub repository named `devops-demo`.
2. In `argocd/application.yaml`, replace `REPLACE_GITHUB_OWNER` and `REPLACE_GITHUB_REPO` with the actual public GitHub repository details.
3. Set the initial `image:` in `k8s/deployment.yaml` to `docker.io/YOUR_DOCKERHUB_USERNAME/devops-demo:bootstrap` (this initial tag need not exist until CI updates it).
4. In GitHub repository **Settings > Secrets and variables > Actions**, add repository secrets `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` (Docker Hub access token, not your account password).
5. In **Settings > Actions > General > Workflow permissions**, allow **Read and write permissions** for `GITHUB_TOKEN`, or arrange equivalent permissions. Branch protection/rulesets must allow the workflow's GitOps commit.
6. Commit and push to `main`:
```sh
git init
git branch -M main
git add .
git commit -m "Initial DevOps assessment project"
git remote add origin https://github.com/YOUR_GITHUB_OWNER/YOUR_GITHUB_REPO.git
git push -u origin main
```
7. The workflow tests the app, publishes immutable SHA and `latest` tags, then commits the SHA-tagged image to `k8s/deployment.yaml`. PRs run tests only. A GitOps-only commit is excluded to avoid a loop. Check the Actions tab and Docker Hub image tags.

**Note:** This is a single-repository assessment demo. Production deployments should consider a separate GitOps configuration repository and tighter token permissions. If other changes are pushed concurrently, the image-update push may need a rerun.

## 4. Kubernetes with Minikube
```sh
minikube start --driver=docker
kubectl get nodes
```

## 5. Install and configure Argo CD
```sh
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl rollout status deployment/argocd-server -n argocd --timeout=300s
kubectl apply -f argocd/application.yaml
kubectl get applications -n argocd
kubectl get pods,svc -n devops-demo
```
Wait for the GitHub Actions run to push an actual SHA image before expecting healthy pods. Argo CD polls Git and reconciles automatically; no direct CI access to the cluster is required.

For the Argo CD UI:
```sh
kubectl -n argocd port-forward svc/argocd-server 8081:443
```
Open https://localhost:8081 (a local self-signed certificate warning is possible). The username is `admin`; get the initial password from:
```sh
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo
```

## 6. Browser verification
In a separate terminal:
```sh
kubectl -n devops-demo rollout status deployment/devops-demo --timeout=300s
kubectl -n devops-demo port-forward svc/devops-demo 8080:80
```
Open http://localhost:8080/api/hello and http://localhost:8080/actuator/health. Expected: JSON status `ok` and health status `UP`.

## 7. Demonstrate GitOps end-to-end
Edit the Java greeting, commit and push to `main`. Check Actions, Docker Hub SHA tag, GitOps image commit, Argo CD `Synced`/`Healthy`, and browser response. Capture the 12 screenshots listed in `screenshots/README.md` with timestamps or labels.

## Troubleshooting
- `ImagePullBackOff`: verify public Docker Hub repository, username and SHA tag in deployment.
- `Pending`: check `kubectl describe pod -n devops-demo` and Minikube resources.
- `OutOfSync`: verify GitHub URL, `main` branch, GitHub Actions write permission and Argo CD application events.
- Port 8080 in use: stop local Maven/Docker server or port-forward to `8082:80`.
- `argocd` namespace already exists: skip namespace creation.

## Evidence and limitations
The `screenshots/` directory contains an evidence checklist, not fabricated screenshots. Actual deployment, CI success, registry pushes, and screenshots must be completed in your environment.

## Reference documentation
- https://docs.spring.io/spring-boot/docs/3.2.9/reference/html/getting-started.html
- https://docs.github.com/actions/guides/publishing-docker-images
- https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/
