# Testes das métricas com uma base pequena, que dá para conferir de cabeça.
# Para rodar: python -m pytest

import pandas as pd

import metricas
from agente import numeros_conferem

vendas = pd.DataFrame({
    "pedido_id": ["P1", "P2", "P3", "P4"],
    "cliente_id": ["C1", "C1", "C2", "C3"],
    "receita": [100, 200, 60, 999],
    "status": ["concluido", "concluido", "concluido", "cancelado"],
})


def test_receita_total():
    # 100 + 200 + 60 (o cancelado não entra)
    assert metricas.receita_total(vendas) == 360


def test_ticket_medio():
    # 360 dividido por 3 pedidos
    assert metricas.ticket_medio(vendas) == 120


def test_receita_media_por_cliente():
    # 360 dividido por 2 clientes
    assert metricas.receita_media_por_cliente(vendas) == 180


def test_taxa_cancelamento():
    # 1 cancelado em 4 pedidos
    assert metricas.taxa_cancelamento(vendas) == 25


def test_numero_inventado_nao_passa():
    usadas = ['receita_total {} -> {"resultado": "R$ 360,00"}']
    assert numeros_conferem("A receita foi de R$ 360,00.", usadas) == True
    assert numeros_conferem("A receita foi de R$ 127,01.", usadas) == False
    # Sem chamar ferramenta, nenhum número é aceito
    assert numeros_conferem("Cada cliente gastou R$ 127,01.", []) == False
    assert numeros_conferem("Não tenho esse dado.", []) == True
