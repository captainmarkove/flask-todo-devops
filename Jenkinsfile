pipeline {
    agent any

    environment {
        APP_IMAGE   = 'todo-flask-app'
        TEST_IMAGE  = 'todo-selenium-tests'
        NETWORK     = 'todo-net'
        DB_NAME     = 'tododb'
        DB_USER     = 'todo'
        DB_PASSWORD = 'todopass'
        RECIPIENT   = 'captainmarkove@gmail.com'
    }

    stages {
        stage('Code Linting') {
            agent {
                docker {
                    image 'python:3.12-slim'
                    args '-e HOME=/tmp'
                    reuseNode true
                }
            }
            steps {
                sh 'mkdir -p reports'
                sh 'python -m pip install --user -q flake8'
                sh 'python -m flake8 app tests --max-line-length=100 --count --statistics --tee --output-file=reports/flake8-report.txt'
            }
            post {
                always {
                    archiveArtifacts artifacts: 'reports/flake8-report.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Code Build') {
            agent {
                docker {
                    image 'python:3.12-slim'
                    args '-e HOME=/tmp'
                    reuseNode true
                }
            }
            steps {
                sh 'python -m pip install --user -q -r app/requirements.txt'
                sh 'python -m compileall -q app'
                sh 'python -c "import flask, psycopg2; print(\'Dependencies resolved. Flask\', flask.__version__)"'
            }
        }

        stage('Containerized Deployment') {
            steps {
                sh '''
                    docker rm -f todo-app todo-db || true
                    docker network inspect $NETWORK >/dev/null 2>&1 || docker network create $NETWORK

                    docker build -t $APP_IMAGE:$BUILD_NUMBER -t $APP_IMAGE:latest app/

                    docker run -d --name todo-db --network $NETWORK \
                        -e POSTGRES_DB=$DB_NAME -e POSTGRES_USER=$DB_USER -e POSTGRES_PASSWORD=$DB_PASSWORD \
                        postgres:16-alpine

                    for i in $(seq 1 30); do
                        docker exec todo-db pg_isready -U $DB_USER -d $DB_NAME && break
                        sleep 2
                    done

                    docker run -d --name todo-app --network $NETWORK -p 8000:5000 \
                        -e DB_HOST=todo-db -e DB_NAME=$DB_NAME -e DB_USER=$DB_USER -e DB_PASSWORD=$DB_PASSWORD \
                        $APP_IMAGE:latest

                    for i in $(seq 1 30); do
                        curl -sf http://localhost:8000/health && break
                        sleep 2
                    done
                    echo
                    echo "Application reachable on port 8000:"
                    curl -s -o /dev/null -w "HTTP %{http_code}\\n" http://localhost:8000/
                    docker ps --filter "name=todo-"
                '''
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                sh '''
                    mkdir -p reports
                    docker build -t $TEST_IMAGE -f tests/Dockerfile.selenium tests/
                    docker run --rm --network $NETWORK -u $(id -u):$(id -g) -e HOME=/tmp \
                        -e BASE_URL=http://todo-app:5000 \
                        -v "$WORKSPACE/reports:/reports" \
                        $TEST_IMAGE pytest -v --junitxml=/reports/report.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'reports/report.xml'
                    archiveArtifacts artifacts: 'reports/report.xml', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            // Stage 5: email notification (runs for both successful and failed builds)
            emailext(
                to: env.RECIPIENT,
                subject: "[Jenkins] ${env.JOB_NAME} #${env.BUILD_NUMBER} - ${currentBuild.currentResult}",
                body: """Pipeline: ${env.JOB_NAME}
Build number: ${env.BUILD_NUMBER}
Status: ${currentBuild.currentResult}
Build URL: ${env.BUILD_URL}

The Selenium test report (report.xml, JUnit XML format) is attached.""",
                attachmentsPattern: 'reports/report.xml'
            )
        }
    }
}
