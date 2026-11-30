FROM dhi.io/eclipse-temurin:25-jdk-alpine-dev@sha256:b26a12a08cbfac4163dfc8975117d2c0c934cd134bdf3c6f9d3d6fabca5c14b9 AS builder
WORKDIR /workspace

COPY pom.xml mvnw ./
COPY .mvn/ .mvn/
RUN chmod +x mvnw

COPY src/ src/

RUN ./mvnw package && cp target/migration-demo-*.jar application.jar

RUN mkdir -p /workspace/extracted \
    && java -Djarmode=tools \
       -jar application.jar \
       extract \
       --layers \
       --destination /workspace/extracted

FROM dhi.io/eclipse-temurin:25-alpine@sha256:ac4532028c964814ac5835e7880a9d3f63ebf9089d0ab6ba238276ca5fcf0c9e

WORKDIR /application

COPY --from=builder /workspace/extracted/dependencies/ ./
COPY --from=builder /workspace/extracted/spring-boot-loader/ ./
COPY --from=builder /workspace/extracted/snapshot-dependencies/ ./
COPY --from=builder /workspace/extracted/application/ ./

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "application.jar"]
