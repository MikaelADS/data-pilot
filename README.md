# Data Pilot

Painel de vendas em Python que também conversa: você pergunta em português e um agente de IA responde com as métricas que o código calculou.

A regra do projeto é **o Python calcula, a IA só explica**. O modelo escolhe qual função chamar e recebe o resultado pronto. O app mostra, abaixo da resposta, qual função foi usada e o que ela devolveu.

Nos testes, o modelo gratuito chegou a inventar um valor sem chamar nenhuma função, mesmo instruído a não fazer isso. Por isso o Python também confere a resposta (`numeros_conferem`, em `agente.py`): sem função chamada, nenhum número é aceito; com função chamada, todo valor em R$ ou % precisa estar no resultado dela. Se não estiver, o modelo tem que refazer. Outros números, como quantidades, não passam por essa segunda conferência, então vale comparar com a função mostrada no app.

## O que o app faz

- **Painel:** receita total, pedidos concluídos, ticket médio, clientes únicos, receita média por cliente, taxa de cancelamento, receita por mês e as cinco cidades que mais vendem, com filtro por categoria.
- **Converse com os dados:** chat em que o modelo decide qual função responde à pergunta.

## Prints

Painel de vendas:

![Painel de vendas](prints/painel.jpg)

Conversa respondida, com a função usada e o valor igual ao do painel:

![Conversa com os dados](prints/conversa.jpg)

## Os dados

`data/sales.csv` tem 30 pedidos com datas de 2025. As linhas foram transcritas da tela da aula por um participante do bootcamp e compartilhadas no chat da turma, porque o arquivo original não foi localizado. Por isso, **a base pode ser só um trecho do arquivo usado nas aulas**, e os números podem ser diferentes dos mostrados lá. Para usar o arquivo completo, basta substituir `data/sales.csv`: o app refaz a limpeza e os cálculos. Se o arquivo novo tiver outras categorias, inclua-as também na lista `PARAMETROS`, em `ferramentas.py`.

A limpeza (`preparar_dados.py`):

- remove espaços sobrando nos nomes das colunas e nos valores;
- padroniza o status (`CONCLUIDO`, ` concluido` e `Concluido` viram `concluido`);
- converte as datas;
- remove linhas duplicadas;
- cria a coluna `receita` (quantidade × preço unitário);
- salva `data/sales_clean.csv` com `;` como separador e vírgula como decimal.

O pedido `PED-0017` veio com a data `data-invalida`. Ele foi mantido com a data vazia: está cancelado, então não entra na receita, mas conta na taxa de cancelamento. Em perguntas com período de datas, ele fica de fora.

## Como rodar

Abra o terminal dentro da pasta do projeto e rode:

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Linux/macOS: cp .env.example .env
streamlit run app.py
```

Para usar o chat, crie uma chave em [openrouter.ai/keys](https://openrouter.ai/keys) e coloque em `OPENROUTER_API_KEY`, no `.env`. O painel funciona sem chave. O modelo gratuito tem limite de uso, então uma resposta pode falhar às vezes. Se trocar de modelo, confira se ele aceita chamada de ferramentas.

Testes: `python -m pytest`

## Ferramentas que o modelo pode chamar

| Ferramenta | Responde |
|---|---|
| `receita_total` | Quanto foi vendido |
| `total_pedidos` | Quantos pedidos foram concluídos |
| `ticket_medio` | Valor médio por pedido |
| `clientes_unicos` | Quantos clientes compraram |
| `taxa_cancelamento` | Percentual de pedidos cancelados |
| `receita_por_mes` | Evolução mensal da receita |
| `receita_media_por_cliente` | Quanto cada cliente gastou em média |
| `top_cidades` | As cinco cidades com maior receita |

Todas aceitam `categoria`, `data_inicio` e `data_fim`, opcionais. Todas consideram só pedidos concluídos, menos a taxa de cancelamento, que é calculada sobre todos os pedidos.

## Melhorias escolhidas

- **Métrica nova:** receita média por cliente.
- **Gráfico novo:** as cinco cidades que mais vendem.
- **Perguntas por período:** por exemplo, "Qual foi a receita de Móveis em outubro?".

## Estrutura

| Arquivo | Papel |
|---|---|
| `preparar_dados.py` | Limpa o CSV |
| `metricas.py` | Uma função por pergunta de negócio |
| `ferramentas.py` | Descreve e executa as funções para o modelo |
| `agente.py` | Conversa com o OpenRouter |
| `app.py` | Painel e chat no Streamlit |
| `requirements.txt` | Bibliotecas usadas |
| `.env.example` | Modelo do arquivo de configuração |
| `test_metricas.py` | Testes das métricas e da conferência dos números |
| `data/` | Planilha original e planilha limpa |
| `prints/` | Imagens do app |
