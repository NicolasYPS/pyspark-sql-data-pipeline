#!/usr/bin/env python3
import os
import sys
import subprocess
from pathlib import Path

# Configurações
ORGANIZAR_SAIDA_POR_RELATORIO = True
LOG_LEVEL_PADRAO = "ERROR"  # saída limpa
REPO_ROOT = Path(__file__).resolve().parent
MAIN = REPO_ROOT / "src" / "main.py"

RELATORIOS = {
    "1": ("sql/total_por_cliente.sql",            "total_por_cliente"),
    "2": ("sql/pagamentos_por_metodo.sql",        "pagamentos_por_metodo"),
    "3": ("sql/parcelado_credito_por_cliente.sql","parcelado_credito"),
}

# Padrões de mensagens de log do Spark que queremos ocultar
SUPRESS_PATTERNS = (
    " WARN Utils:",                 # hostname / bind / etc
    " WARN NativeCodeLoader:",      # biblioteca nativa hadoop
    " WARN WindowExec:",            # avisos de janela
    " INFO ",                       # infos em geral
    "SparkR, use setLogLevel",      # dica de log
    "Spark context Web UI available",
    "To adjust logging level use sc.setLogLevel",
    "GarbageCollectionMetrics",     # GC metrics
)

def ambiente_limpo():
    """
    Define variáveis de ambiente para reduzir barulho do Spark.
    Não remove erros reais.
    """
    env = os.environ.copy()
    # Evita o aviso de loopback/hostname
    env.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    # Remove barra de progresso no console
    submit_args = env.get("PYSPARK_SUBMIT_ARGS", "")
    if "--conf spark.ui.showConsoleProgress=false" not in submit_args:
        submit_args = f"--conf spark.ui.showConsoleProgress=false {submit_args}".strip()
    # Necessário terminar com 'pyspark-shell' quando usado fora do próprio pyspark
    if "pyspark-shell" not in submit_args:
        submit_args = f"{submit_args} pyspark-shell".strip()
    env["PYSPARK_SUBMIT_ARGS"] = submit_args
    return env

def print_menu():
    print("\nSelecione um relatório:")
    for k, (sql, nome) in RELATORIOS.items():
        print(f"  {k}) {nome}  ({sql})")
    print("  4) Rodar TODOS")
    print("  0) Sair")

def run_sql(sql_path: str, out_dir: Path | None, log_level: str = LOG_LEVEL_PADRAO):
    cmd = [sys.executable, str(MAIN), "--sql-file", sql_path, "--log-level", log_level]
    if out_dir:
        cmd += ["--out-dir", str(out_dir)]

    env = ambiente_limpo()
    # Captura STDOUT+STDERR, filtrando linhas de WARN/INFO comuns do Spark
    proc = subprocess.Popen(
        cmd, cwd=str(REPO_ROOT), env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
    )

    # Saída "limpa": mostramos tudo que não bate nos padrões acima
    # (tabelas do DataFrame aparecem normalmente)
    assert proc.stdout is not None
    for line in proc.stdout:
        if any(pat in line for pat in SUPRESS_PATTERNS):
            continue
        # Também removemos linhas completamente em branco repetitivas
        if line.strip() == "":
            continue
        print(line.rstrip())

    proc.wait()
    if proc.returncode != 0:
        raise subprocess.CalledProcessError(proc.returncode, cmd)

def escolher_relatorio():
    print_menu()
    return input("\nDigite a opção: ").strip()

def main():
    while True:
        opc = escolher_relatorio()
        if opc == "0":
            print("Encerrando.")
            return
        elif opc == "4":
            for _, (sql, nome) in RELATORIOS.items():
                out = (REPO_ROOT / "outputs" / nome) if ORGANIZAR_SAIDA_POR_RELATORIO else (REPO_ROOT / "outputs")
                run_sql(sql, out)
            print("\nConcluído. Confira os resultados em 'outputs/'.")
        elif opc in RELATORIOS:
            sql, nome = RELATORIOS[opc]
            out = (REPO_ROOT / "outputs" / nome) if ORGANIZAR_SAIDA_POR_RELATORIO else (REPO_ROOT / "outputs")
            run_sql(sql, out)
            print("\nConcluído. Confira os resultados em 'outputs/'.")
        else:
            print("Opção inválida. Tente novamente.")

if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        print(f"\nFalha ao executar comando: {e}", file=sys.stderr)
        sys.exit(e.returncode)
