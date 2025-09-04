import os
from pathlib import Path
import pandas as pd
import streamlit as st
from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, DoubleType, DateType
)

# --- Config básica ---
REPO_ROOT = Path(__file__).resolve().parent
DATA_DIR = REPO_ROOT / "data"
SQL_DIR = REPO_ROOT / "sql"
OUTPUTS_DIR = REPO_ROOT / "outputs"

RELATORIOS = {
    "Total por Cliente": ("total_por_cliente.sql", "total_por_cliente"),
    "Pagamentos por Método": ("pagamentos_por_metodo.sql", "pagamentos_por_metodo"),
    "Crédito Parcelado por Cliente": ("parcelado_credito_por_cliente.sql", "parcelado_credito"),
}

# Reduz barulho de logs
os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
os.environ.setdefault("PYSPARK_SUBMIT_ARGS", "--conf spark.ui.showConsoleProgress=false pyspark-shell")


@st.cache_resource
def get_spark() -> SparkSession:
    spark = (
        SparkSession.builder
        .appName("pyspark-sql-pipeline-ui")
        .master("local[*]")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def load_dataframes(spark: SparkSession):
    clientes_schema = StructType([
        StructField("cliente_id", StringType(), True),
        StructField("nome",       StringType(), True),
        StructField("idade",      IntegerType(), True),
        StructField("cidade",     StringType(), True),
        StructField("Estado",     StringType(), True),
        StructField("Regiao",     StringType(), True),
    ])
    vendas_schema = StructType([
        StructField("venda_id",        StringType(), True),
        StructField("cliente_id",      StringType(), True),
        StructField("valor",           DoubleType(), True),
        StructField("data",            DateType(), True),
        StructField("forma_pagamento", StringType(), True),
        StructField("parcelas",        IntegerType(), True),
    ])

    df_clientes = (
        spark.read
        .option("header", True)
        .schema(clientes_schema)
        .csv(str(DATA_DIR / "clientes.csv"))
    )
    df_vendas = (
        spark.read
        .option("header", True)
        .option("dateFormat", "yyyy-MM-dd")
        .schema(vendas_schema)
        .csv(str(DATA_DIR / "vendas.csv"))
    )
    df_clientes.createOrReplaceTempView("clientes")
    df_vendas.createOrReplaceTempView("vendas")


def run_sql(spark: SparkSession, sql_filename: str):
    sql_path = SQL_DIR / sql_filename
    with sql_path.open("r", encoding="utf-8") as f:
        query = f.read()
    return spark.sql(query)


def save_outputs(df, subdir: str):
    out_dir = OUTPUTS_DIR / subdir
    (out_dir / "csv").mkdir(parents=True, exist_ok=True)
    (out_dir / "parquet").mkdir(parents=True, exist_ok=True)

    # CSV (1 arquivo coalescido para facilitar)
    (df.coalesce(1)
       .write.mode("overwrite")
       .option("header", True)
       .csv(str(out_dir / "csv")))

    # Parquet (particionado pelo Spark)
    (df.write.mode("overwrite")
       .parquet(str(out_dir / "parquet")))

    return out_dir


def spark_df_to_pandas(df, max_rows=1000):
    # Cuidado: toPandas() coleta para a memória do driver. Como seu dataset é pequeno, ok.
    return df.limit(max_rows).toPandas()


# ========================= UI =========================

st.set_page_config(page_title="PySpark SQL Pipeline", layout="wide")
st.title("PySpark SQL Pipeline")

with st.sidebar:
    st.header("Opções")
    relatorio_nome = st.selectbox("Relatório", list(RELATORIOS.keys()))
    run_all = st.checkbox("Rodar todos os relatórios")
    btn_run = st.button("Executar")
    btn_clean = st.button("Limpar outputs")

if btn_clean:
    if OUTPUTS_DIR.exists():
        # Cuidado: apaga tudo em outputs/
        for p in OUTPUTS_DIR.glob("*"):
            if p.is_dir():
                for sub in p.glob("**/*"):
                    if sub.is_file():
                        sub.unlink()
                for sub in sorted(p.glob("**/*"), reverse=True):
                    if sub.is_dir():
                        sub.rmdir()
                p.rmdir()
            else:
                p.unlink()
    st.success("Outputs limpos.")

spark = get_spark()
# Carrega/Registra as views
load_dataframes(spark)

if btn_run:
    try:
        if run_all:
            tabs = st.tabs(list(RELATORIOS.keys()))
            for (tab, (nome, (sql_file, subdir))) in zip(tabs, RELATORIOS.items()):
                with tab:
                    df = run_sql(spark, sql_file)
                    out_dir = save_outputs(df, subdir)
                    st.subheader(nome)
                    st.caption(f"Consulta: `sql/{sql_file}` | Saída: `{out_dir}`")
                    pdf = spark_df_to_pandas(df)
                    st.dataframe(pdf, use_container_width=True)
                    # Pequeno gráfico quando fizer sentido
                    if "pagamentos_por_metodo" in subdir and not pdf.empty:
                        st.bar_chart(pdf.set_index("forma_pagamento")["total_gasto"])
        else:
            sql_file, subdir = RELATORIOS[relatorio_nome]
            df = run_sql(spark, sql_file)
            out_dir = save_outputs(df, subdir)
            st.caption(f"Consulta: `sql/{sql_file}` | Saída: `{out_dir}`")
            pdf = spark_df_to_pandas(df)
            st.dataframe(pdf, use_container_width=True)
            if "pagamentos_por_metodo" in subdir and not pdf.empty:
                st.bar_chart(pdf.set_index("forma_pagamento")["total_gasto"])
        st.success("Execução concluída.")
    except Exception as e:
        st.error(f"Falha ao executar: {e}")
        st.stop()

st.markdown("---")
st.markdown("**Dicas**: use a barra lateral para selecionar um relatório, rodar todos e limpar as saídas. "
            "Os resultados são salvos em `outputs/<relatorio>/{csv,parquet}`.")
