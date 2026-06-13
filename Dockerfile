FROM python:3.10-slim

WORKDIR /app

# Install system deps for pyspark and jupyter
RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-21-jre-headless build-essential git curl && \
    rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . /app

EXPOSE 8501

CMD ["streamlit", "run", "app_streamlit.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
