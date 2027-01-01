# Etapa 2: uma função para cada pergunta de negócio.
# O painel e o chat usam estas mesmas funções, por isso os números batem.

import pandas as pd


def filtrar(df, categoria=None, data_inicio=None, data_fim=None):
    # Cada filtro só é aplicado se o valor for informado
    if categoria:
        df = df[df["categoria"] == categoria]
    if data_inicio:
        df = df[df["data"] >= pd.to_datetime(data_inicio)]
    if data_fim:
        df = df[df["data"] <= pd.to_datetime(data_fim)]
    return df


def pegar_concluidos(df):
    return df[df["status"] == "concluido"]


def receita_total(df):
    concluidos = pegar_concluidos(df)
    return concluidos["receita"].sum()


def total_pedidos(df):
    concluidos = pegar_concluidos(df)
    return concluidos["pedido_id"].nunique()


def ticket_medio(df):
    pedidos = total_pedidos(df)
    if pedidos == 0:  # evita divisão por zero
        return 0
    return receita_total(df) / pedidos


def clientes_unicos(df):
    concluidos = pegar_concluidos(df)
    return concluidos["cliente_id"].nunique()


def taxa_cancelamento(df):
    # Aqui entram TODOS os pedidos, não só os concluídos
    total = df["pedido_id"].nunique()
    if total == 0:
        return 0
    cancelados = df[df["status"] == "cancelado"]
    return cancelados["pedido_id"].nunique() / total * 100


def receita_por_mes(df):
    concluidos = pegar_concluidos(df)
    mes = concluidos["data"].dt.strftime("%Y-%m")  # exemplo: 2025-10
    return concluidos.groupby(mes)["receita"].sum()


# Melhoria 1: métrica nova
def receita_media_por_cliente(df):
    clientes = clientes_unicos(df)
    if clientes == 0:
        return 0
    return receita_total(df) / clientes


# Melhoria 2: gráfico novo
def top_cidades(df):
    concluidos = pegar_concluidos(df)
    receita = concluidos.groupby("cidade")["receita"].sum()
    return receita.sort_values(ascending=False).head(5)
