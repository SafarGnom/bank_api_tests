
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    parameters {
        choice(
            name: 'TEST_TYPE',
            choices: ['ALL', 'API', 'UI'],
            description: 'Select which tests to run'
        )
    }

    environment {
        PYTHON = 'python3'
        VENV = '.venv'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Environment') {
            steps {
                sh '''
                    set -e

                    echo "Python version:"
                    $PYTHON --version

                    echo "Creating virtual environment..."
                    $PYTHON -m venv $VENV

                    echo "Installing dependencies..."
                    $VENV/bin/python -m pip install --upgrade pip
                    $VENV/bin/pip install -r requirements.txt

                    echo "Installing Playwright Chromium..."
                    $VENV/bin/python -m playwright install chromium
                '''
            }
        }

        stage('API Tests') {
            when {
                expression {
                    params.TEST_TYPE == 'API' ||
                    params.TEST_TYPE == 'ALL'
                }
            }
            steps {
                sh '''
                    mkdir -p reports/api

                    .venv/bin/python -m pytest \
                        -m api \
                        --junitxml=reports/api/junit.xml
                '''
            }
        }

        stage('UI Tests') {
            when {
                expression {
                    params.TEST_TYPE == 'UI' ||
                    params.TEST_TYPE == 'ALL'
                }
            }
            steps {
                sh '''
                    mkdir -p reports/ui

                    .venv/bin/python -m pytest \
                        -m ui \
                        --junitxml=reports/ui/junit.xml
                '''
            }
        }
    }

    post {
        always {
            junit(
                testResults: 'reports/**/*.xml',
                allowEmptyResults: true
            )

            archiveArtifacts(
                artifacts: 'reports/**/*.xml',
                allowEmptyArchive: true
            )
        }

        success {
            echo 'Pipeline completed successfully!'
        }

        failure {
            echo 'Pipeline failed! Check the test results and console output.'
        }

        cleanup {
            echo 'Pipeline finished.'
        }
    }
}
