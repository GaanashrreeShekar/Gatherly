pipeline {
    // Run on a Jenkins agent with Windows, Python, Node.js/npm, and Docker installed.
    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
    }

    stages {
        stage('Checkout') {
            steps {
                // Uses the GitHub repository configured for this Jenkins job.
                checkout scm
            }
        }

        stage('Backend tests') {
            steps {
                // Install into a workspace-local virtual environment, then run every backend test.
                bat '"C:\\Program Files\\Python313\\python.exe" -m venv .venv'
                bat '.venv\\Scripts\\python.exe -m pip install -r backend\\requirements.txt'
                bat '.venv\\Scripts\\python.exe -m pytest backend'
            }
        }

        stage('Frontend build') {
            steps {
                // npm ci honors package-lock.json and installs the locked dependency versions.
                dir('frontend') {
                    bat 'npm ci'
                    bat 'npm run build'
                }
            }
        }

        stage('Build Docker images') {
            steps {
                // Build versioned images. docker-compose.yml references these exact tags.
                bat 'docker build -t gatherly-backend:%BUILD_NUMBER% -f backend\\Dockerfile backend'
                bat 'docker build -t gatherly-frontend:%BUILD_NUMBER% -f frontend\\Dockerfile frontend'
            }
        }

        stage('Selenium Tests') {
            steps {
                script {
                    // Bind the deployment environment as a Jenkins Secret file; never print it.
                    withCredentials([file(credentialsId: 'gatherly-docker-env', variable: 'DOCKER_ENV_FILE')]) {
                        try {
                            // Start the prebuilt, build-number-tagged images without rebuilding them.
                            bat 'docker-compose.exe --env-file "%DOCKER_ENV_FILE%" up -d'

                            // Wait up to five minutes for the frontend container health check.
                            bat '''@echo off
powershell -NoProfile -ExecutionPolicy Bypass -Command "$deadline=(Get-Date).AddMinutes(5); do { $containerId = (& docker-compose.exe --env-file $env:DOCKER_ENV_FILE ps -q frontend); if ($containerId) { $health = (& docker inspect --format '{{.State.Health.Status}}' $containerId); if ($health -eq 'healthy') { exit 0 } }; Start-Sleep -Seconds 5 } while ((Get-Date) -lt $deadline); Write-Error 'Gatherly frontend did not become healthy within 5 minutes'; exit 1"
'''

                            // Keep browser dependencies isolated from backend Python packages.
                            bat '"C:\\Program Files\\Python313\\python.exe" -m venv .venv-selenium'
                            bat '.venv-selenium\\Scripts\\python.exe -m pip install -r tests\\selenium\\requirements.txt'
                            bat 'set "GATHERLY_BASE_URL=http://localhost:8081" && .venv-selenium\\Scripts\\python.exe -m pytest tests\\selenium -q'
                        } finally {
                            // Always stop containers; omit -v to preserve the mysql_data volume.
                            bat 'docker-compose.exe --env-file "%DOCKER_ENV_FILE%" down'
                        }
                    }
                }
            }
        }
    }

    post {
        success {
            echo 'Gatherly tests and production builds completed successfully.'
        }
        failure {
            echo 'Gatherly pipeline failed. Review the stage output above to find the failing command.'
        }
    }
}
