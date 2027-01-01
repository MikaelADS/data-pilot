# Etapa 3: a tela do aplicativo.
# Para rodar: streamlit run app.py

import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

import metricas
from agente import perguntar
from ferramentas import formatar_moeda, formatar_percentual
from preparar_dados import carregar_dados


def mostrar_painel(df):
    st.title("Painel de vendas")

    categorias = ["Todas"] + sorted(df["categoria"].unique())
    categoria = st.selectbox("Categoria", categorias)
    if categoria != "Todas":
        df = metricas.filtrar(df, categoria)

    # Cards
    col1, col2, col3 = st.columns(3)
    col1.metric("Receita total", formatar_moeda(metricas.receita_total(df)))
    col2.metric("Pedidos concluídos", metricas.total_pedidos(df))
    col3.metric("Ticket médio", formatar_moeda(metricas.ticket_medio(df)))

    col4, col5, col6 = st.columns(3)
    col4.metric("Clientes únicos", metricas.clientes_unicos(df))
    col5.metric("Receita média por cliente", formatar_moeda(metricas.receita_media_por_cliente(df)))
    col6.metric("Taxa de cancelamento", formatar_percentual(metricas.taxa_cancelamento(df)))

    # Gráfico de receita por mês
    st.subheader("Receita por mês")
    por_mes = metricas.receita_por_mes(df).reset_index()
    grafico = px.bar(por_mes, x="data", y="receita", labels={"data": "Mês", "receita": "Receita (R$)"})
    grafico.update_xaxes(dtick="M1", tickformat="%m/%Y")
    st.plotly_chart(grafico)

    # Gráfico das cidades
    st.subheader("Cinco cidades que mais vendem")
    cidades = metricas.top_cidades(df).reset_index()
    grafico = px.bar(cidades, x="cidade", y="receita", labels={"cidade": "Cidade", "receita": "Receita (R$)"})
    st.plotly_chart(grafico)


def mostrar_mensagem(mensagem):
    with st.chat_message(mensagem["role"]):
        # O Streamlit entende $ como fórmula matemática; a barra evita isso
        st.markdown(mensagem["content"].replace("$", "\\$"))


def mostrar_chat(df):
    st.title("Converse com os dados")
    st.caption("Exemplo: Qual foi a receita de Móveis em outubro?")

    # O session_state guarda a conversa enquanto o app está aberto
    if "conversa" not in st.session_state:
        st.session_state.conversa = []

    for mensagem in st.session_state.conversa:
        mostrar_mensagem(mensagem)

    texto = st.chat_input("Pergunte sobre as vendas")
    if texto:
        pergunta = {"role": "user", "content": texto}
        mostrar_mensagem(pergunta)

        try:
            # Mostra um aviso enquanto o modelo responde
            with st.spinner("Pensando..."):
                texto_resposta, ferramentas_usadas = perguntar(df, st.session_state.conversa + [pergunta])
            resposta = {"role": "assistant", "content": texto_resposta}
            mostrar_mensagem(resposta)

            # Mostra de onde veio o número
            for ferramenta in ferramentas_usadas:
                st.code(ferramenta, language=None)

            st.session_state.conversa.append(pergunta)
            st.session_state.conversa.append(resposta)
        except Exception as erro:
            st.error(f"Não consegui responder. {erro}")


st.set_page_config(page_title="Data Pilot", layout="wide")
load_dotenv(override=True)  # lê a chave do arquivo .env (override: aceita mudanças sem reiniciar)

dados = carregar_dados()

menu = st.sidebar.radio("Data Pilot", ["Painel", "Converse com os dados"])
if menu == "Painel":
    mostrar_painel(dados)
else:
    mostrar_chat(dados)
