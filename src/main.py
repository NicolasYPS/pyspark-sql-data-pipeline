from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, DoubleType, DateType
)
import argparse
import sys

# ---------------------------
# Utilidades
# ---------------------------

def carregar_sql(caminho_sql: Path) -> str:
    """Lê o conteúdo de um arquivo .sql (UTF-8)."""
    with caminho_sql.open("r", encoding="utf-8") as f:
        return f.read()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Pipeline SQL com PySpark (lê CSV, registra views e executa SQL)."
    )
    p.add_argument("--data-dir", default="data", help="Diretório com os CSVs (padrão: data)")
    p.add_argument("--sql-file", default="sql/total_por_cliente.sql", help="Arquivo SQL a executar")
    p.add_argument("--out-dir", default="outputs", help="Diretório de saída (padrão: outputs)")
    p.add_argument("--master", default="local[*]", help='Spark master (padrão: "local[*]")')
    p.add_argument(
        "--log-level",
        default="ERROR",
        choices=["ALL", "DEBUG", "INFO", "WARN", "ERROR", "FATAL", "OFF"],
        help="Nível de logs do Spark (padrão: ERROR)",
    )
    return p.parse_args()


def validar_arquivos(data_dir: Path, sql_file: Path) -> None:
    """Garante que diretórios e arquivos necessários existem antes de rodar."""
    if not data_dir.exists():
        print(f"ERRO: diretório de dados não encontrado: {data_dir}", file=sys.stderr)
        sys.exit(1)

    clientes_csv = data_dir / "clientes.csv"
    vendas_csv = data_dir / "vendas.csv"

    faltando = [p for p in (clientes_csv, vendas_csv) if not p.exists()]
    if faltando:
        print("ERRO: arquivo(s) de dados não encontrado(s):", file=sys.stderr)
        for p in faltando:
            print(f"  - {p}", file=sys.stderr)
        sys.exit(1)

    if not sql_file.exists():
        print(f"ERRO: arquivo SQL não encontrado: {sql_file}", file=sys.stderr)
        sys.exit(1)


def criar_spark(app_name: str, master: str, log_level: str) -> SparkSession:
    """Cria a SparkSession e ajusta o nível de log."""
    spark = (
        SparkSession.builder
        .appName(app_name)
        .master(master)
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel(log_level)
    return spark


# ---------------------------
# Programa principal
# ---------------------------

def main() -> None:
    args = parse_args()

    raiz = Path(__file__).resolve().parents[1]
    data_dir = (raiz / args.data_dir).resolve()
    out_dir = (raiz / args.out_dir).resolve()
    sql_file = (raiz / args.sql_file).resolve()

    validar_arquivos(data_dir, sql_file)
    out_dir.mkdir(parents=True, exist_ok=True)

    spark = criar_spark(
        app_name="PipelineSQL-PySpark",
        master=args.master,
        log_level=args.log_level
    )

    # === Schemas explícitos ===
    # Importante: "Regiao" (sem acento) para evitar problemas de parsing/encoding.
    clientes_schema = StructType([
        StructField("cliente_id", StringType(), True),  # preserva zeros à esquerda (ex.: 0001)
        StructField("nome",       StringType(), True),
        StructField("idade",      IntegerType(), True),
        StructField("cidade",     StringType(), True),
        StructField("Estado",     StringType(), True),
        StructField("Regiao",     StringType(), True),
    ])

    vendas_schema = StructType([
        StructField("venda_id",        StringType(), True),
        StructField("cliente_id",      StringType(), True),  # string para casar com 0001...
        StructField("valor",           DoubleType(), True),
        StructField("data",            DateType(), True),    # yyyy-MM-dd
        StructField("forma_pagamento", StringType(), True),  # debito | credito | pix
        StructField("parcelas",        IntegerType(), True), # null para débito/pix
    ])

    # Caminhos dos CSVs
    clientes_csv = data_dir / "clientes.csv"
    vendas_csv   = data_dir / "vendas.csv"

    # Leitura com schemas
    df_clientes = (
        spark.read
        .option("header", True)
        .schema(clientes_schema)
        .csv(str(clientes_csv))
    )

    df_vendas = (
        spark.read
        .option("header", True)
        .option("dateFormat", "yyyy-MM-dd")
        .schema(vendas_schema)
        .csv(str(vendas_csv))
    )

    # Views temporárias
    df_clientes.createOrReplaceTempView("clientes")
    df_vendas.createOrReplaceTempView("vendas")

    # Carrega SQL e executa
    consulta_sql = carregar_sql(sql_file)
    try:
        df_resultado = spark.sql(consulta_sql)
    except Exception as e:
        print(f"ERRO ao executar SQL em: {sql_file}", file=sys.stderr)
        print(f"Mensagem: {e}", file=sys.stderr)
        spark.stop()
        sys.exit(1)

    # Mostra no console
    df_resultado.show(truncate=False)

    # Escrita das saídas
    (df_resultado.coalesce(1)
        .write.mode("overwrite")
        .option("header", True)
        .csv(str(out_dir / "csv")))

    (df_resultado.write.mode("overwrite")
        .parquet(str(out_dir / "parquet")))

    spark.stop()


if __name__ == "__main__":
    main()
