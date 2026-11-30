# Docker Sandboxes & Sandbox Kits Demo

How much access does an AI coding agent need to complete a real development task?

This repository is a hands-on experiment with **Docker Sandboxes** and **Sandbox Kits**. The task is to migrate a working Java application from Spring Boot 3 to Spring Boot 4. The real subject is the agent's environment: how to let it edit code, resolve dependencies, and run tests without giving it unrestricted access to the host machine.

## The workload

The starting application uses:

- Spring Boot 3.5.16 and Java 25
- Maven (including the Maven wrapper)
- Spring Web, Spring Data JPA, Bean Validation, Flyway, and H2

The agent's assignment is to upgrade the project to Spring Boot 4.1.0, resolve compatibility issues, get the test suite passing, build the Docker image, and verify the application's behavior. The upgrade is substantial enough to require code changes, but small enough to keep the focus on sandboxing.

## What we're testing

The experiment has two stages:

1. **Run the migration in a Docker Sandbox.** Give the agent access to this repository and the tools and network destinations required for the task. Observe what it can change, install, and run, and what remains outside its reach.
2. **Make the environment repeatable with a Sandbox Kit.** Capture the required development tools, agent instructions, and access requirements as reusable configuration, then repeat the task from a clean starting point.

## Build and verify the application

Before starting the agent experiment, you can build and test the existing application locally. Its Dockerfile builds the Spring Boot application and packages it in an Eclipse Temurin Docker Hardened Image.

**Prerequisites:** Docker Engine or Docker Desktop running locally, and a Docker account for the DHI registry. The automated smoke test also requires Python 3.9 or newer; it uses only the standard library.

### Build the image

From the repository root:

```bash
docker login dhi.io
docker build -t migration-demo .
```

### Run the image manually

```bash
docker run --rm --name migration-demo -p 127.0.0.1:8080:8080 migration-demo
```

In another terminal, check that the application responds:

```bash
curl -i http://localhost:8080/fragments
```

The endpoint should respond with HTTP `200 OK` and a JSON list of fragments. Stop the application with `Ctrl+C` in the terminal running Docker.

### Run the automated smoke test

```bash
python3 smoke-test.py
```

You **do not need to start the application manually** before running this command. The script starts a temporary container from the `migration-demo` image on an automatically assigned localhost port, performs the checks, and removes the container when finished.

The test verifies that:

1. `GET /fragments` becomes available and returns a JSON list.
2. `POST /fragments` creates a fragment with HTTP `201 Created`, formats a numeric access fee as `"31.50 cr"`, and returns the expected `Location`, `ETag`, and `X-Archive-Source-Node` headers.
3. `GET /fragments/{id}` retrieves the created fragment with the expected data and preserves the `ETag`, `X-Archive-Source-Node`, and `Cache-Control` headers.

On success, the script prints `PASS` and exits with status `0`. On failure, it exits with status `1` and prints the recent container logs. To allow more startup time, run:

```bash
python3 smoke-test.py --timeout 120
```

To test a differently tagged image, use `--image IMAGE_NAME`. Run the same build and smoke-test commands before and after the Spring Boot migration to detect regressions in application behavior, serialization, and HTTP headers.

## Run the initial experiment

### Prerequisites

- Install the [`sbx` CLI](https://docs.docker.com/ai/sandboxes/get-started/) and sign in to Docker.
- Configure authentication for the coding agent you want to run.
- Use a clean Git branch so the agent's changes are easy to inspect.

TODO

To remove the sandbox after the experiment:

```bash
sbx rm spring-boot-migration
```

**Important:** The project directory is mounted read-write by default. The agent's edits appear in your host working tree. Removing a sandbox deletes its internal environment, **not** changes to files you shared with it. Use Git to inspect or revert those changes.

## Sandbox Kit: making it reusable

The next stage is to define a **Sandbox Kit** for this task rather than configuring a fresh agent environment by hand. The Kit should describe what the agent needs, such as:

- An Eclipse Temurin JDK 25 toolchain and the utilities needed to build and test the project
- Clear instructions for the migration and verification workflow
- Explicit network requirements for the model provider and build dependencies
- Only the credentials and filesystem access necessary for the task

TODO

## What to evaluate

TODO
