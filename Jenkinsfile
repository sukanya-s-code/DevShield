pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout()
    }

    parameters {
        booleanParam(
            name: 'DEMO_BROKEN',
            defaultValue: false,
            description: 'Demonstrate unhealthy candidate rejection'
        )

        booleanParam(
            name: 'DEMO_ROLLBACK',
            defaultValue: false,
            description: 'Demonstrate automatic rollback'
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

        stage('Validate candidate') {
            steps {
                script {
                    def broken = params.DEMO_BROKEN ? '1' : '0'
                    def candidate = "devshield-candidate-${env.BUILD_NUMBER}"

                    try {
                        bat "docker run -d --name ${candidate} -e BROKEN=${broken} ${env.IMAGE}:${env.BUILD_NUMBER}"

                        timeout(time: 60, unit: 'SECONDS') {
                            waitUntil {
                                def health = bat(
                                    script: "@docker inspect --format \"{{.State.Health.Status}}\" ${candidate}",
                                    returnStdout: true
                                ).trim()

                                echo "Candidate health: ${health}"

                                if (health == 'unhealthy') {
                                    error('Candidate unhealthy. Existing application preserved.')
                                }

                                return health == 'healthy'
                            }
                        }

                        echo 'Candidate validation successful.'

                    } finally {
                        bat(
                            returnStatus: true,
                            script: "docker rm -f ${candidate}"
                        )
                    }
                }
            }
        }

        stage('Deploy and verify') {
            steps {
                script {
                    def previous = "devshield-previous-${env.BUILD_NUMBER}"
                    def broken = params.DEMO_ROLLBACK ? '1' : '0'

                    bat "docker rename devshield-app ${previous}"

                    try {
                        bat "docker stop ${previous}"

                        bat "docker run -d --name devshield-app --restart unless-stopped -p 8090:8000 -e APP_VERSION=${env.BUILD_NUMBER} -e BROKEN=${broken} ${env.IMAGE}:${env.BUILD_NUMBER}"

                        timeout(time: 60, unit: 'SECONDS') {
                            waitUntil {
                                def health = bat(
                                    script: '@docker inspect --format "{{.State.Health.Status}}" devshield-app',
                                    returnStdout: true
                                ).trim()

                                echo "Deployment health: ${health}"

                                if (health == 'unhealthy') {
                                    error('New deployment is unhealthy.')
                                }

                                if (health == 'healthy') {
                                    return bat(
                                        returnStatus: true,
                                        script: 'curl.exe --fail --silent --max-time 3 http://localhost:8090/health'
                                    ) == 0
                                }

                                return false
                            }
                        }

                    } catch (err) {
                        echo 'Deployment failed. Automatic rollback initiated.'

                        bat(
                            returnStatus: true,
                            script: 'docker rm -f devshield-app'
                        )

                        bat "docker rename ${previous} devshield-app"
                        bat 'docker start devshield-app'

                        timeout(time: 30, unit: 'SECONDS') {
                            waitUntil {
                                return bat(
                                    returnStatus: true,
                                    script: 'curl.exe --fail --silent --max-time 3 http://localhost:8090/health'
                                ) == 0
                            }
                        }

                        echo 'ROLLBACK SUCCESSFUL.'
                        echo 'Previous stable application restored.'

                        throw err
                    }

                    bat "docker rm ${previous}"

                    echo 'Deployment successful.'
                }
            }
        }
    }

    post {
        success {
            echo 'DevShield pipeline completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Check deployment and security logs.'
        }

        always {
            echo 'Pipeline execution completed.'
        }
    }
}