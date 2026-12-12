# answer IMG-01: Ubuntu 20.04 (focal) ended 2025-05-31. Same Java 17 runtime on Ubuntu 24.04 (noble).
FROM eclipse-temurin:17-jre-noble@sha256:115348f555cbf3025f5e4815e942538d642038a74976b6236cd6130f3b039004
WORKDIR /app
COPY target/eligibility-api-2.2.0.jar /app/app.jar
RUN useradd --system --uid 10001 app
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
