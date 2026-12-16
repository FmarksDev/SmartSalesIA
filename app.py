import streamlit as st
from previsao import prever_faturamento
from assistente import responder_pergunta
from ia_generativa import perguntar_ia
import sqlite3
import pandas as pd
import io
import altair as alt
from pathlib import Path

st.set_page_config(page_title='SmartSales AI', page_icon='📊', layout='wide')
DB = Path(__file__).resolve().parent / 'smartsales.db'

def executar(sql, parametros=()):
    with sqlite3.connect(DB) as conexao:
        conexao.execute(sql, parametros)

def moeda(valor):
    return 'R$ ' + f'{valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

def grafico(dados, campo, titulo, cor):
    tabela = dados.groupby('produto')[campo].sum().reset_index()
    figura = alt.Chart(tabela).mark_bar(color=cor, cornerRadiusEnd=5).encode(
        x=alt.X(f'{campo}:Q', title=titulo),
        y=alt.Y('produto:N', title='Produto', sort='-x'),
        tooltip=['produto:N', f'{campo}:Q']
    ).properties(height=350)
    st.altair_chart(figura, width='stretch')

def exportar(dados, nome, aba):
    arquivo = io.BytesIO()
    with pd.ExcelWriter(arquivo, engine='openpyxl') as writer:
        dados.to_excel(writer, index=False, sheet_name=aba)
    st.download_button('📥 Baixar relatório Excel', arquivo.getvalue(), file_name=nome,
                       mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

st.title('📊 SmartSales AI')
st.subheader('Sistema Inteligente de Gestão de Vendas')
st.sidebar.title('📊 SmartSales AI')
st.sidebar.caption('MENU PRINCIPAL')
pagina = st.sidebar.radio('Navegação', ['Dashboard', 'Cadastrar venda', 'Gerenciar vendas', 'Relatórios', 'Inteligência Artificial', 'Exportar Excel'], label_visibility='collapsed')
st.sidebar.divider()
st.sidebar.caption('Versão 1.0')

executar("""
CREATE TABLE IF NOT EXISTS vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produto TEXT NOT NULL,
    valor REAL NOT NULL,
    quantidade INTEGER NOT NULL
)
""")

if pagina == 'Cadastrar venda':
    st.header('📦 Cadastrar nova venda')
    with st.form('formulario_venda', clear_on_submit=True):
        produto = st.text_input('Nome do produto')
        valor = st.number_input('Valor unitário (R$)', min_value=0.01, step=0.01, format='%.2f')
        quantidade = st.number_input('Quantidade', min_value=1, step=1)
        if st.form_submit_button('Cadastrar venda'):
            if not produto.strip():
                st.error('Informe o nome do produto!')
            else:
                executar('INSERT INTO vendas (produto, valor, quantidade) VALUES (?, ?, ?)', (produto.strip(), valor, quantidade))
                st.success('Venda cadastrada com sucesso!')
else:
    with sqlite3.connect(DB) as conexao:
        vendas = pd.read_sql_query('SELECT id, produto, valor, quantidade FROM vendas', conexao)
    if mensagem := st.session_state.pop('mensagem_venda', None):
        st.success(mensagem)
    if vendas.empty:
        st.warning('Nenhuma venda cadastrada.')
        st.stop()
    vendas['produto'] = vendas['produto'].str.strip()
    vendas['faturamento'] = vendas['valor'] * vendas['quantidade']
    faturamento_total = vendas['faturamento'].sum()
    quantidade_total = vendas['quantidade'].sum()
    faturamento_produtos = vendas.groupby('produto')['faturamento'].sum()
    quantidade_produtos = vendas.groupby('produto')['quantidade'].sum()

    if pagina == 'Dashboard':
        st.header('📊 Visão geral das vendas')
        col1, col2, col3 = st.columns(3)
        col1.metric('💰 Faturamento total', moeda(faturamento_total), border=True)
        col2.metric('📦 Unidades vendidas', int(quantidade_total), border=True)
        col3.metric('🏆 Produto campeão', faturamento_produtos.idxmax(), border=True)
        st.divider()
        st.subheader('Faturamento por produto')
        grafico(vendas, 'faturamento', 'Faturamento (R$)', '#3B82F6')

    elif pagina == 'Gerenciar vendas':
        st.header('⚙️ Gerenciar vendas')
        id_selecionado = st.selectbox('Selecione uma venda', vendas['id'].tolist(), format_func=lambda i: f"ID {i} - {vendas.loc[vendas['id'] == i, 'produto'].iloc[0]}")
        venda = vendas.loc[vendas['id'] == id_selecionado].iloc[0]
        st.subheader('Editar venda')
        with st.form(f'editar_{id_selecionado}'):
            produto = st.text_input('Nome do produto', value=str(venda['produto']))
            valor = st.number_input('Valor unitário (R$)', min_value=0.01, value=float(venda['valor']), step=0.01, format='%.2f')
            quantidade = st.number_input('Quantidade', min_value=1, value=int(venda['quantidade']), step=1)
            if st.form_submit_button('💾 Salvar alterações'):
                if not produto.strip():
                    st.error('Informe o nome do produto!')
                else:
                    executar('UPDATE vendas SET produto = ?, valor = ?, quantidade = ? WHERE id = ?', (produto.strip(), valor, quantidade, int(id_selecionado)))

                    st.session_state['mensagem_venda'] = 'Venda atualizada com sucesso!'
                    st.rerun()

        st.divider()
        st.subheader('🗑️ Excluir venda')

        confirmar = st.checkbox(
            'Confirmo que desejo excluir esta venda.',
            key=f'confirmar_{id_selecionado}'
        )

        if st.button('Excluir venda', disabled=not confirmar):
            executar(
                'DELETE FROM vendas WHERE id = ?',
                (int(id_selecionado),)
            )
            st.session_state['mensagem_venda'] = 'Venda excluída com sucesso!'
            st.rerun()

    elif pagina == 'Relatórios':
        st.header('📈 Relatórios de vendas')

        produtos = sorted(vendas['produto'].unique())

        selecionado = st.selectbox(
            'Filtrar por produto',
            ['Todos os produtos'] + produtos
        )

        filtradas = vendas.copy()

        if selecionado != 'Todos os produtos':
            filtradas = filtradas[
                filtradas['produto'] == selecionado
            ]

        pesquisa = st.text_input('🔎 Pesquisar produto')

        if pesquisa.strip():
            filtradas = filtradas[
                filtradas['produto'].str.contains(
                    pesquisa.strip(),
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        col1, col2 = st.columns(2)

        col1.metric(
            '💰 Faturamento filtrado',
            moeda(filtradas['faturamento'].sum()),
            border=True
        )

        col2.metric(
            '📦 Unidades vendidas',
            int(filtradas['quantidade'].sum()),
            border=True
        )

        st.dataframe(
            filtradas,
            hide_index=True,
            width='stretch',
            column_config={
                'produto': 'Produto',
                'valor': st.column_config.NumberColumn(
                    'Valor unitário',
                    format='R$ %.2f'
                ),
                'quantidade': 'Quantidade',
                'faturamento': st.column_config.NumberColumn(
                    'Faturamento',
                    format='R$ %.2f'
                )
            }
        )

        if filtradas.empty:
            st.warning('Nenhum produto encontrado.')
        else:
            st.divider()
            st.subheader('Faturamento por produto')

            grafico(
                filtradas,
                'faturamento',
                'Faturamento (R$)',
                '#3B82F6'
            )

            st.subheader('Quantidade vendida por produto')

            grafico(
                filtradas,
                'quantidade',
                'Unidades vendidas',
                '#10B981'
            )

            st.divider()
            st.subheader('Exportar relatório filtrado')

            exportar(
                filtradas,
                'relatorio_filtrado.xlsx',
                'Vendas filtradas'
            )

    elif pagina == 'Inteligência Artificial':
        st.header('🧠 Inteligência Artificial')
        st.subheader('Central de inteligência comercial')

        maior = faturamento_produtos.idxmax()
        menor = faturamento_produtos.idxmin()
        mais_vendido = quantidade_produtos.idxmax()

        col1, col2 = st.columns(2)

        col1.metric(
            '🏆 Maior faturamento',
            maior,
            border=True
        )

        col2.metric(
            '📦 Produto mais vendido',
            mais_vendido,
            border=True
        )

        st.divider()
        st.subheader('📊 Diagnóstico comercial')

        st.success(
            f'O produto {maior} possui o maior faturamento: '
            f'{moeda(faturamento_produtos.max())}.'
        )

        st.info(
            f'O produto {mais_vendido} possui a maior quantidade vendida: '
            f'{int(quantidade_produtos.max())} unidades.'
        )

        st.warning(
            f'O produto {menor} apresenta o menor faturamento registrado.'
        )
        st.divider()
        st.subheader('💡 Recomendações comerciais')

        participacao = (
            faturamento_produtos.max() / faturamento_total
        ) * 100

        col1, col2 = st.columns(2)

        col1.metric(
            'Participação do produto campeão',
            f'{participacao:.1f}%',
            border=True
        )

        col2.metric(
            'Ticket médio por registro',
            moeda(faturamento_total / len(vendas)),
            border=True
        )

        st.progress(float(participacao / 100))

        if participacao >= 50:
            st.warning(
                f'O produto {maior} concentra '
                f'{participacao:.1f}% do faturamento. '
                'Avalie oportunidades de diversificação.'
            )
        else:
            st.success(
                'Nenhum produto concentra 50% ou mais '
                'do faturamento total.'
            )

        st.info(
            f'Avalie a disponibilidade em estoque '
            f'e a demanda do produto {mais_vendido}.'
        )

        st.info(
            f'Analise o preço, a divulgação e a '
            f'disponibilidade do produto {menor}.'
        )
        st.divider()
        st.subheader('🤖 Machine Learning')

        dados_ml, previsao_ml = prever_faturamento()

        st.caption('Modelo de regressão linear')

        st.metric(
            'Previsão demonstrativa de faturamento',
            moeda(previsao_ml),
            border=True
        )

        dados_previsao = pd.DataFrame({
            'mes': [7],
            'faturamento': [previsao_ml]
        })

        dados_grafico_ml = pd.concat(
            [dados_ml, dados_previsao],
            ignore_index=True
        )

        st.line_chart(
            dados_grafico_ml,
            x='mes',
            y='faturamento'
        )

        st.info(
            'Previsão experimental baseada em dados fictícios. '
            'Não representa uma previsão real das vendas.'
        )

        st.divider()
        st.subheader('💬 Assistente Comercial')

        st.caption(
            'Faça perguntas sobre os resultados das suas vendas.'
        )

        if 'mensagens' not in st.session_state:
            st.session_state['mensagens'] = []

        if st.button('Limpar conversa'):
            st.session_state['mensagens'] = []
            st.rerun()

        for mensagem in st.session_state['mensagens']:
            with st.chat_message(mensagem['role']):
                st.write(mensagem['content'])

        pergunta = st.chat_input(
            'Digite sua pergunta sobre vendas...'
        )

        if pergunta:

            st.session_state['mensagens'].append({
                'role': 'user',
                'content': pergunta
            })

            with st.chat_message('user'):
                st.write(pergunta)

            with st.spinner("DeepSeek está analisando os dados..."):
                
                resposta = perguntar_ia(
                    pergunta,
                    st.session_state['mensagens'][:-1]
                )


            with st.chat_message('assistant'):
                st.write(resposta)

            st.session_state['mensagens'].append({
                'role': 'assistant',
                'content': resposta
            })


    elif pagina == 'Exportar Excel':
        st.header('📥 Exportar relatório de vendas')

        st.write('Baixe o relatório completo das vendas cadastradas.')

        exportar(
            vendas,
            'relatorio_smartsales.xlsx',
            'Vendas'
        )
