FROM python:3.11-slim

WORKDIR /app

# Install system deps that help pip install wheels when needed
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    wget \
    ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Copy project
COPY . /app

# Upgrade pip and install requirements
RUN python -m pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8501

CMD ["streamlit", "run", "src/ui.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
