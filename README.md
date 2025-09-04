# PySpark SQL Pipeline

![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![PySpark](https://img.shields.io/badge/pyspark-3.5.1-orange.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.36.0-brightgreen.svg)
![Docker](https://img.shields.io/badge/docker-ready-blue.svg)

[![GitHub](https://img.shields.io/badge/GitHub-NicolasYPS-black?logo=github)](https://github.com/NicolasYPS)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Nicolas%20Y%20P%20Souza-blue?logo=linkedin)](https://www.linkedin.com/in/nicolas-y-psouza)

Pipeline em **PySpark + SQL**, simulando transações financeiras (clientes, vendas, pagamentos no débito, crédito parcelado e PIX).

---

## Estrutura

```
pyspark_sql_pipeline/
├─ data/         # CSVs de entrada
├─ sql/          # Consultas SQL
├─ src/          # Código PySpark
├─ outputs/      # Resultados (CSV e Parquet)
├─ run_menu.py   # Menu interativo (CLI)
├─ app.py        # Interface Streamlit
├─ requirements.txt
├─ Dockerfile
├─ compose.yaml
└─ README.md
```

---

## Instalação Local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Requisitos: Python 3.10+, Java 11/17

---

## Uso

### Linha de comando
```bash
python src/main.py --sql-file sql/total_por_cliente.sql --log-level ERROR
```

### Menu interativo
```bash
python run_menu.py
```
Opções:
```
1 → Total por Cliente

2 → Pagamentos por Método

3 → Crédito Parcelado

4 → Rodar todos

0 → Sair

Saída limpa no console, resultados salvos em outputs/
```
### Interface Streamlit
```bash
streamlit run app.py
# abrir http://localhost:8501
```
Opções:
```
1 → Total por Cliente

2 → Pagamentos por Método

3 → Crédito Parcelado

4 → Rodar todos

0 → Sair

Saída limpa no console, resultados salvos em outputs/
```
<img src="images/image.png" alt="alt text" width="600" height="400"/>
<img src="images/image-01.png" alt="alt text" width="600" height="400"/>

---

## Docker

### Build
```bash
docker build -t pyspark-sql-pipeline:latest .
```

### Rodar pipeline (menu por padrão)
```bash
docker run --rm -v "$PWD/data:/app/data:ro" -v "$PWD/sql:/app/sql:ro" -v "$PWD/outputs:/app/outputs" pyspark-sql-pipeline:latest
```

### Rodar Streamlit
```bash
docker run --rm -p 8501:8501 -v "$PWD/data:/app/data:ro" -v "$PWD/sql:/app/sql:ro" -v "$PWD/outputs:/app/outputs" pyspark-sql-pipeline:latest streamlit run app.py --server.address=0.0.0.0
```

### Docker Compose
```bash
docker compose up --build
docker compose down
```

