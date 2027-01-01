# Etapa 1: ler o CSV bruto, limpar e salvar o arquivo limpo.

import pandas as pd


def limpar_dados(df):
    # Tira os espaços sobrando nos nomes das colunas e nos valores
    df.columns = df.columns.str.strip()
    for coluna in df.columns:
        df[coluna] = df[coluna].str.strip()

    # Os números foram lidos como texto, então aqui viram número
    df["quantidade"] = pd.to_numeric(df["quantidade"])
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"])

    # errors="coerce": se a data for inválida, fica vazia em vez de dar erro
    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")

    # CONCLUIDO, Concluido e concluído viram todos "concluido"
    df["status"] = df["status"].str.lower()
    df["status"] = df["status"].str.replace("í", "i")

    # Remove linhas repetidas (depois de padronizar, para achar todas)
    df = df.drop_duplicates()

    # Cria a coluna de receita
    df["receita"] = df["quantidade"] * df["preco_unitario"]

    return df


def carregar_dados():
    # dtype=str lê tudo como texto, para a limpeza tratar cada coluna
    df = pd.read_csv("data/sales.csv", dtype=str)
    df = limpar_dados(df)

    # Salva com ; e vírgula decimal, que é o padrão do Excel em português
    df.to_csv("data/sales_clean.csv", sep=";", decimal=",", index=False)

    # Lê o arquivo limpo do mesmo jeito que foi salvo
    df = pd.read_csv("data/sales_clean.csv", sep=";", decimal=",", parse_dates=["data"])
    return df


# Este trecho só roda com: python preparar_dados.py
if __name__ == "__main__":
    dados = carregar_dados()
    print(dados.head())
    print("Total de linhas:", len(dados))
    print("Datas inválidas:", dados["data"].isna().sum())
    print("Status encontrados:", dados["status"].unique())
