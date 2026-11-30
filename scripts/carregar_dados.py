"""
Carrega o AdventureWorks cru (CSVs do repositorio da Indicium) para o DuckDB que o dbt usa.

Uso:
    python scripts/carregar_dados.py "C:/caminho/databricks-datasources/fea/adventure_works"

Tudo cai no schema adventure_works, que e o unico que o enunciado permite usar.
"""

import sys
import pathlib
import duckdb

# Destino: arquivo DuckDB (o data warehouse do projeto) e schema dos dados crus
DB = pathlib.Path(__file__).resolve().parents[1] / "adventureworks.duckdb"
SCHEMA = "adventure_works"

# As 14 tabelas de origem que o projeto usa (das 68 do AdventureWorks)
TABELAS = [
    "salesorderheader", "salesorderdetail", "customer", "store", "creditcard",
    "salesreason", "salesorderheadersalesreason", "person", "address",
    "stateprovince", "countryregion", "product", "productsubcategory",
    "productcategory",
]


# Le os CSVs do repositorio da Indicium e grava cada tabela no DuckDB
def de_csv(con, pasta):
    for arquivo in sorted(pathlib.Path(pasta).glob("*.csv")):
        # o repositorio da Indicium nomeia como schema_tabela (ex: sales_salesorderheader)
        tabela = arquivo.stem.lower().split("_", 1)[-1]
        if tabela not in TABELAS:
            continue
        con.execute(
            f"create or replace table {SCHEMA}.{tabela} as "
            f"select * from read_csv_auto('{arquivo.as_posix()}', header=true)"
        )
        print(f"  ok {tabela}")


# Abre o DuckDB, carrega os CSVs e mostra quantas tabelas entraram
def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)

    con = duckdb.connect(str(DB))
    con.execute(f"create schema if not exists {SCHEMA};")

    print(f"Carregando para {DB}")
    de_csv(con, sys.argv[1])

    total = con.execute(
        "select count(*) from information_schema.tables where table_schema = ?", [SCHEMA]
    ).fetchone()[0]
    print(f"\n{total} tabelas no schema {SCHEMA}.")
    con.close()


if __name__ == "__main__":
    main()
