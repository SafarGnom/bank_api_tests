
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

                    $PYTHON --version

                    $PYTHON -m venv $VENV

                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt

                    .venv/bin/python -m playwright install chromium

                    mkdir -p reports/allure-results
                    mkdir -p reports/api
                    mkdir -p reports/ui
                '''
            }
        }

        stage('API Tests') {
            when {
                expression {
                    params.TEST_TYPE in ['API', 'ALL']
                }
            }
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh '''
                        .venv/bin/python -m pytest \
                            -m api \
                            --junitxml=reports/api/junit.xml \
                            --alluredir=reports/allure-results
                    '''
                }
            }
        }

        stage('UI Tests') {
            when {
                expression {
                    params.TEST_TYPE in ['UI', 'ALL']
                }
            }
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh '''
                        .venv/bin/python -m pytest \
                            -m ui \
                            --junitxml=reports/ui/junit.xml \
                            --alluredir=reports/allure-results
                    '''
                }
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
                artifacts: 'reports/**/*.xml,reports/allure-results/**',
                allowEmptyArchive: true
            )

            allure([
                includeProperties: false,
                jdk: '',
                results: [[path: 'reports/allure-results']]
            ])
        }

        success {
            echo 'Pipeline completed successfully!'
        }

        unstable {
            echo 'Some tests failed. Check Allure report.'
        }

        failure {
            echo 'Pipeline failed!'
        }

        cleanup {
            echo 'Pipeline finished.'
        }
    }
}
