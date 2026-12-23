
pipeline { // Объявление Jenkins pipeline
    agent any // Запуск на любой доступной ноде

    options { // Глобальные опции пайплайна
        timestamps() // Добавлять метки времени в вывод консоли
        disableConcurrentBuilds() // Запретить одновременный запуск нескольких сборок
        buildDiscarder(logRotator( // Политика очистки старых сборок
            numToKeepStr: '20', // Хранить последние 20 сборок
            artifactNumToKeepStr: '10' // Хранить артефакты последних 10 сборок
        ))
    }

    parameters { // Параметры, задаваемые при запуске
        choice(
            name: 'TEST_TYPE', // Имя параметра
            choices: ['ALL', 'API', 'UI'], // Возможные варианты выбора
            description: 'Select test type: ALL, API or UI' // Описание параметра
        )

        booleanParam( // Параметр запуска упавших тестов
            name: 'RUN_FAILED_TESTS',
            defaultValue: false,
            description: 'Run only tests failed in previous build'
        )
    }

    environment { // Переменные окружения, доступные во всех стадиях
        PYTHON = 'python3' // Путь к интерпретатору Python
        VENV = '.venv' // Директория виртуального окружения
        ALLURE_RESULTS = 'reports/allure-results' // Папка для результатов Allure
    }

    stages { // Основные стадии пайплайна

        stage('Checkout') { // Стадия получения исходного кода
            steps {
                checkout scm // Клонирование репозитория, настроенного в Jenkins
            }
        }

        stage('Download Previous Failed Tests') { // Скачивание списка упавших тестов предыдущей сборки
            when {
                expression {
                    params.RUN_FAILED_TESTS // Выполнять только при включённом параметре
                }
            }
            steps {
                copyArtifacts( // Копирование артефакта предыдущей сборки
                    projectName: env.JOB_NAME, // Имя текущего Jenkins job
                    selector: lastCompleted(), // Последняя завершённая сборка
                    filter: 'FailedTests.txt', // Копировать только список упавших тестов
                    optional: true // Не прерывать pipeline, если файл отсутствует
                )
            }
        }

        stage('Setup Environment') { // Стадия подготовки окружения
            steps {
                sh ''' // Выполнение скрипта в оболочке
                    set -e // Прерывать выполнение при любой ошибке

                    echo "Python version:" // Вывести сообщение
                    $PYTHON --version // Показать версию Python

                    echo "Creating virtual environment..." // Сообщить о создании venv
                    $PYTHON -m venv "$VENV" // Создать виртуальное окружение в .venv

                    echo "Installing dependencies..." // Сообщить об установке зависимостей
                    "$VENV/bin/python" -m pip install --upgrade pip // Обновить pip
                    "$VENV/bin/pip" install -r requirements.txt // Установить пакеты из requirements.txt

                    echo "Installing Playwright Chromium..." // Сообщить о загрузке браузера
                    "$VENV/bin/python" -m playwright install chromium // Скачать Chromium для Playwright

                    echo "Preparing report directories..." // Сообщить о подготовке папок
                    mkdir -p reports/api // Создать каталог для API-отчётов
                    mkdir -p reports/ui // Создать каталог для UI-отчётов
                    mkdir -p reports/failed-tests // Создать каталог для отчётов повторного запуска
                    mkdir -p "$ALLURE_RESULTS" // Создать каталог для результатов Allure
                '''
            }
        }

        stage('API Tests') { // Стадия запуска API-тестов
            when {
                expression {
                    !params.RUN_FAILED_TESTS && // Не запускать обычные тесты при режиме повторного запуска
                    params.TEST_TYPE in ['API', 'ALL'] // Выполнять, если выбран API или ALL
                }
            }

            steps {
                script {
                    int result = sh( // Запуск pytest для API-тестов и получение кода возврата
                        script: '''
                            .venv/bin/python -m pytest \
                                -m api \
                                --junitxml=reports/api/junit.xml \
                                --alluredir=reports/allure-results \
                                --clean-alluredir
                        ''',
                        returnStatus: true // Не останавливать pipeline при падении тестов
                    )

                    if (result != 0) { // Если тесты завершились с ошибкой
                        currentBuild.result = 'UNSTABLE' // Пометить сборку как нестабильную
                        echo 'API tests failed. Continuing Pipeline.' // Вывести сообщение
                    }
                }
            }
        }

        stage('UI Tests') { // Стадия запуска UI-тестов
            when {
                expression {
                    !params.RUN_FAILED_TESTS && // Не запускать обычные тесты при режиме повторного запуска
                    params.TEST_TYPE in ['UI', 'ALL'] // Выполнять, если выбран UI или ALL
                }
            }

            steps {
                script {
                    int result = sh( // Запуск pytest для UI-тестов и получение кода возврата
                        script: '''
                            .venv/bin/python -m pytest \
                                -m ui \
                                --junitxml=reports/ui/junit.xml \
                                --alluredir=reports/allure-results
                        ''',
                        returnStatus: true // Не останавливать pipeline при падении тестов
                    )

                    if (result != 0) { // Если тесты завершились с ошибкой
                        currentBuild.result = 'UNSTABLE' // Пометить сборку как нестабильную
                        echo 'UI tests failed. Continuing Pipeline.' // Вывести сообщение
                    }
                }
            }
        }

        stage('Run Previous Failed Tests') { // Повторный запуск упавших тестов
            when {
                expression {
                    params.RUN_FAILED_TESTS // Выполнять только при включённом параметре
                }
            }

            steps {
                script {
                    if (!fileExists('FailedTests.txt')) { // Проверить наличие файла
                        error('FailedTests.txt not found. Previous failed tests cannot be run.')
                    }

                    def failedTests = readFile('FailedTests.txt').trim() // Прочитать список тестов

                    if (!failedTests) { // Если список пустой
                        echo 'No failed tests found in previous build.' // Вывести сообщение
                    } else {
                        int result = sh( // Повторный запуск упавших тестов
                            script: '''
                                .venv/bin/python -m pytest \
                                    $(cat FailedTests.txt) \
                                    --junitxml=reports/failed-tests/junit.xml \
                                    --alluredir=reports/allure-results
                            ''',
                            returnStatus: true // Продолжить pipeline при падении тестов
                        )

                        if (result != 0) { // Если повторный запуск снова завершился ошибкой
                            currentBuild.result = 'UNSTABLE' // Пометить сборку как нестабильную
                            echo 'Previous failed tests still failing.' // Вывести сообщение
                        }
                    }
                }
            }
        }
    }

    post { // Действия, выполняющиеся после всех стадий
        always { // Выполняется всегда
            script {
                junit( // Публикация JUnit-отчётов
                    testResults: 'reports/**/*.xml',
                    allowEmptyResults: true
                )

                archiveArtifacts( // Архивирование артефактов и отчётов
                    artifacts: 'reports/**/*.xml,reports/allure-results/**,FailedTests.txt',
                    allowEmptyArchive: true
                )

                allure([ // Генерация Allure-отчёта
                    commandline: 'Allure',
                    includeProperties: false,
                    results: [[
                        path: 'reports/allure-results'
                    ]]
                ])
            }
        }

        success { // Если сборка завершилась успешно
            echo 'All tests passed successfully!' // Вывести сообщение об успехе
        }

        unstable { // Если сборка помечена как UNSTABLE
            echo 'Some tests failed. Check Allure Report.' // Сообщить о неуспешных тестах
        }

        failure { // Если сборка завершилась с ошибкой
            echo 'Pipeline failed. Check Console Output.' // Вывести сообщение об ошибке
        }

        cleanup { // Финальная стадия очистки
            echo 'Pipeline execution finished.' // Сообщить о завершении pipeline
        }
    }
}
