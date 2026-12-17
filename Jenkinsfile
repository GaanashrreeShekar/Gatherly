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
                bat 'py -3 -m venv .venv'
                bat '.venv\\Scripts\\python.exe -m pip install --upgrade pip'
                bat '.venv\\Scripts\\python.exe -m pip install -r backend\\requirements.txt'
                bat '.venv\\Scripts\\python.exe -m pytest backend\\tests -q'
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
                // Build images only; this stage does not start containers or touch the database.
                bat 'docker build -t gatherly-backend:%BUILD_NUMBER% -f backend\\Dockerfile backend'
                bat 'docker build -t gatherly-frontend:%BUILD_NUMBER% -f frontend\\Dockerfile frontend'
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
