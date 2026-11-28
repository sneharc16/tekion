FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=7860
WORKDIR /workspace
COPY apps/vision/requirements.txt /workspace/requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 1000 vision
COPY apps/api /workspace/apps/api
COPY apps/vision /workspace/apps/vision
USER vision
EXPOSE 7860
CMD ["sh", "-c", "uvicorn apps.vision.app:app --host 0.0.0.0 --port ${PORT:-7860}"]
