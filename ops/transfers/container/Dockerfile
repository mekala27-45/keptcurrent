# The transfers lab server in a container. Lab only: generated accounts, no real partner.
# Build from the repository root:
#   docker build -f ops/transfers/container/Dockerfile -t keptcurrent/transfers-lab .
FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /lab
COPY ops/__init__.py ops/__init__.py
COPY ops/transfers/__init__.py ops/transfers/lab.py ops/transfers/serve.py ops/transfers/
EXPOSE 2222
ENTRYPOINT ["python", "-m", "ops.transfers.serve"]
CMD ["--keys", "/keys", "--port", "2222"]
