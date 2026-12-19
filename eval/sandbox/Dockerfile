# Workspace for tasks that need no project environment (smoke and Polyglot),
# and the image the model proxy runs in. SWE-bench tasks use their own images.
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "pytest==9.0.2" uv
ENV PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
