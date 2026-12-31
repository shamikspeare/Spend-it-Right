# The co-pilot's web service, for Railway (or any host that runs a Dockerfile). Steps: docs/hosting.md
# The creator data is not in here. It is sent to the running service once with deploy/send_data.py.
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY backend/requirements.txt backend/
# torch and sentence-transformers are large and the chat does not need them
RUN grep -vE '^(torch|sentence-transformers|httpx2)==' backend/requirements.txt > /tmp/r.txt && pip install --no-cache-dir -r /tmp/r.txt
COPY backend/app backend/app
COPY models models
COPY deploy/start.py deploy/start.py
ENV PYTHONUNBUFFERED=1
CMD ["python","deploy/start.py"]
