FROM eclipse-temurin:8-jre@sha256:d774fec55d96905c7f78de59586ce17cc2ece698116cba0a6906a957b3d8543e
WORKDIR /app
COPY target/claims-intake-1.4.0.jar /app/app.jar
# DP-01: run as a numbered user with no shell and no home, not as root.
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
