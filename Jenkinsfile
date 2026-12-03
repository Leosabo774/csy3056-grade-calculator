pipeline {
    agent any

    environment {
        IMAGE_NAME = "csy3056-grade-calculator"
        IMAGE_TAG  = "1.0.${BUILD_NUMBER}"
    }

    stages {
        stage('1. Checkout & Git Info') {
            steps {
                checkout scm
                bat 'python --version'
                bat 'git log -1 --oneline'
            }
        }

        stage('2. Install Dependencies') {
            steps {
                bat 'python -m pip install --upgrade pip'
                bat 'pip install -r requirements.txt'
            }
        }

        stage('3. Static Code Analysis') {
            steps {
                bat 'flake8 src tests --max-line-length=100'
            }
        }

        stage('4. Automated Testing') {
            steps {
                bat 'pytest -v --junitxml=reports/test-results.xml'
            }
            post {
                always {
                    junit 'reports/test-results.xml'
                }
            }
        }

        stage('5. Package Release Artifact') {
            steps {
                bat 'if not exist dist mkdir dist'
                bat 'tar -czf dist/%IMAGE_NAME%-%IMAGE_TAG%.tar.gz src requirements.txt'
                archiveArtifacts artifacts: 'dist/*.tar.gz', fingerprint: true
            }
        }

        stage('6. Docker Build & Verify') {
            steps {
                bat 'docker build -t %IMAGE_NAME%:%IMAGE_TAG% .'
                bat 'docker run --rm %IMAGE_NAME%:%IMAGE_TAG% python -m pytest'
            }
        }
    }
}