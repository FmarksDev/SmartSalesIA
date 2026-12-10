# SMARTSALES AI - MENU PRINCIPAL
import sqlite3
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
conexao = sqlite3.connect("smartsales.db")
cursor = conexao.cursor()


cursor.execute("SELECT produto, valor, quantidade FROM vendas")

registros = cursor.fetchall()

vendas = []

for registro in registros:
    nova_venda = {
        "produto": registro[0],
        "valor": registro[1],
        "quantidade": registro[2]
    }

    vendas.append(nova_venda)




while True:
    print("\n===== SMARTSALES AI =====")
    print("1 - Cadastrar nova venda")
    print("2 - Consultar faturamento")
    print("3 - Produto campeão")
    print("4 - Listar vendas")
    print("5 - Relatório de vendas")
    print("6 - Gráfico de faturamento")
    print("7 - Exportar relatório para Excel")
    print("0 - Sair")


    opcao = input("Escolha uma opção: ")

    if opcao == "0":
        conexao.close()
        print("Encerrando o sistema...")
        break

    elif opcao == "1":
        try:
            produto = input("Nome do produto: ").strip()

            if not produto:
                print("O nome do produto não pode ficar vazio!")
                continue

            valor = float(input("Valor unitário: ").replace(",", "."))

            if valor <= 0:
                print("O valor deve ser maior que zero!")
                continue

            quantidade = int(input("Quantidade: "))

            if quantidade <= 0:
                print("A quantidade deve ser maior que zero!")
                continue

        except ValueError:
            print("Erro: informe valores numéricos válidos!")
            continue

        nova_venda = {
            "produto": produto,
            "valor": valor,
            "quantidade": quantidade
        }

        vendas.append(nova_venda)
        cursor.execute(
            "INSERT INTO vendas (produto, valor, quantidade) VALUES (?, ?, ?)",
            (produto, valor, quantidade)
        )

        conexao.commit()

        print("\nVenda cadastrada com sucesso!")
        print(f"Total: R$ {valor * quantidade:.2f}")

    elif opcao == "2":
        faturamento_total = 0

        for venda in vendas:
            total_produto = venda["valor"] * venda["quantidade"]
            faturamento_total += total_produto

        print("\n===== FATURAMENTO TOTAL =====")
        print(f"Total de vendas: R$ {faturamento_total:.2f}")
        print("============================")
    elif opcao == "3":
        if not vendas:
            print("Nenhuma venda cadastrada.")
        else:
            faturamento_produtos = {}

            for venda in vendas:
                produto = venda["produto"].strip()
                total = venda["valor"] * venda["quantidade"]

                if produto in faturamento_produtos:
                    faturamento_produtos[produto] += total
                else:
                    faturamento_produtos[produto] = total

            produto_campeao = max(
                faturamento_produtos,
                key=faturamento_produtos.get
            )

            maior_faturamento = faturamento_produtos[produto_campeao]

            print("\n===== PRODUTO CAMPEAO =====")
            print(f"Produto: {produto_campeao}")
            print(f"Faturamento: R$ {maior_faturamento:.2f}")
            print("==========================")


    elif opcao == "4":
        print("\n===== LISTA DE VENDAS =====")

        if not vendas:
            print("Nenhuma venda cadastrada.")
        else:
            for venda in vendas:
                produto = venda["produto"]
                valor = venda["valor"]
                quantidade = venda["quantidade"]
                total = valor * quantidade

                print(f"\nProduto: {produto}")
                print(f"Valor unitário: R$ {valor:.2f}")
                print(f"Quantidade: {quantidade}")
                print(f"Total: R$ {total:.2f}")
                print("------------------------")


    elif opcao == "5":
        print("\n===== RELATORIO DE VENDAS =====")

        if not vendas:
            print("Nenhuma venda cadastrada.")
        else:
            relatorio = {}

            for venda in vendas:
                produto = venda["produto"].strip()
                quantidade = venda["quantidade"]
                total = venda["valor"] * quantidade

                if produto not in relatorio:
                    relatorio[produto] = {
                        "quantidade": 0,
                        "faturamento": 0
                    }

                relatorio[produto]["quantidade"] += quantidade
                relatorio[produto]["faturamento"] += total

            for produto, dados in relatorio.items():
                print(f"\nProduto: {produto}")
                print(f"Quantidade vendida: {dados['quantidade']}")
                print(f"Faturamento: R$ {dados['faturamento']:.2f}")
                print("------------------------")
    elif opcao == "6":
        if not vendas:
            print("Nenhuma venda cadastrada.")
        else:
            faturamento_produtos = {}

            for venda in vendas:
                produto = venda["produto"].strip()
                total = venda["valor"] * venda["quantidade"]

                if produto in faturamento_produtos:
                    faturamento_produtos[produto] += total
                else:
                    faturamento_produtos[produto] = total

            produtos = list(faturamento_produtos.keys())
            valores = list(faturamento_produtos.values())

            plt.figure(figsize=(10, 5))
            plt.bar(produtos, valores, color="royalblue")
            plt.title("SmartSales AI - Faturamento por produto")
            plt.xlabel("Produtos")
            plt.ylabel("Faturamento (R$)")
            plt.tight_layout()
            plt.show()
    elif opcao == "7":
        if not vendas:
            print("Nenhuma venda cadastrada.")
        else:
            relatorio = {}

            for venda in vendas:
                produto = venda["produto"].strip()
                quantidade = venda["quantidade"]
                total = venda["valor"] * quantidade

                if produto not in relatorio:
                    relatorio[produto] = {
                        "quantidade": 0,
                        "faturamento": 0
                    }

                relatorio[produto]["quantidade"] += quantidade
                relatorio[produto]["faturamento"] += total

            planilha = Workbook()
            aba = planilha.active
            aba.title = "Relatório de Vendas"

            aba.append(["Produto", "Quantidade", "Faturamento"])

            quantidade_total = 0
            faturamento_total = 0

            for produto, dados in relatorio.items():
                aba.append([
                    produto,
                    dados["quantidade"],
                    dados["faturamento"]
                ])

                quantidade_total += dados["quantidade"]
                faturamento_total += dados["faturamento"]

            aba.append(["TOTAL", quantidade_total, faturamento_total])
            aba.column_dimensions["A"].width = 30
            aba.column_dimensions["B"].width = 18
            aba.column_dimensions["C"].width = 22

            for celula in aba[1]:
                celula.font = Font(bold=True, color="FFFFFF")
                celula.fill = PatternFill("solid", fgColor="17365D")
                celula.alignment = Alignment(horizontal="center")

            for linha in aba.iter_rows(min_row=2, min_col=3, max_col=3):
                for celula in linha:
                    celula.number_format = '"R$" #,##0.00'

            for celula in aba[aba.max_row]:
                celula.font = Font(bold=True)
                celula.fill = PatternFill("solid", fgColor="D9E8FA")

            borda = Side(style="thin", color="D0D0D0")

            for linha in aba.iter_rows():
                for celula in linha:
                    celula.border = Border(
                        left=borda,
                        right=borda,
                        top=borda,
                        bottom=borda
                    )

            aba.freeze_panes = "A2"

            planilha.save("relatorio_vendas.xlsx")

            print("Relatório exportado com sucesso!")
            print("Arquivo: relatorio_vendas.xlsx")

    else:
        print("Opção inválida!")
