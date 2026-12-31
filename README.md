# Flask To-Do with a Jenkins pipeline

A small to-do app built with Flask and PostgreSQL. The main part is the Jenkins pipeline around it, which checks the code, builds and runs the app in Docker, and tests it in a real browser.

## Pipeline

1. **Linting:** flake8 on the app and the tests, with the report saved as a build artifact.
2. **Build check:** installs the dependencies and compiles the code.
3. **Deployment:** builds the Docker image, starts PostgreSQL and the app on their own network, and waits for the health check.
4. **Browser tests:** five Selenium tests in headless Chromium, with a JUnit report.
5. **Notification:** emails the result after every build, passed or failed.

## Run it locally

You need Docker.

```bash
docker network create todo-net
docker run -d --name todo-db --network todo-net \
  -e POSTGRES_DB=tododb -e POSTGRES_USER=todo -e POSTGRES_PASSWORD=choose-a-password \
  postgres:16-alpine
docker build -t todo-flask-app app/
docker run -d --name todo-app --network todo-net -p 8000:5000 \
  -e DB_HOST=todo-db -e DB_NAME=tododb -e DB_USER=todo -e DB_PASSWORD=choose-a-password \
  todo-flask-app
```

Then open http://localhost:8000.

## Run the browser tests

```bash
docker build -t todo-selenium-tests -f tests/Dockerfile.selenium tests/
docker run --rm --network todo-net -e BASE_URL=http://todo-app:5000 todo-selenium-tests
```

## Layout

- `app/`: the Flask app and its Dockerfile
- `tests/`: the Selenium tests and their Dockerfile
- `Jenkinsfile`: the pipeline
