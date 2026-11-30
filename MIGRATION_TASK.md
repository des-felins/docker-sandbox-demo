Migrate this Java application from Spring Boot 3.5.16 to Spring Boot 4.1.0, using Eclipse Temurin JDK 25.

**Goals:**
1. Resolve Spring Boot 4 compatibility issues while preserving existing application behavior.
2. Run the Maven test suite using the Maven Wrapper.
3. Build the application image using the existing Dockerfile and its pinned Eclipse Temurin Docker Hardened Images.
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