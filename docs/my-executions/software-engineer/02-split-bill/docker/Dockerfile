FROM python:3.12.8-slim
RUN pip install --no-cache-dir pytest==8.1.1 hypothesis==6.122.3
ENV PYTHONDONTWRITEBYTECODE=1 HYPOTHESIS_STORAGE_DIRECTORY=/tmp/hypothesis
WORKDIR /work
