# syntax=docker/dockerfile:1
# Parameterized multi-stage build for any Java microservice.
# Build:  docker build -f Dockerfile.java --build-arg SERVICE=accounts -t aegis/accounts:local .
# The JDK 21 build stage means no local JDK is required — Docker provides the toolchain.
ARG SERVICE=accounts
FROM eclipse-temurin:21-jdk AS build
ARG SERVICE
WORKDIR /repo
COPY . .
RUN ./gradlew :micro-services:${SERVICE}:bootJar --no-daemon --stacktrace

FROM eclipse-temurin:21-jre
ARG SERVICE
WORKDIR /app
COPY --from=build /repo/apps/micro-services/${SERVICE}/build/libs/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["sh","-c","java -jar app.jar --server.port=${PORT:-8080}"]