
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(
            numToKeepStr: '20',
            artifactNumToKeepStr: '10'
        ))
    }

    parameters {
        choice(
            name: 'TEST_TYPE',
            choices: ['ALL', 'API', 'UI'],
            description: 'Select test type: ALL, API or UI'
        )
    }

    environment {
        PYTHON = 'python3'
        VENV = '.venv'
        ALLURE_RESULTS = 'reports/allure-results'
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
                    $PYTHON -m venv "$VENV"

                    echo "Installing dependencies..."
                    "$VENV/bin/python" -m pip install --upgrade pip
                    "$VENV/bin/pip" install -r requirements.txt

                    echo "Installing Playwright Chromium..."
                    "$VENV/bin/python" -m playwright install chromium

                    echo "Preparing report directories..."
                    mkdir -p reports/api
                    mkdir -p reports/ui
                    mkdir -p "$ALLURE_RESULTS"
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
                script {
                    int result = sh(
                        script: '''
                            .venv/bin/python -m pytest \
                                -m api \
                                --junitxml=reports/api/junit.xml \
                                --alluredir=reports/allure-results \
                                --clean-alluredir
                        ''',
                        returnStatus: true
                    )

                    if (result != 0) {
                        currentBuild.result = 'UNSTABLE'
                        echo 'API tests failed. Continuing Pipeline.'
                    }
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
                script {
                    int result = sh(
                        script: '''
                            .venv/bin/python -m pytest \
                                -m ui \
                                --junitxml=reports/ui/junit.xml \
                                --alluredir=reports/allure-results
                        ''',
                        returnStatus: true
                    )

                    if (result != 0) {
                        currentBuild.result = 'UNSTABLE'
                        echo 'UI tests failed. Continuing Pipeline.'
                    }
                }
            }
        }
    }

    post {
        always {
            script {
                junit(
                    testResults: 'reports/**/*.xml',
                    allowEmptyResults: true
                )

                archiveArtifacts(
                    artifacts: 'reports/**/*.xml,reports/allure-results/**',
                    allowEmptyArchive: true
                )

                allure([
                    commandline: 'Allure',
                    includeProperties: false,
                    results: [[
                        path: 'reports/allure-results'
                    ]]
                ])
            }
        }

        success {
            echo 'All tests passed successfully!'
        }

        unstable {
            echo 'Some tests failed. Check Allure Report.'
        }

        failure {
            echo 'Pipeline failed. Check Console Output.'
        }

        cleanup {
            echo 'Pipeline execution finished.'
        }
    }
}
