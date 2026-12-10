import sqlite3
import pandas as pd
from pathlib import Path

DB = Path(__file__).resolve().parent / "smartsales.db"


def moeda(valor):
    return "R$ " + f"{valor:,.2f}".replace(
        ",", "X"
    ).replace(".", ",").replace("X", ".")


def analisar_vendas():

    with sqlite3.connect(DB) as conexao:
        vendas = pd.read_sql_query(
            "SELECT produto, valor, quantidade FROM vendas",
            conexao
        )

    if vendas.empty:
        return None

    vendas["faturamento"] = (
        vendas["valor"] * vendas["quantidade"]
    )

    produtos = vendas.groupby("produto")["faturamento"].sum()

    quantidades = vendas.groupby("produto")["quantidade"].sum()

    return {
        "faturamento_total": float(vendas["faturamento"].sum()),
        "unidades_vendidas": int(vendas["quantidade"].sum()),
        "produto_campeao": produtos.idxmax(),
        "menor_faturamento": produtos.idxmin(),
        "mais_vendido": quantidades.idxmax()
    }


def responder_pergunta(pergunta):

    dados = analisar_vendas()

    if dados is None:
        return "Nenhuma venda cadastrada."

    pergunta = pergunta.lower().strip()

    if "menor" in pergunta:
        return (
            f"O produto com menor faturamento é "
            f"{dados['menor_faturamento']}."
        )

    elif "campeão" in pergunta or "maior" in pergunta:
        return (
            f"O produto campeão em faturamento é "
            f"{dados['produto_campeao']}."
        )

    elif "mais vendido" in pergunta:
        return (
            f"O produto mais vendido é "
            f"{dados['mais_vendido']}."
        )

    elif "faturamento" in pergunta:
        return (
            f"O faturamento total é "
            f"{moeda(dados['faturamento_total'])}."
        )

    elif "quantidade" in pergunta or "unidades" in pergunta:
        return (
            f"Foram vendidas "
            f"{dados['unidades_vendidas']} unidades."
        )

    elif "recomendação" in pergunta or "melhorar" in pergunta:
        return (
            f"Avalie o desempenho do produto "
            f"{dados['menor_faturamento']} e acompanhe "
            f"a demanda do produto "
            f"{dados['mais_vendido']}."
        )

    else:
        return (
            "Pergunte sobre faturamento, produto campeão, "
            "produto mais vendido, quantidade ou recomendações."
        )


if __name__ == "__main__":

    print("SmartSales AI - Assistente Comercial")

    while True:

        pergunta = input("\nFaça uma pergunta: ")

        if pergunta.lower().strip() == "sair":
            break

        print(responder_pergunta(pergunta))
