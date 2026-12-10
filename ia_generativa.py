
import ollama
from assistente import analisar_vendas, responder_pergunta


def perguntar_ia(pergunta, historico=None):

    dados = analisar_vendas()

    if dados is None:
        return "Nenhuma venda cadastrada."

    contexto = f"""
    Faturamento total: R$ {dados['faturamento_total']:.2f}
    Unidades vendidas: {dados['unidades_vendidas']}
    Produto campeão: {dados['produto_campeao']}
    Produto com menor faturamento: {dados['menor_faturamento']}
    Produto mais vendido: {dados['mais_vendido']}
    """

    mensagens = [
        {
            "role": "system",
            "content": f"""
            Você é o assistente comercial do SmartSales AI.

            Responda em português brasileiro.
            Seja claro, objetivo e profissional.

            Dados atuais da empresa:

            {contexto}

            Considere o histórico da conversa.
            Priorize os dados atuais sobre os dados anteriores.
            Não invente números ou informações.
            Se não houver dados suficientes, informe isso.
            Diferencie fatos de recomendações comerciais.
            """
        }
    ]

    if historico:
        mensagens.extend(historico[-6:])

    mensagens.append({
        "role": "user",
        "content": pergunta
    })

    try:

        resposta = ollama.chat(
            model="deepseek-r1:7b",
            messages=mensagens,
            options={
                "temperature": 0.3,
                "num_ctx": 4096
            }
        )

        conteudo = resposta.message.content

        if not conteudo or not conteudo.strip():
            raise ValueError("Resposta vazia da IA.")

        return conteudo

    except Exception as erro:

        print(f"Falha no DeepSeek: {erro}")

        resposta_reserva = responder_pergunta(pergunta)

        return (
            "⚠️ DeepSeek temporariamente indisponível.\n\n"
            "Assistente comercial de reserva ativado.\n\n"
            f"{resposta_reserva}"
        )


if __name__ == "__main__":

    print("SmartSales AI - DeepSeek Comercial")

    historico = []

    while True:

        pergunta = input("\nFaça uma pergunta: ")

        if pergunta.lower().strip() == "sair":
            break

        resposta = perguntar_ia(pergunta, historico)

        historico.append({
            "role": "user",
            "content": pergunta
        })

        historico.append({
            "role": "assistant",
            "content": resposta
        })

        print("\nResposta da IA:")
        print(resposta)
