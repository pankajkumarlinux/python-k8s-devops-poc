pipeline {
    agent any

    environment {
        IMAGE_NAME = "localhost:5000/python-poc"
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Python Unit Tests') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install fastapi uvicorn pytest httpx
                    PYTHONPATH=. pytest -v
                '''
            }
        }

        stage('Build Image') {
            steps {
                sh '''
                    docker build \
                    -t ${IMAGE_NAME}:${IMAGE_TAG} \
                    -t ${IMAGE_NAME}:latest .
                '''
            }
        }

        stage('Trivy Scan') {
            steps {
                sh '''
                    trivy image \
                    --exit-code 1 \
                    --severity HIGH,CRITICAL \
                    --ignore-unfixed \
                    ${IMAGE_NAME}:${IMAGE_TAG}
                '''
            }
        }

        stage('Push Image') {
            steps {
                sh '''
                    docker push ${IMAGE_NAME}:${IMAGE_TAG}
                '''
            }
        }

        stage('Validate Helm') {
            steps {
                sh '''
                    helm lint charts/python-app

                    helm template python-app \
                    charts/python-app \
                    -f gitops/nonprod/values.yaml
                '''
            }
        }

        stage('Deploy Non-Prod') {
            steps {
                sh '''
                    helm upgrade --install python-app \
                    charts/python-app \
                    -n python-nonprod \
                    -f gitops/nonprod/values.yaml \
                    --set image.tag=${IMAGE_TAG}
                '''
            }
        }

        stage('Non-Prod Validation') {
            steps {
                sh '''
                    kubectl rollout status \
                    deployment/python-app \
                    -n python-nonprod \
                    --timeout=120s

                    kubectl get pods \
                    -n python-nonprod
                '''
            }
        }
    }

    post {
        success {
            echo 'Non-Prod deployment completed successfully'
        }

        failure {
            echo 'Pipeline failed. Check the stage logs.'
        }

        always {
            echo 'Pipeline execution completed'
        }
    }
}