
# Student Management System — DevOps and Microsoft Azure

## Project Overview

This project demonstrates end-to-end web application deployment using
Git, GitHub, Docker, Jenkins, GitHub Actions and Microsoft Azure.

The Student Management System is a Flask-based web application
developed as a university Cloud Computing group project.

Current application release: Version 2.1 — Dashboard Analytics.

## Project Team

- Amar Musa
- Yawar Ahmed
- Syed Mohsin Raza

Individual contributions are documented in the technical project report.

## Project Links

- GitHub Repository:
  https://github.com/yawarahmed485-dotcom/student-management-system

- Docker Hub:
  https://hub.docker.com/r/yawarahmed485/student-management-system

- Microsoft Azure Application:
  https://student-management-yawar485-hpachhfrhececme7.centralindia-01.azurewebsites.net

- GitHub Actions:
  https://github.com/yawarahmed485-dotcom/student-management-system/actions

## Application Features

- Add student records
- View student records
- Search by student name or roll number
- Edit student information
- Delete student records
- Duplicate roll number validation
- Semester validation
- Total student count
- Total department count
- Average semester calculation
- Matching search records
- Application health endpoint
- Responsive dashboard interface

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.12 and Flask |
| Frontend | HTML, CSS and Jinja2 |
| Database | SQLite |
| Testing | Pytest |
| Version Control | Git and GitHub |
| Containerization | Docker |
| Container Registry | Docker Hub |
| CI/CD Pipeline 1 | Jenkins |
| CI/CD Pipeline 2 | GitHub Actions |
| Cloud Hosting | Azure App Service |
| Monitoring | Azure Monitor and App Service Logs |
| Production Web Server | Gunicorn |

## Project Structure

    student-management-system/
    ├── .github/
    │   └── workflows/
    │       ├── ci-cd.yml
    │       └── docker-portability.yml
    ├── jenkins-setup/
    │   └── Dockerfile
    ├── static/
    │   └── style.css
    ├── templates/
    │   ├── index.html
    │   ├── add_student.html
    │   └── edit_student.html
    ├── tests/
    │   └── test_app.py
    ├── app.py
    ├── database.py
    ├── requirements.txt
    ├── Dockerfile
    ├── Jenkinsfile
    ├── .gitignore
    ├── .dockerignore
    └── README.md

## System Architecture

    Developer
        |
        v
    Git and GitHub Repository
        |
        +----------------------+
        |                      |
        v                      v
    Jenkins              GitHub Actions
        |                      |
        v                      v
    Automated Tests      Automated Tests
        |                      |
        v                      v
    Docker Build         Docker Build
        |                      |
        +----------+-----------+
                   |
                   v
               Docker Hub
                   |
                   v
           Azure App Service
                   |
                   v
         Web Application Users

Both CI/CD pipelines independently build, test, publish and deploy
the application to the same Azure App Service.

## Local Installation

Prerequisites:

- Python 3.12
- Git
- Docker Desktop for container execution

Clone the repository:

```bash
git clone https://github.com/yawarahmed485-dotcom/student-management-system.git
cd student-management-system
```

Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Initialize the database and start the application:

```bash
python database.py
python app.py
```

Open:

http://localhost:5000

Health endpoint:

http://localhost:5000/health

## Automated Testing

Execute the test suite:

```bash
python -m pytest -v
```

Version 2.1 contains 16 automated tests covering:

- Homepage and health endpoint
- Student creation
- Duplicate roll number validation
- Invalid semester validation
- Search functionality
- Student editing and deletion
- Missing student handling
- Empty database analytics
- Total student and department counts
- Average semester
- Matching records
- Analytics after editing and deletion

The test suite uses temporary databases to isolate test data.

## Docker Containerization

Build the application image:

```bash
docker build -t student-management-system:local .
```

Run the application:

```bash
docker run -d --name student-app -p 8080:5000 -e PORT=5000 student-management-system:local
```

Open:

http://localhost:8080

Check the container and logs:

```bash
docker ps
docker logs student-app
```

Execute containerized tests:

```bash
docker run --rm student-management-system:local python -m pytest -v
```

Stop and remove the container:

```bash
docker stop student-app
docker rm student-app
```

## Docker Hub Deployment

Download the published Version 2.1 image:

```bash
docker pull yawarahmed485/student-management-system:jenkins-11
```

Run the downloaded image:

```bash
docker run -d --name student-hub-app -p 8081:5000 -e PORT=5000 yawarahmed485/student-management-system:jenkins-11
```

Open:

http://localhost:8081

The project also includes a Docker Portability Verification workflow
that pulls and executes the published image on an independent
GitHub-hosted Ubuntu runner.

## Jenkins CI/CD Pipeline

The Jenkins pipeline is defined in Jenkinsfile.

Pipeline stages:

1. Checkout source code
2. Install dependencies and execute automated tests
3. Build Docker image
4. Execute containerized tests
5. Publish image to Docker Hub
6. Verify container health
7. Deploy application to Microsoft Azure
8. Verify Azure application health

Automatic triggering uses Git SCM polling.

### Reproduce Jenkins Environment

Build the custom Jenkins image:

```bash
docker build -t student-jenkins:lts ./jenkins-setup
```

Create a persistent Jenkins volume:

```bash
docker volume create jenkins_home
```

Start Jenkins:

```bash
docker run -d --name jenkins --restart unless-stopped --user root -p 127.0.0.1:8082:8080 -v jenkins_home:/var/jenkins_home -v /var/run/docker.sock:/var/run/docker.sock --memory=2g --cpus=2 -e "JAVA_OPTS=-Xms256m -Xmx1024m" student-jenkins:lts
```

Open Jenkins at:

http://localhost:8082

Complete the Jenkins setup wizard, install the suggested plugins,
and configure a Pipeline job using Pipeline script from SCM.

Repository: this GitHub repository.

Branch: */main

Script path: Jenkinsfile

Required Jenkins credential IDs:

- dockerhub-credentials
- azure-client-id
- azure-client-secret
- azure-tenant-id
- azure-subscription-id

Credential values must be configured securely in Jenkins.

The Docker socket and root execution configuration are intended
only for a trusted local academic demonstration.

## GitHub Actions CI/CD Pipeline

The primary workflow is located at:

.github/workflows/ci-cd.yml

The pipeline performs:

- Source code checkout
- Python environment setup
- Dependency installation
- Automated testing
- Docker image build
- Containerized testing
- Application health verification
- Docker Hub authentication and publishing
- Azure authentication
- Azure deployment
- Cloud application health verification

Pull requests run validation checks. Publishing and deployment
are restricted to eligible runs on the main branch.

Required GitHub repository secrets:

- DOCKERHUB_USERNAME
- DOCKERHUB_TOKEN
- AZURE_CLIENT_ID
- AZURE_TENANT_ID
- AZURE_SUBSCRIPTION_ID

Azure authentication uses OpenID Connect federation.

The separate Docker portability workflow verifies published images
without rebuilding or deploying the application.

## Microsoft Azure Deployment

Cloud platform: Microsoft Azure

- Resource group: student-management-rg
- App Service: student-management-yawar485
- Region: Central India
- Operating system: Linux
- Hosting plan: Free F1
- Container registry: Docker Hub

Both Jenkins and GitHub Actions can independently deploy
versioned Docker images to the Azure App Service.

The service principal is assigned Website Contributor permissions
at the application scope.

Cloud health endpoint:

https://student-management-yawar485-hpachhfrhececme7.centralindia-01.azurewebsites.net/health

Expected healthy response:

```json
{"status":"healthy"}
```

## Monitoring

Application monitoring uses:

- Azure App Service application logs
- Azure Log Stream
- Azure Monitor request metrics
- HTTP availability verification
- Application health endpoint
- Jenkins console output
- GitHub Actions execution logs
- Docker container logs

## Failure and Recovery Demonstration

A controlled failing automated test was introduced to demonstrate
pipeline failure detection.

The failing test was subsequently removed and the corrected
application passed automated testing.

Additional workflow configuration and authentication failures
were diagnosed and corrected during implementation.

## Rollback and Release Management

Versioned Docker image tags support application rollback.

| Image Tag | Release |
|---|---|
| v1 | Initial containerized application |
| jenkins-10 | Version 2.0 |
| jenkins-11 | Version 2.1 Dashboard Analytics |

Rollback procedure:

1. Record the currently deployed image tag.
2. Open Azure App Service Deployment Center.
3. Select the previous known working image tag.
4. Save the configuration and restart the application.
5. Verify the homepage and health endpoint.
6. Restore the desired current release.
7. Verify the application again.

Coordinate both CI/CD pipelines during manual rollback to avoid
an automatic deployment overwriting the selected image.

Image rollback does not constitute database backup or recovery.

## Git and GitHub Collaboration

The project demonstrates:

- Git initialization and repository cloning
- Git add, commit, push, pull and fetch
- Feature branches and branch switching
- Pull requests and merging
- Controlled merge conflict and resolution
- GitHub Issues and task assignments
- GitHub Projects and progress tracking

## Security Practices

- Sensitive files excluded using .gitignore and .dockerignore
- Docker Hub access tokens stored in credential managers
- Jenkins credentials stored securely
- GitHub Actions repository secrets
- Azure OIDC federation
- Application-scoped Azure role assignment
- Masked pipeline credential output
- Temporary Docker authentication configuration

Never commit passwords, access tokens, client secrets,
private keys or sensitive student information.

## Known Limitations

- This is an academic demonstration, not a production system.
- The application does not implement user authentication.
- Only fictional student records should be used.
- SQLite data inside Azure containers is not configured
  for persistent storage.
- Both CI/CD pipelines target the same Azure application,
  so simultaneous deployments should be coordinated.
- Jenkins Docker socket access provides elevated privileges.
- Some container base images use mutable tags.
- Azure Free F1 hosting has resource and availability limitations.

## Project Outcome

The project demonstrates a complete DevOps lifecycle from
application development and version control through automated
testing, containerization, image publishing, cloud deployment,
monitoring, release management and rollback.

The Version 2.1 application includes dashboard analytics and
a suite of 16 automated tests.

Detailed implementation evidence, architecture diagrams,
test results and individual contributions are maintained
in the accompanying technical project report.
