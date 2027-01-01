# Etapa 5: apresentar as métricas ao modelo como ferramentas.
# O modelo não vê o código. Ele escolhe pelo nome e pela descrição.

import json

import metricas


def formatar_moeda(valor):
    texto = f"{valor:,.2f}"            # 1234.5 vira 1,234.50
    texto = texto.replace(",", "X")    # 1X234.50
    texto = texto.replace(".", ",")    # 1X234,50
    texto = texto.replace("X", ".")    # 1.234,50
    return "R$ " + texto


def formatar_percentual(valor):
    return f"{valor:.2f}%".replace(".", ",")


def formatar_tabela(tabela):
    # Transforma o resultado de um groupby em dicionário: {"Recife": "R$ 10,00"}
    resultado = {}
    for nome, valor in tabela.items():
        resultado[nome] = formatar_moeda(valor)
    return resultado


# Todas as ferramentas aceitam os mesmos filtros, e nenhum é obrigatório
PARAMETROS = {
    "type": "object",
    "properties": {
        "categoria": {
            "type": "string",
            "enum": ["Acessórios", "Casa Inteligente", "Eletrônicos", "Móveis", "Utilidades"],
            "description": "Use só se a pergunta citar uma categoria.",
        },
        "data_inicio": {
            "type": "string",
            "description": "Primeiro dia do período, no formato AAAA-MM-DD.",
        },
        "data_fim": {
            "type": "string",
            "description": "Último dia do período, no formato AAAA-MM-DD.",
        },
    },
}


def criar_ferramenta(nome, descricao):
    # Este é o formato que a API do OpenRouter pede
    return {
        "type": "function",
        "function": {
            "name": nome,
            "description": descricao,
            "parameters": PARAMETROS,
        },
    }


FERRAMENTAS = [
    criar_ferramenta("receita_total", "Receita (faturamento) total. Responde quanto foi vendido."),
    criar_ferramenta("total_pedidos", "Quantidade de pedidos concluídos."),
    criar_ferramenta("ticket_medio", "Valor médio por PEDIDO. Não é a média por cliente."),
    criar_ferramenta("clientes_unicos", "Quantidade de clientes diferentes que compraram."),
    criar_ferramenta("taxa_cancelamento", "Percentual de pedidos cancelados."),
    criar_ferramenta("receita_por_mes", "Receita de cada mês. Mês que não aparece não teve venda."),
    criar_ferramenta("receita_media_por_cliente", "Quanto cada CLIENTE gastou em média. Não é o ticket médio."),
    criar_ferramenta("top_cidades", "As cinco cidades com maior receita, em ordem."),
]


def executar_ferramenta(df, nome, argumentos):
    # "argumentos" é um dicionário. O .get devolve None se o filtro não veio
    df = metricas.filtrar(
        df,
        argumentos.get("categoria"),
        argumentos.get("data_inicio"),
        argumentos.get("data_fim"),
    )

    if len(df) == 0:
        resultado = "Nenhum pedido encontrado com esses filtros."
    elif nome == "receita_total":
        resultado = formatar_moeda(metricas.receita_total(df))
    elif nome == "total_pedidos":
        resultado = metricas.total_pedidos(df)
    elif nome == "ticket_medio":
        resultado = formatar_moeda(metricas.ticket_medio(df))
    elif nome == "clientes_unicos":
        resultado = metricas.clientes_unicos(df)
    elif nome == "taxa_cancelamento":
        resultado = formatar_percentual(metricas.taxa_cancelamento(df))
    elif nome == "receita_por_mes":
        resultado = formatar_tabela(metricas.receita_por_mes(df))
    elif nome == "receita_media_por_cliente":
        resultado = formatar_moeda(metricas.receita_media_por_cliente(df))
    elif nome == "top_cidades":
        resultado = formatar_tabela(metricas.top_cidades(df))
    else:
        resultado = "Essa ferramenta não existe."

    # A API só aceita texto, então o resultado vira um texto em JSON
    return json.dumps({"resultado": resultado}, ensure_ascii=False)
