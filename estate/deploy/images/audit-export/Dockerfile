FROM python:3.9-slim-buster@sha256:320a7a4250aba4249f458872adecf92eea88dc6abd2d76dc5c0f01cac9b53990
WORKDIR /job
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY audit_export ./audit_export
RUN useradd --system --uid 10002 job
USER 10002
ENTRYPOINT ["python", "-m", "audit_export.export"]
