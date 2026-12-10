import pandas as pd
from sklearn.linear_model import LinearRegression


def prever_faturamento():

    dados = pd.DataFrame({
        "mes": [1, 2, 3, 4, 5, 6],
        "faturamento": [1000, 1200, 1400, 1600, 1800, 2000]
    })

    X = dados[["mes"]]
    y = dados["faturamento"]

    modelo = LinearRegression()

    modelo.fit(X, y)

    proximo_mes = pd.DataFrame({"mes": [7]})

    previsao = modelo.predict(proximo_mes)

    return dados, float(previsao[0])
