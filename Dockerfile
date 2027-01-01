FROM python:3.12-slim
WORKDIR /app
ENV BRIEFREADY_HOSTED=1
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agents.py brief_builder.py demos.py gap_guard.py proof_checker.py schemas.py server.py ./
COPY frontend/public ./frontend/public
COPY frontend/dist ./frontend/dist
EXPOSE 8000
CMD ["python","-m","uvicorn","server:app","--host","0.0.0.0","--port","8000"]
