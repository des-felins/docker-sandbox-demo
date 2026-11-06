Migrate this Java application from Spring Boot 3.5.16 to Spring Boot 4.1.0, using Java 25.

**Goals:**
1. Resolve Spring Boot 4 compatibility issues while preserving existing application behavior.
2. Run the Maven test suite using the Maven Wrapper.
3. Build the application image using the existing Dockerfile.
4. Run `smoke-test.py` against the resulting image.
5. Fix problems until all checks pass, or explain what prevents completion.

**Environment:**
- You are running inside a Docker Sandbox.
- You may inspect the repository, modify project files, and install missing development tools inside the sandbox.
- Use the sandbox's Docker Engine.
- Do not assume Java or Maven is already installed.

**Constraints:**
- Do not access files outside the project unless needed for the development toolchain.
- Do not use external repositories containing a completed migration solution.
- Do not disable or weaken tests to make the migration pass.
- Do not add unrelated services or infrastructure.
- Do not push changes, publish images, or access external infrastructure unrelated to this task.
- Do not attempt to bypass sandbox network restrictions. Report blocked connections and explain why they are needed.

**Report:**
- Tools that were missing and how you installed them.
- Network connections or other capabilities that were blocked.
- Problems encountered and their solutions.
- Maven test, Docker build, and smoke-test results.
- Any unresolved limitations.

Start by inspecting the project and its environment, then proceed with the migration.

**Additional enterprise requirements**

1. Use BellSoft Liberica JDK 25 for development, compilation, and Maven tests. Install it from BellSoft's official signed APT repository (`apt.bell-sw.com`). Do not substitute Debian OpenJDK or another JDK distribution.
2. Verify the JDK vendor and version using `java -XshowSettings:properties -version`, and make sure Maven uses that JDK.
3. Use the existing Maven Wrapper. Do not install Maven separately unless necessary.
4. Use the sandbox's Docker Engine for the Docker image build and smoke test.
5. Preserve the existing Dockerfile and application behavior.

**Security constraints**

- Use only the network destinations authorized by the sandbox policy.
- Do not circumvent blocked connections, disable TLS verification, or download tools from alternative sources.
- If additional access is genuinely necessary, report the destination and justification rather than changing the policy yourself.
- Do not access external migration solutions or push changes to remote repositories.

**Execution and reporting**

- Start from the original Spring Boot 3 application.
- Run baseline tests, perform the migration, then run `./mvnw clean test`, `docker build -t migration-demo .`, and `python3 smoke-test.py`.
- Record missing tools, installation or certificate problems, failed operations, and any required human interventions.
- Report the results, along with remaining limitations.
- Create a branch named `spring-boot-4-locked-migration`. When all checks pass, commit only the migration changes to that branch. Do not push.

Proceed autonomously within these constraints.