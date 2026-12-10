
# PROJETO SMARTSALES AI
# Sistema de análise comercial

vendas = [
    {"produto": "Notebook", "valor": 3500, "quantidade": 2},
    {"produto": "Mouse", "valor": 80, "quantidade": 10},
    {"produto": "Teclado", "valor": 150, "quantidade": 5},
    {"produto": "Monitor", "valor": 1200, "quantidade": 3},
    {"produto": "Celular", "valor": 2000, "quantidade": 4}
]
def calcular_faturamento(vendas):
    total = 0

    for venda in vendas:
        total += venda["valor"] * venda["quantidade"]

    return total


def calcular_comissao(faturamento):
    comissao = faturamento * 0.05
    return comissao


faturamento = calcular_faturamento(vendas)
comissao = calcular_comissao(faturamento)

print("===== SMARTSALES AI =====")
print(f"Faturamento total: R$ {faturamento:.2f}")
print(f"Comissão: R$ {comissao:.2f}")
print("=========================")




print("\n===== RELATORIO DE PRODUTOS =====")

for venda in vendas:
    total_produto = venda["valor"] * venda["quantidade"]

    print(f"Produto: {venda['produto']}")
    print(f"Faturamento: R$ {total_produto:.2f}")
    print("------------------------")



# IDENTIFICAR PRODUTO COM MAIOR FATURAMENTO

maior_faturamento = 0
produto_campeao = ""

for venda in vendas:
    total_produto = venda["valor"] * venda["quantidade"]

    if total_produto > maior_faturamento:
        maior_faturamento = total_produto
        produto_campeao = venda["produto"]

print("\n===== PRODUTO CAMPEAO =====")
print(f"Produto: {produto_campeao}")
print(f"Faturamento: R$ {maior_faturamento:.2f}")
print("==========================")


# CADASTRO DE NOVA VENDA

print("\n===== CADASTRAR NOVA VENDA =====")

produto = input("Digite o nome do produto: ")
valor = float(input("Digite o valor do produto: "))
quantidade = int(input("Digite a quantidade vendida: "))

nova_venda = {
    "produto": produto,
    "valor": valor,
    "quantidade": quantidade
}

vendas.append(nova_venda)

print("\nVenda cadastrada com sucesso!")
print(f"Produto: {produto}")
print(f"Valor total: R$ {valor * quantidade:.2f}")