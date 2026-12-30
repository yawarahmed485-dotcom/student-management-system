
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
