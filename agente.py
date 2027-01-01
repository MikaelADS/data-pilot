# Etapa 4: conversar com o modelo de IA pelo OpenRouter.
#
# 1. Envio a pergunta e a lista de ferramentas.
# 2. O modelo responde qual ferramenta quer usar.
# 3. O Python executa a ferramenta e devolve o resultado.
# 4. O modelo explica o resultado em português.
# 5. O Python confere se os números da resposta vieram das ferramentas.

import json
import os

import requests

from ferramentas import FERRAMENTAS, executar_ferramenta

URL = "https://openrouter.ai/api/v1/chat/completions"

INSTRUCOES = """
Você é o Data Pilot, um analista de vendas. Responda em português, de forma curta.
Chame uma ferramenta em toda pergunta sobre os dados. Nunca calcule nem invente valores.
Se a pergunta não citar categoria ou período, use todos os dados, sem perguntar.
Copie os valores exatamente como a ferramenta devolver.
Se nenhuma ferramenta responder à pergunta, diga que você não tem esse dado.
Os pedidos são de 2025. Se a pergunta citar um mês sem ano, use 2025.
"""


def chamar_modelo(mensagens):
    chave = os.getenv("OPENROUTER_API_KEY")
    modelo = os.getenv("OPENROUTER_MODEL", "openrouter/free")

    if not chave:
        raise RuntimeError("Coloque a sua OPENROUTER_API_KEY no arquivo .env.")

    resposta = requests.post(
        URL,
        headers={"Authorization": "Bearer " + chave},
        json={"model": modelo, "messages": mensagens, "tools": FERRAMENTAS},
        timeout=90,
    )
    dados = resposta.json()

    # Quando dá certo, a resposta vem dentro de "choices"
    if "choices" not in dados:
        raise RuntimeError(f"O OpenRouter devolveu um erro (código {resposta.status_code}). Tente de novo.")

    return dados["choices"][0]["message"]


CORRECAO = """
Sua resposta tem números que não vieram de uma ferramenta nesta pergunta.
Chame a ferramenta certa e responda de novo com o valor que ela devolver.
Se nenhuma ferramenta servir, diga que você não tem esse dado, sem usar números.
"""


def numeros_conferem(texto, ferramentas_usadas):
    # Sem ferramenta, a resposta não pode ter nenhum número
    if len(ferramentas_usadas) == 0:
        for letra in texto:
            if letra.isdigit():
                return False
        return True

    # Junta "R$ 10,00" em "R$10,00", para o valor virar uma palavra só
    texto = " ".join(texto.split())
    texto = texto.replace("R$ ", "R$").replace(" %", "%")

    # Com ferramenta, todo valor em R$ ou % precisa estar no resultado dela
    resultados = " ".join(ferramentas_usadas)
    for palavra in texto.split():
        if "R$" in palavra or "%" in palavra:
            # Deixa só o número: "**R$10,00**." vira "10,00"
            valor = palavra.replace("R$", "").replace("%", "")
            valor = valor.strip("*.,;:()|")
            if valor not in resultados:
                return False
    return True


def perguntar(df, conversa):
    mensagens = [{"role": "system", "content": INSTRUCOES}] + conversa
    ferramentas_usadas = []

    # No máximo 5 voltas, para o modelo não ficar pedindo ferramentas sem parar
    for volta in range(5):
        mensagem = chamar_modelo(mensagens)

        # Se o modelo não pediu ferramenta, este texto é a resposta
        if not mensagem.get("tool_calls"):
            texto = mensagem.get("content") or ""
            if texto and numeros_conferem(texto, ferramentas_usadas):
                return texto, ferramentas_usadas

            # Resposta vazia ou com número inventado: peço para refazer
            mensagens.append({"role": "assistant", "content": texto})
            mensagens.append({"role": "user", "content": CORRECAO})
            continue

        # O pedido do modelo também precisa entrar na conversa
        mensagens.append(mensagem)

        for pedido in mensagem["tool_calls"]:
            nome = pedido["function"]["name"]
            argumentos = json.loads(pedido["function"]["arguments"] or "{}")

            resultado = executar_ferramenta(df, nome, argumentos)
            ferramentas_usadas.append(f"{nome} {argumentos} -> {resultado}")

            mensagens.append({
                "role": "tool",
                "tool_call_id": pedido["id"],
                "content": resultado,
            })

    raise RuntimeError("O modelo não deu uma resposta confiável. Tente de novo.")
