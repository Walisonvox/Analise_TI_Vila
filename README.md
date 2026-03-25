# 📊 Análise de Satisfação — Setor de TI

## Arquivos
- `app.py` — Aplicação Streamlit completa
- `Geral_TI.csv` — Dados da pesquisa
- `requirements.txt` — Dependências Python

## Como executar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Como publicar na web (Streamlit Community Cloud) — GRATUITO

1. Suba os arquivos para um repositório GitHub (app.py + Geral_TI.csv + requirements.txt)
2. Acesse https://share.streamlit.io
3. Clique em "New app"
4. Selecione seu repositório e o arquivo `app.py`
5. Clique em "Deploy!" — em ~2 minutos o link estará disponível para compartilhar com a gestão

## Páginas da Aplicação
- 📊 Visão Geral — KPIs principais, NPS, distribuição por unidade
- 📈 NPS & Satisfação — Gauge, funil, barras de satisfação por dimensão
- 🏢 Análise por Setor — Ranking, heatmap, dados por setor
- 🖥️ Problemas & Suporte — Falhas, lentidão, avaliação do suporte
- 🔮 Análise Preditiva — Correlações, quadrante de risco, projeções
- 📝 Relatório Completo — Análise Descritiva, Diagnóstica, Preditiva e Prescritiva + KPIs
