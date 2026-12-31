
pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'yawarahmed485/student-management-system'
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout()
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies and Test') {
            steps {
                sh '''
                    docker run --rm -i python:3.12-slim sh -c "
                        mkdir -p /app &&
                        cd /app &&
                        tar -xf - &&
                        pip install --no-cache-dir -r requirements.txt &&
                        python -m pytest -v
                    " < /dev/null
                '''.replace(
                    'docker run --rm -i',
                    'tar --exclude=.git -cf - . | docker run --rm -i'
                ).replace(' < /dev/null', '')
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker build -t "$DOCKER_IMAGE:jenkins-$BUILD_NUMBER" .
                    docker tag "$DOCKER_IMAGE:jenkins-$BUILD_NUMBER" "$DOCKER_IMAGE:latest"
                '''
            }
        }

        stage('Container Testing') {
            steps {
                sh '''
                    docker run --rm "$DOCKER_IMAGE:jenkins-$BUILD_NUMBER" python -m pytest -v
                '''
            }
        }

        stage('Publish to Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        export DOCKER_CONFIG="$(mktemp -d)"
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT
                        printf '%s' "$DOCKER_TOKEN" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push "$DOCKER_IMAGE:jenkins-$BUILD_NUMBER"
                        docker push "$DOCKER_IMAGE:latest"
                    '''
                }
            }
        }

        stage('Health Verification') {
            steps {
                sh '''
                    NAME="student-jenkins-check-$BUILD_NUMBER"
                    trap 'docker rm -f "$NAME" >/dev/null 2>&1 || true' EXIT

                    docker run -d --name "$NAME" "$DOCKER_IMAGE:jenkins-$BUILD_NUMBER"

                    for i in $(seq 1 15); do
                        if docker exec "$NAME" python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3).read().decode())"; then
                            exit 0
                        fi
                        sleep 2
                    done

                    docker logs "$NAME"
                    exit 1
                '''
            }
        }
                stage('Deploy to Azure') {
            steps {
                withCredentials([
                    string(credentialsId: 'azure-client-id',
                           variable: 'AZURE_CLIENT_ID'),
                    string(credentialsId: 'azure-client-secret',
                           variable: 'AZURE_CLIENT_SECRET'),
                    string(credentialsId: 'azure-tenant-id',
                           variable: 'AZURE_TENANT_ID'),
                    string(credentialsId: 'azure-subscription-id',
                           variable: 'AZURE_SUBSCRIPTION_ID')
                ]) {
                    sh '''
                        set +x

                        docker run --rm -i \
                          -e AZURE_CLIENT_ID \
                          -e AZURE_CLIENT_SECRET \
                          -e AZURE_TENANT_ID \
                          -e AZURE_SUBSCRIPTION_ID \
                          -e DOCKER_IMAGE \
                          -e BUILD_NUMBER \
                          --entrypoint bash \
                          mcr.microsoft.com/azure-cli:latest -s <<'AZURE_SCRIPT'
set -e

az login --service-principal \
  --username "$AZURE_CLIENT_ID" \
  --password="$AZURE_CLIENT_SECRET" \
  --tenant "$AZURE_TENANT_ID" \
  --output none

az account set --subscription "$AZURE_SUBSCRIPTION_ID"

RG=student-management-rg
APP=student-management-yawar485
IMAGE="$DOCKER_IMAGE:jenkins-$BUILD_NUMBER"

MODE=$(az webapp config show \
  --resource-group "$RG" \
  --name "$APP" \
  --query linuxFxVersion -o tsv)

if [ "$MODE" = "sitecontainers" ]; then
    MAIN=$(az webapp sitecontainers list \
      --resource-group "$RG" --name "$APP" \
      --query "[?properties.isMain || isMain].name | [0]" \
      -o tsv)

    test -n "$MAIN"

    az webapp sitecontainers update \
      --resource-group "$RG" \
      --name "$APP" \
      --container-name "$MAIN" \
      --image "$IMAGE"
else
    az webapp config container set \
      --resource-group "$RG" \
      --name "$APP" \
      --container-image-name "$IMAGE" \
      --container-registry-url https://index.docker.io
fi

az webapp restart --resource-group "$RG" --name "$APP"

echo "Deployed image: $IMAGE"
AZURE_SCRIPT
                    '''
                }
            }
        }

        stage('Verify Azure Deployment') {
            steps {
                sh '''
                    docker run --rm python:3.12-slim python -c "
import urllib.request, time
url = 'https://student-management-yawar485-hpachhfrhececme7.centralindia-01.azurewebsites.net/health'
for i in range(20):
    try:
        print(urllib.request.urlopen(url, timeout=10).read().decode())
        break
    except Exception as e:
        print(e)
        time.sleep(10)
else:
    raise SystemExit('Azure health verification failed')
"
                '''
            }
        }
    }

    post {
        success {
            echo 'CI pipeline completed successfully!'
        }

        failure {
            echo 'Pipeline failed. Check the console output.'
        }

        always {
            echo 'Jenkins pipeline execution finished.'
        }
    }
}
