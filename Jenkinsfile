pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    parameters {
        booleanParam(name: 'DEMO_BROKEN', defaultValue: false, description: 'Demonstrate health-check rollback')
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
                    bat "powershell -NoProfile -File deploy.ps1 -Image ${env.IMAGE}:${env.BUILD_NUMBER} -Version ${env.BUILD_NUMBER} -Broken ${params.DEMO_BROKEN ? '1' : '0'}"
                }
            }
        }
    }
}