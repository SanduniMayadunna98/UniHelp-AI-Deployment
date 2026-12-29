FROM python:3.12-slim
WORKDIR /app
ENV PYTHONPATH=/app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY cloud/serve.py ./cloud/serve.py
ENTRYPOINT ["python","/app/cloud/serve.py"]
