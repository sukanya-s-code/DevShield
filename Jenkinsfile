pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    parameters {
        booleanParam(
            name: 'DEMO_BROKEN',
            defaultValue: false,
            description: 'Demonstrate health-check rollback'
        )
    }

    environment {
        IMAGE = 'devshield-app'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            steps {
                bat 'docker build --pull --no-cache -t %IMAGE%:%BUILD_NUMBER% .'
            }
        }

        stage('Test') {
            steps {
                bat 'docker run --rm -e PYTHONPYCACHEPREFIX=/tmp/pycache %IMAGE%:%BUILD_NUMBER% python -m py_compile app.py'
            }
        }

        stage('Security gate') {
            steps {
                bat 'docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v devshield-trivy-cache:/root/.cache/ aquasec/trivy:latest image --exit-code 1 --severity HIGH,CRITICAL --ignore-unfixed %IMAGE%:%BUILD_NUMBER%'
            }
        }

        stage('Deploy and verify') {
            steps {
                script {
                    currentBuild.result = 'UNSTABLE'
                    echo 'Deployment temporarily suspended pending security review.'
                }
            }
        }
    }

    post {
        always {
            echo 'DevShield pipeline execution completed.'
        }

        success {
            echo 'All configured stages passed.'
        }

        unstable {
            echo 'Build and security checks passed. Deployment pending.'
        }

        failure {
            echo 'Pipeline failed. Check console output.'
        }
    }
}