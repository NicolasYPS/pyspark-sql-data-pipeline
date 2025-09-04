# Base: Python + Java (necessário pro Spark)
FROM openjdk:17-slim

# Variável pra Spark não reclamar
ENV SPARK_LOCAL_IP=127.0.0.1
ENV PYSPARK_PYTHON=python3
ENV PYSPARK_DRIVER_PYTHON=python3

# Instala dependências básicas
RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Define diretório de trabalho
WORKDIR /app

# Copia requirements primeiro para cache de build
COPY requirements.txt .

# Instala dependências Python
RUN pip3 install --no-cache-dir -r requirements.txt

# Copia o restante do projeto
COPY . .

# Porta do Streamlit
EXPOSE 8501

# Comando padrão: menu interativo (pode ser sobrescrito no docker run)
CMD ["python3", "run_menu.py"]
