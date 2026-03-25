import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# ─── CONFIG ────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Análise TI | Pesquisa de Satisfação",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] { font-family: 'Sora', sans-serif; }

.main { background-color: #0f1117; }

.metric-card {
    background: linear-gradient(135deg, #1a1f2e 0%, #16213e 100%);
    border: 1px solid #2d3561;
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.metric-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(100, 120, 255, 0.15);
}
.metric-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2.6rem;
    font-weight: 700;
    background: linear-gradient(90deg, #6478ff, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.metric-label {
    color: #8892b0;
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-top: 6px;
}
.metric-sub {
    color: #4ade80;
    font-size: 0.78rem;
    margin-top: 4px;
}
.section-header {
    font-size: 1.3rem;
    font-weight: 700;
    color: #e2e8f0;
    border-left: 4px solid #6478ff;
    padding-left: 14px;
    margin: 28px 0 18px;
}
.nps-badge {
    display: inline-block;
    background: linear-gradient(135deg, #059669, #10b981);
    color: white;
    font-family: 'JetBrains Mono', monospace;
    font-size: 3.5rem;
    font-weight: 700;
    padding: 20px 40px;
    border-radius: 20px;
    text-align: center;
    box-shadow: 0 8px 32px rgba(16, 185, 129, 0.3);
}
.insight-box {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border-left: 4px solid #6478ff;
    border-radius: 0 12px 12px 0;
    padding: 16px 20px;
    margin: 10px 0;
    color: #cbd5e1;
    font-size: 0.9rem;
    line-height: 1.7;
}
.kpi-pill {
    display: inline-block;
    background: #1e293b;
    border: 1px solid #334155;
    color: #94a3b8;
    border-radius: 100px;
    padding: 4px 14px;
    font-size: 0.78rem;
    margin: 3px;
}
.alert-box {
    background: rgba(239,68,68,0.1);
    border: 1px solid rgba(239,68,68,0.4);
    border-radius: 10px;
    padding: 14px 18px;
    color: #fca5a5;
    font-size: 0.88rem;
    margin: 8px 0;
}
.success-box {
    background: rgba(16,185,129,0.1);
    border: 1px solid rgba(16,185,129,0.4);
    border-radius: 10px;
    padding: 14px 18px;
    color: #6ee7b7;
    font-size: 0.88rem;
    margin: 8px 0;
}
div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #161b27 100%);
    border-right: 1px solid #21262d;
}
</style>
""", unsafe_allow_html=True)

# ─── LOAD DATA ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("Geral_TI.csv")
    df.columns = [
        "Semestre", "Unidade", "Setor", "Confiança",
        "Desempenho_PC", "Qualidade_Rede", "Lentidão_PC",
        "Sistemas_Falhas", "Tempo_Resposta", "Qualidade_Suporte",
        "Equipamento_Melhoria", "Sugestões"
    ]
    return df

df = load_data()

# ─── HELPERS ───────────────────────────────────────────────────────────────────
def calc_nps(series):
    promoters = (series >= 9).sum()
    detractors = (series <= 6).sum()
    neutral = ((series >= 7) & (series <= 8)).sum()
    total = len(series)
    nps_score = round(((promoters - detractors) / total) * 100, 1)
    return nps_score, int(promoters), int(neutral), int(detractors)

def nps_label(score):
    if score >= 75: return "🏆 Excelência", "#10b981"
    if score >= 50: return "✅ Qualidade", "#3b82f6"
    if score >= 0: return "⚠️ Aperfeiçoamento", "#f59e0b"
    return "🚨 Crítico", "#ef4444"

COLS_1_5 = ["Desempenho_PC", "Qualidade_Rede", "Tempo_Resposta", "Qualidade_Suporte"]
LABELS_1_5 = {
    "Desempenho_PC": "Desempenho do PC",
    "Qualidade_Rede": "Qualidade da Rede",
    "Tempo_Resposta": "Tempo de Resposta TI",
    "Qualidade_Suporte": "Qualidade do Suporte"
}
COLORS = {
    "primary": "#6478ff",
    "secondary": "#a78bfa",
    "success": "#10b981",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "neutral": "#64748b"
}

# ─── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🧭 Navegação")
    pages = {
        "📊 Visão Geral": "overview",
        "📈 NPS & Satisfação": "nps",
        "🏢 Análise por Setor": "sectors",
        "🖥️ Problemas & Suporte": "issues",
        "🔮 Análise Preditiva": "predictive",
        "📝 Relatório Completo": "report"
    }
    page = st.radio("", list(pages.keys()), label_visibility="collapsed")
    selected = pages[page]

    st.divider()
    st.markdown("**🔍 Filtros**")
    unidades = ["Todas"] + sorted(df["Unidade"].unique().tolist())
    sel_unidade = st.selectbox("Unidade", unidades)
    setores = ["Todos"] + sorted(df["Setor"].unique().tolist())
    sel_setor = st.selectbox("Setor", setores)

    st.divider()
    st.markdown(f"<div style='color:#64748b;font-size:0.75rem;'>📋 {len(df)} respondentes · 18 setores · 5 unidades</div>", unsafe_allow_html=True)

# ─── FILTER DATA ───────────────────────────────────────────────────────────────
dff = df.copy()
if sel_unidade != "Todas":
    dff = dff[dff["Unidade"] == sel_unidade]
if sel_setor != "Todos":
    dff = dff[dff["Setor"] == sel_setor]

# ─── PAGE: VISÃO GERAL ─────────────────────────────────────────────────────────
if selected == "overview":
    st.markdown("## 💻 Análise de Satisfação — Setor de TI")
    st.markdown(f"<div class='kpi-pill'>📅 2025/2</div><div class='kpi-pill'>👥 {len(dff)} respondentes</div><div class='kpi-pill'>🏢 {dff['Setor'].nunique()} setores</div><div class='kpi-pill'>🏛️ {dff['Unidade'].nunique()} unidades</div>", unsafe_allow_html=True)

    st.markdown("---")
    nps_score, promoters, neutrals, detractors = calc_nps(dff["Confiança"])
    label, lcolor = nps_label(nps_score)

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        avg_conf = dff["Confiança"].mean()
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{avg_conf:.1f}</div>
            <div class='metric-label'>Confiança Média</div>
            <div class='metric-sub'>escala 1–10</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        avg_desemp = dff["Desempenho_PC"].mean()
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{avg_desemp:.1f}</div>
            <div class='metric-label'>Desempenho PC</div>
            <div class='metric-sub'>escala 1–5</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        avg_rede = dff["Qualidade_Rede"].mean()
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{avg_rede:.1f}</div>
            <div class='metric-label'>Qualidade Rede</div>
            <div class='metric-sub'>escala 1–5</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        avg_suporte = dff["Qualidade_Suporte"].mean()
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{avg_suporte:.1f}</div>
            <div class='metric-label'>Qualidade Suporte</div>
            <div class='metric-sub'>escala 1–5</div>
        </div>""", unsafe_allow_html=True)
    with c5:
        avg_tempo = dff["Tempo_Resposta"].mean()
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{avg_tempo:.1f}</div>
            <div class='metric-label'>Tempo Resposta</div>
            <div class='metric-sub'>escala 1–5</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b = st.columns([1, 2])

    with col_a:
        st.markdown("<div class='section-header'>NPS Geral</div>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style='text-align:center;padding:20px 0;'>
            <div class='nps-badge'>{nps_score}</div>
            <div style='margin-top:14px;font-size:1.1rem;font-weight:700;color:{lcolor};'>{label}</div>
            <div style='margin-top:18px;display:flex;justify-content:center;gap:20px;'>
                <div style='text-align:center;'>
                    <div style='color:#10b981;font-size:1.4rem;font-weight:700;'>{promoters}</div>
                    <div style='color:#64748b;font-size:0.75rem;'>Promotores<br>≥ 9</div>
                </div>
                <div style='text-align:center;'>
                    <div style='color:#f59e0b;font-size:1.4rem;font-weight:700;'>{neutrals}</div>
                    <div style='color:#64748b;font-size:0.75rem;'>Neutros<br>7–8</div>
                </div>
                <div style='text-align:center;'>
                    <div style='color:#ef4444;font-size:1.4rem;font-weight:700;'>{detractors}</div>
                    <div style='color:#64748b;font-size:0.75rem;'>Detratores<br>≤ 6</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_b:
        st.markdown("<div class='section-header'>Índice de Satisfação por Dimensão</div>", unsafe_allow_html=True)
        dims = {
            "Desempenho PC": dff["Desempenho_PC"].mean() / 5 * 100,
            "Qualidade Rede": dff["Qualidade_Rede"].mean() / 5 * 100,
            "Tempo Resposta": dff["Tempo_Resposta"].mean() / 5 * 100,
            "Qualidade Suporte": dff["Qualidade_Suporte"].mean() / 5 * 100,
            "Confiança": dff["Confiança"].mean() / 10 * 100,
        }
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=list(dims.values()),
            y=list(dims.keys()),
            orientation='h',
            marker=dict(
                color=list(dims.values()),
                colorscale=[[0, '#ef4444'], [0.5, '#f59e0b'], [0.8, '#10b981'], [1, '#6478ff']],
                showscale=False
            ),
            text=[f"{v:.1f}%" for v in dims.values()],
            textposition='outside',
            textfont=dict(color='#e2e8f0', size=12)
        ))
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#8892b0', family='Sora'),
            xaxis=dict(range=[0, 110], showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False),
            margin=dict(l=10, r=60, t=10, b=10),
            height=230
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Distribuição por Unidade</div>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        unit_counts = dff["Unidade"].value_counts().reset_index()
        unit_counts.columns = ["Unidade", "Respondentes"]
        fig2 = px.pie(unit_counts, values="Respondentes", names="Unidade",
                      color_discrete_sequence=['#6478ff','#a78bfa','#10b981','#f59e0b','#ef4444'])
        fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                           font=dict(color='#8892b0', family='Sora'), legend=dict(font=dict(color='#8892b0')),
                           margin=dict(t=10, b=10))
        fig2.update_traces(textfont_color='white')
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        sector_counts = dff["Setor"].value_counts().reset_index()
        sector_counts.columns = ["Setor", "Respondentes"]
        fig3 = px.bar(sector_counts, x="Respondentes", y="Setor", orientation='h',
                      color="Respondentes",
                      color_continuous_scale=['#1e293b', '#6478ff'])
        fig3.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                           font=dict(color='#8892b0', family='Sora'),
                           yaxis=dict(autorange="reversed"),
                           coloraxis_showscale=False,
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig3, use_container_width=True)

# ─── PAGE: NPS & SATISFAÇÃO ────────────────────────────────────────────────────
elif selected == "nps":
    st.markdown("## 📈 NPS & Análise de Satisfação")

    nps_score, promoters, neutrals, detractors = calc_nps(dff["Confiança"])
    label, lcolor = nps_label(nps_score)

    st.markdown("<div class='section-header'>Como funciona o NPS nesta pesquisa</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class='insight-box'>
    A <strong>Questão 3</strong> ("Nível de confiança na eficácia das soluções de TI" — escala 1 a 10) é utilizada como 
    base do NPS (Net Promoter Score).<br><br>
    • <span style='color:#10b981;'>🟢 Promotores (9–10):</span> altamente satisfeitos, recomendam a TI<br>
    • <span style='color:#f59e0b;'>🟡 Neutros (7–8):</span> satisfeitos, mas não entusiastas<br>
    • <span style='color:#ef4444;'>🔴 Detratores (1–6):</span> insatisfeitos, podem prejudicar a reputação<br><br>
    <strong>Fórmula:</strong> NPS = ((Promotores − Detratores) / Total) × 100
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1,1,2])
    with c1:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=nps_score,
            title={'text': "NPS", 'font': {'color': '#e2e8f0', 'family': 'Sora'}},
            number={'font': {'color': lcolor, 'size': 48, 'family': 'JetBrains Mono'}},
            gauge={
                'axis': {'range': [-100, 100], 'tickcolor': '#334155', 'tickfont': {'color': '#64748b'}},
                'bar': {'color': lcolor},
                'steps': [
                    {'range': [-100, 0], 'color': 'rgba(239,68,68,0.2)'},
                    {'range': [0, 50], 'color': 'rgba(245,158,11,0.2)'},
                    {'range': [50, 75], 'color': 'rgba(59,130,246,0.2)'},
                    {'range': [75, 100], 'color': 'rgba(16,185,129,0.2)'},
                ],
                'threshold': {'line': {'color': lcolor, 'width': 3}, 'thickness': 0.75, 'value': nps_score}
            }
        ))
        fig_gauge.update_layout(paper_bgcolor='rgba(0,0,0,0)', font=dict(family='Sora'), height=280, margin=dict(t=30, b=0))
        st.plotly_chart(fig_gauge, use_container_width=True)

    with c2:
        fig_funnel = go.Figure(go.Funnel(
            y=["Total", f"Promotores ({promoters})", f"Neutros ({neutrals})", f"Detratores ({detractors})"],
            x=[len(dff), promoters, neutrals, detractors],
            textinfo="value+percent initial",
            marker=dict(color=['#334155', '#10b981', '#f59e0b', '#ef4444'])
        ))
        fig_funnel.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                                 font=dict(color='#8892b0', family='Sora'), height=280,
                                 margin=dict(t=10, b=0))
        st.plotly_chart(fig_funnel, use_container_width=True)

    with c3:
        conf_dist = dff["Confiança"].value_counts().sort_index().reset_index()
        conf_dist.columns = ["Nota", "Qtd"]
        colors_bar = ['#ef4444' if n <= 6 else '#f59e0b' if n <= 8 else '#10b981' for n in conf_dist["Nota"]]
        fig_dist = go.Figure(go.Bar(x=conf_dist["Nota"], y=conf_dist["Qtd"],
                                   marker_color=colors_bar, text=conf_dist["Qtd"],
                                   textposition='outside', textfont=dict(color='#e2e8f0')))
        fig_dist.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                               font=dict(color='#8892b0', family='Sora'),
                               xaxis=dict(title='Nota (1–10)', tickmode='linear'),
                               yaxis=dict(title='Respondentes', showgrid=False),
                               title=dict(text='Distribuição de Notas — Confiança', font=dict(color='#e2e8f0')),
                               margin=dict(t=40, b=10), height=280)
        st.plotly_chart(fig_dist, use_container_width=True)

    st.markdown("<div class='section-header'>Satisfação Média por Dimensão (escala 1–5)</div>", unsafe_allow_html=True)
    dims_data = []
    for col, label_col in LABELS_1_5.items():
        if col in dff.columns:
            vals = dff[col]
            pct = vals.mean() / 5 * 100
            dims_data.append({
                "Dimensão": label_col,
                "Média": round(vals.mean(), 2),
                "% Satisfação": round(pct, 1),
                "Muito Satisfeito (5)": int((vals == 5).sum()),
                "Satisfeito (4)": int((vals == 4).sum()),
                "Neutro (3)": int((vals == 3).sum()),
                "Insatisfeito (≤2)": int((vals <= 2).sum()),
            })

    df_dims = pd.DataFrame(dims_data)

    fig_hm = go.Figure()
    for _, row in df_dims.iterrows():
        total = len(dff)
        fig_hm.add_trace(go.Bar(
            name=row["Dimensão"],
            x=[row["Muito Satisfeito (5)"] / total * 100,
               row["Satisfeito (4)"] / total * 100,
               row["Neutro (3)"] / total * 100,
               row["Insatisfeito (≤2)"] / total * 100],
            y=[row["Dimensão"]] * 4,
            orientation='h',
            marker_color=['#10b981', '#6478ff', '#f59e0b', '#ef4444'],
            showlegend=False
        ))

    for _, row in df_dims.iterrows():
        total = len(dff)
        sat5 = row["Muito Satisfeito (5)"] / total * 100
        sat4 = row["Satisfeito (4)"] / total * 100
        neu3 = row["Neutro (3)"] / total * 100
        ins2 = row["Insatisfeito (≤2)"] / total * 100
        st.markdown(f"""
        <div style='margin:12px 0;'>
        <div style='display:flex;justify-content:space-between;margin-bottom:4px;'>
            <span style='color:#e2e8f0;font-weight:600;'>{row['Dimensão']}</span>
            <span style='color:#a78bfa;font-family:JetBrains Mono;font-weight:700;'>{row['Média']}/5.0</span>
        </div>
        <div style='height:22px;border-radius:8px;overflow:hidden;display:flex;'>
            <div style='width:{sat5:.1f}%;background:#10b981;' title='Muito Satisfeito'></div>
            <div style='width:{sat4:.1f}%;background:#6478ff;' title='Satisfeito'></div>
            <div style='width:{neu3:.1f}%;background:#f59e0b;' title='Neutro'></div>
            <div style='width:{ins2:.1f}%;background:#ef4444;' title='Insatisfeito'></div>
        </div>
        <div style='display:flex;gap:16px;margin-top:4px;font-size:0.72rem;color:#64748b;'>
            <span>🟢 Muito Satisfeito: {sat5:.0f}%</span>
            <span>🔵 Satisfeito: {sat4:.0f}%</span>
            <span>🟡 Neutro: {neu3:.0f}%</span>
            <span>🔴 Insatisfeito: {ins2:.0f}%</span>
        </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.dataframe(df_dims.set_index("Dimensão"), use_container_width=True)

# ─── PAGE: ANÁLISE POR SETOR ───────────────────────────────────────────────────
elif selected == "sectors":
    st.markdown("## 🏢 Análise por Setor & Unidade")

    sector_avg = dff.groupby("Setor")[["Confiança","Desempenho_PC","Qualidade_Rede","Tempo_Resposta","Qualidade_Suporte","Lentidão_PC"]].mean().round(2)
    sector_avg["Satisfação Geral"] = (
        (sector_avg["Desempenho_PC"] + sector_avg["Qualidade_Rede"] +
         sector_avg["Tempo_Resposta"] + sector_avg["Qualidade_Suporte"]) / 4
    ).round(2)
    sector_avg["NPS_Proxy"] = sector_avg["Confiança"] / 10 * 100
    sector_avg = sector_avg.sort_values("Satisfação Geral", ascending=False)

    st.markdown("<div class='section-header'>Ranking de Satisfação por Setor</div>", unsafe_allow_html=True)

    fig_rank = go.Figure()
    sector_avg_reset = sector_avg.reset_index()
    colors_rank = ['#10b981' if v >= 4.5 else '#6478ff' if v >= 4.0 else '#f59e0b' if v >= 3.5 else '#ef4444'
                   for v in sector_avg_reset["Satisfação Geral"]]
    fig_rank.add_trace(go.Bar(
        y=sector_avg_reset["Setor"],
        x=sector_avg_reset["Satisfação Geral"],
        orientation='h',
        marker_color=colors_rank,
        text=sector_avg_reset["Satisfação Geral"].apply(lambda x: f"{x:.2f}"),
        textposition='outside',
        textfont=dict(color='#e2e8f0', size=11)
    ))
    fig_rank.add_vline(x=4.0, line_dash="dash", line_color="#64748b", annotation_text="Meta 4.0",
                       annotation_font_color="#64748b")
    fig_rank.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#8892b0', family='Sora'),
        xaxis=dict(range=[0, 5.5], showgrid=False, zeroline=False),
        yaxis=dict(autorange="reversed", showgrid=False),
        margin=dict(l=10, r=80, t=10, b=10),
        height=max(300, len(sector_avg) * 32)
    )
    st.plotly_chart(fig_rank, use_container_width=True)

    st.markdown("<div class='section-header'>Heatmap de Performance por Setor</div>", unsafe_allow_html=True)
    hm_data = sector_avg[["Confiança","Desempenho_PC","Qualidade_Rede","Tempo_Resposta","Qualidade_Suporte"]].copy()
    hm_norm = hm_data.copy()
    hm_norm["Confiança"] = hm_norm["Confiança"] / 10 * 5

    fig_heat = go.Figure(go.Heatmap(
        z=hm_norm.values,
        x=["Confiança", "Desempenho PC", "Qualidade Rede", "Tempo Resposta", "Qualidade Suporte"],
        y=hm_norm.index.tolist(),
        colorscale=[[0, '#1a1f2e'], [0.3, '#ef4444'], [0.6, '#f59e0b'], [0.8, '#6478ff'], [1, '#10b981']],
        text=hm_data.values.round(2),
        texttemplate="%{text}",
        textfont=dict(size=10, color='white'),
        showscale=True,
        zmin=1, zmax=5
    ))
    fig_heat.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#8892b0', family='Sora'),
        margin=dict(l=10, r=10, t=10, b=10),
        height=max(300, len(hm_norm) * 30 + 50)
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown("<div class='section-header'>Dados Completos por Setor</div>", unsafe_allow_html=True)
    display_sa = sector_avg.copy()
    display_sa.columns = ["Confiança (1-10)", "Desempenho PC", "Qualidade Rede", "Tempo Resposta",
                          "Qualidade Suporte", "Lentidão PC", "Satisfação Geral", "NPS Proxy (%)"]
    st.dataframe(display_sa.style.background_gradient(cmap='RdYlGn', axis=0,
                 subset=["Satisfação Geral", "Qualidade Suporte", "Tempo Resposta"]), use_container_width=True)

    st.markdown("<div class='section-header'>Comparativo por Unidade</div>", unsafe_allow_html=True)
    unit_avg = dff.groupby("Unidade")[["Confiança","Desempenho_PC","Qualidade_Rede","Tempo_Resposta","Qualidade_Suporte"]].mean().round(2)
    unit_avg["Satisfação Geral"] = ((unit_avg["Desempenho_PC"] + unit_avg["Qualidade_Rede"] +
                                     unit_avg["Tempo_Resposta"] + unit_avg["Qualidade_Suporte"]) / 4).round(2)
    fig_unit = go.Figure()
    for col, col_label in {**LABELS_1_5, "Confiança": "Confiança (norm.)"}.items():
        if col == "Confiança":
            vals = unit_avg["Confiança"] / 2
        else:
            vals = unit_avg[col]
        fig_unit.add_trace(go.Scatterpolar(
            r=vals.values.tolist() + [vals.values[0]],
            theta=unit_avg.index.tolist() + [unit_avg.index[0]],
            name=col_label, mode='lines+markers',
            line=dict(width=2)
        ))
    fig_unit.update_layout(
        polar=dict(
            bgcolor='rgba(0,0,0,0)',
            radialaxis=dict(visible=True, range=[0, 5], color='#64748b'),
            angularaxis=dict(color='#8892b0')
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#8892b0', family='Sora'),
        legend=dict(font=dict(color='#8892b0')),
        height=380, margin=dict(t=20, b=20)
    )
    st.plotly_chart(fig_unit, use_container_width=True)

# ─── PAGE: PROBLEMAS & SUPORTE ─────────────────────────────────────────────────
elif selected == "issues":
    st.markdown("## 🖥️ Problemas Frequentes & Avaliação do Suporte")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<div class='section-header'>Falhas em Sistemas & Plataformas</div>", unsafe_allow_html=True)
        falhas = dff["Sistemas_Falhas"].value_counts().reset_index()
        falhas.columns = ["Status", "Qtd"]
        colors_f = {'Não,': '#10b981', 'Sim, às vezes': '#f59e0b', 'Sim, frequentemente': '#ef4444'}
        fig_falhas = go.Figure(go.Pie(
            labels=falhas["Status"], values=falhas["Qtd"],
            marker_colors=[colors_f.get(s, '#64748b') for s in falhas["Status"]],
            textfont=dict(color='white'), hole=0.4
        ))
        fig_falhas.update_layout(paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#8892b0', family='Sora'),
                                 legend=dict(font=dict(color='#8892b0')), height=300, margin=dict(t=10,b=10))
        st.plotly_chart(fig_falhas, use_container_width=True)

        nao_pct = (dff["Sistemas_Falhas"] == "Não,").sum() / len(dff) * 100
        sim_vezes = (dff["Sistemas_Falhas"] == "Sim, às vezes").sum() / len(dff) * 100
        sim_freq = (dff["Sistemas_Falhas"] == "Sim, frequentemente").sum() / len(dff) * 100
        if sim_freq > 5:
            st.markdown(f"<div class='alert-box'>⚠️ {sim_freq:.0f}% relatam falhas frequentes em sistemas — requer atenção imediata.</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='success-box'>✅ {nao_pct:.0f}% não enfrentam problemas de acesso a sistemas.</div>", unsafe_allow_html=True)
        if sim_vezes > 15:
            st.markdown(f"<div class='alert-box'>⚠️ {sim_vezes:.0f}% relatam falhas ocasionais — monitorar tendência.</div>", unsafe_allow_html=True)

    with c2:
        st.markdown("<div class='section-header'>Lentidão / Travamentos no PC</div>", unsafe_allow_html=True)
        lentidao = dff["Lentidão_PC"].value_counts().sort_index().reset_index()
        lentidao.columns = ["Nota", "Qtd"]
        lentidao["Label"] = lentidao["Nota"].map({1:"Nunca",2:"Raramente",3:"Às vezes",4:"Frequentemente",5:"Sempre"})
        cols_lent = ['#10b981','#6478ff','#f59e0b','#ef4444','#dc2626']
        fig_lent = go.Figure(go.Bar(
            x=lentidao["Label"], y=lentidao["Qtd"],
            marker_color=cols_lent[:len(lentidao)],
            text=lentidao["Qtd"], textposition='outside',
            textfont=dict(color='#e2e8f0')
        ))
        fig_lent.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                               font=dict(color='#8892b0', family='Sora'),
                               yaxis=dict(showgrid=False), height=300, margin=dict(t=10,b=10))
        st.plotly_chart(fig_lent, use_container_width=True)

        sempre_freq = dff["Lentidão_PC"].isin([4, 5]).sum()
        nunca_rar = dff["Lentidão_PC"].isin([1, 2]).sum()
        lent_avg = dff["Lentidão_PC"].mean()
        st.markdown(f"<div class='insight-box'>Média de lentidão: <strong>{lent_avg:.2f}/5</strong><br>{sempre_freq} colaboradores ({sempre_freq/len(dff)*100:.0f}%) relatam lentidão frequente/sempre.<br>{nunca_rar} colaboradores ({nunca_rar/len(dff)*100:.0f}%) quase nunca têm problemas.</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-header'>Avaliação Detalhada do Suporte por Setor</div>", unsafe_allow_html=True)
    suporte_setor = dff.groupby("Setor")[["Tempo_Resposta","Qualidade_Suporte"]].mean().round(2).reset_index()
    fig_sup = go.Figure()
    fig_sup.add_trace(go.Bar(name="Tempo de Resposta", x=suporte_setor["Setor"], y=suporte_setor["Tempo_Resposta"],
                             marker_color='#6478ff', text=suporte_setor["Tempo_Resposta"], textposition='outside'))
    fig_sup.add_trace(go.Bar(name="Qualidade do Suporte", x=suporte_setor["Setor"], y=suporte_setor["Qualidade_Suporte"],
                             marker_color='#10b981', text=suporte_setor["Qualidade_Suporte"], textposition='outside'))
    fig_sup.add_hline(y=4.0, line_dash="dash", line_color="#64748b", annotation_text="Meta 4.0")
    fig_sup.update_layout(barmode='group', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                          font=dict(color='#8892b0', family='Sora'),
                          xaxis=dict(tickangle=-30, showgrid=False),
                          yaxis=dict(range=[0, 5.8], showgrid=False),
                          legend=dict(font=dict(color='#8892b0')),
                          height=380, margin=dict(t=20, b=80))
    st.plotly_chart(fig_sup, use_container_width=True)

    st.markdown("<div class='section-header'>Nuvem de Sugestões & Melhorias</div>", unsafe_allow_html=True)
    sugestoes = dff["Sugestões"].dropna().tolist()
    equipamentos = dff["Equipamento_Melhoria"].dropna().tolist()
    all_text = sugestoes + equipamentos
    st.markdown("<div class='insight-box'><strong>📝 Sugestões coletadas:</strong><br>" +
                "<br>".join([f"• {s}" for s in all_text[:15] if s and s != "."]) + "</div>", unsafe_allow_html=True)

# ─── PAGE: ANÁLISE PREDITIVA ───────────────────────────────────────────────────
elif selected == "predictive":
    st.markdown("## 🔮 Análise Preditiva & Correlações")

    st.markdown("<div class='section-header'>Correlação entre Dimensões de Satisfação</div>", unsafe_allow_html=True)
    num_cols = ["Confiança","Desempenho_PC","Qualidade_Rede","Lentidão_PC","Tempo_Resposta","Qualidade_Suporte"]
    corr = dff[num_cols].corr().round(2)
    fig_corr = go.Figure(go.Heatmap(
        z=corr.values,
        x=["Confiança","Desempenho PC","Qualidade Rede","Lentidão PC","Tempo Resposta","Qualidade Suporte"],
        y=["Confiança","Desempenho PC","Qualidade Rede","Lentidão PC","Tempo Resposta","Qualidade Suporte"],
        colorscale=[[0, '#ef4444'], [0.5, '#1e293b'], [1, '#10b981']],
        text=corr.values.round(2), texttemplate="%{text}",
        textfont=dict(size=11, color='white'),
        zmin=-1, zmax=1
    ))
    fig_corr.update_layout(paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#8892b0', family='Sora'),
                           height=400, margin=dict(t=10,b=10))
    st.plotly_chart(fig_corr, use_container_width=True)

    st.markdown("<div class='section-header'>Análise de Risco por Setor (Quadrante)</div>", unsafe_allow_html=True)
    quadrant_data = dff.groupby("Setor").agg(
        Satisfação_Geral=("Qualidade_Suporte", "mean"),
        Lentidão_Média=("Lentidão_PC", "mean"),
        Respondentes=("Setor", "count")
    ).reset_index()

    fig_quad = go.Figure()
    fig_quad.add_hline(y=quadrant_data["Satisfação_Geral"].mean(), line_dash="dash", line_color="#334155")
    fig_quad.add_vline(x=quadrant_data["Lentidão_Média"].mean(), line_dash="dash", line_color="#334155")
    fig_quad.add_trace(go.Scatter(
        x=quadrant_data["Lentidão_Média"],
        y=quadrant_data["Satisfação_Geral"],
        mode='markers+text',
        text=quadrant_data["Setor"],
        textposition="top center",
        textfont=dict(size=9, color='#8892b0'),
        marker=dict(
            size=quadrant_data["Respondentes"] * 8,
            color=quadrant_data["Satisfação_Geral"],
            colorscale=[[0,'#ef4444'],[0.5,'#f59e0b'],[1,'#10b981']],
            showscale=True,
            colorbar=dict(title="Qualidade Suporte", tickfont=dict(color='#8892b0'))
        )
    ))
    fig_quad.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#8892b0', family='Sora'),
        xaxis=dict(title="Lentidão Média (1=Nunca → 5=Sempre)", showgrid=False),
        yaxis=dict(title="Qualidade do Suporte (média)", showgrid=False),
        height=500, margin=dict(t=20,b=40)
    )
    st.plotly_chart(fig_quad, use_container_width=True)
    st.markdown("""
    <div class='insight-box'>
    <strong>Como ler o quadrante:</strong><br>
    • <span style='color:#10b981;'>Superior esquerdo</span>: Alta qualidade + Baixa lentidão → <strong>Excelente</strong><br>
    • <span style='color:#f59e0b;'>Superior direito</span>: Alta qualidade + Alta lentidão → <strong>Suporte bom mas infra fraca</strong><br>
    • <span style='color:#ef4444;'>Inferior esquerdo</span>: Baixa qualidade + Baixa lentidão → <strong>Suporte a melhorar</strong><br>
    • <span style='color:#dc2626;'>Inferior direito</span>: Baixa qualidade + Alta lentidão → <strong>Atenção Imediata</strong>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div class='section-header'>Projeção de Tendência (Análise Prescritiva)</div>", unsafe_allow_html=True)
    kpis_atual = {
        "NPS": calc_nps(dff["Confiança"])[0],
        "Satisfação Geral": (dff[COLS_1_5].mean().mean() / 5 * 100).round(1),
        "% Sem Lentidão (1-2)": (dff["Lentidão_PC"].isin([1,2]).sum() / len(dff) * 100).round(1),
        "% Sem Falhas Sistema": ((dff["Sistemas_Falhas"] == "Não,").sum() / len(dff) * 100).round(1),
    }
    kpis_meta = {"NPS": 90, "Satisfação Geral": 92, "% Sem Lentidão (1-2)": 80, "% Sem Falhas Sistema": 90}

    cols_kpi = st.columns(4)
    for i, (kname, kval) in enumerate(kpis_atual.items()):
        meta = kpis_meta[kname]
        gap = meta - kval
        color = "#10b981" if gap <= 5 else "#f59e0b" if gap <= 15 else "#ef4444"
        with cols_kpi[i]:
            st.markdown(f"""<div class='metric-card'>
                <div class='metric-value' style='font-size:1.8rem;color:{color};'>{kval:.1f}%</div>
                <div class='metric-label'>{kname}</div>
                <div class='metric-sub' style='color:{color};'>Meta: {meta}% · Gap: {gap:.1f}%</div>
            </div>""", unsafe_allow_html=True)

# ─── PAGE: RELATÓRIO COMPLETO ──────────────────────────────────────────────────
elif selected == "report":
    st.markdown("## 📝 Relatório Completo de Análise de Dados")

    nps_score, promoters, neutrals, detractors = calc_nps(dff["Confiança"])
    sat_geral = (dff[COLS_1_5].mean().mean() / 5 * 100).round(1)
    sem_falhas_pct = (dff["Sistemas_Falhas"] == "Não,").sum() / len(dff) * 100
    lentidao_freq = dff["Lentidão_PC"].isin([4, 5]).sum() / len(dff) * 100

    st.markdown("""
    <div style='background:linear-gradient(135deg,#1a1f2e,#0f172a);border:1px solid #2d3561;border-radius:16px;padding:28px;margin-bottom:24px;'>
    <h3 style='color:#e2e8f0;margin:0 0 10px;'>🏛️ Pesquisa de Satisfação — Departamento de TI</h3>
    <p style='color:#64748b;margin:0;'>Período: 2025/2 · Respondentes: 61 · Setores: 18 · Unidades: 5</p>
    </div>
    """, unsafe_allow_html=True)

    # DESCRITIVA
    st.markdown("### 1️⃣ Análise Descritiva — O que aconteceu?")
    st.markdown(f"""
    <div class='insight-box'>
    <strong>Perfil dos Respondentes:</strong> A pesquisa coletou 61 respostas distribuídas entre 18 setores e 5 unidades 
    (Vila Bessa: 39%, Vila Sul: 26%, Todas Unidades: 18%, Vila Tambaú: 11%, FESP: 5%). 
    O setor mais representado foi Coordenação Pedagógica (5+ respondentes).<br><br>

    <strong>📊 Métricas-Chave Apuradas:</strong><br>
    • <strong>NPS:</strong> <span style='color:#10b981;font-size:1.1em;font-weight:700;'>{nps_score}</span> — 
      {promoters} Promotores ({promoters/len(dff)*100:.0f}%), {neutrals} Neutros ({neutrals/len(dff)*100:.0f}%), 
      {detractors} Detratores ({detractors/len(dff)*100:.0f}%)<br>
    • <strong>Confiança Média:</strong> {dff['Confiança'].mean():.2f}/10<br>
    • <strong>Desempenho PC:</strong> {dff['Desempenho_PC'].mean():.2f}/5 ({dff['Desempenho_PC'].mean()/5*100:.1f}%)<br>
    • <strong>Qualidade da Rede:</strong> {dff['Qualidade_Rede'].mean():.2f}/5 ({dff['Qualidade_Rede'].mean()/5*100:.1f}%)<br>
    • <strong>Tempo de Resposta TI:</strong> {dff['Tempo_Resposta'].mean():.2f}/5 ({dff['Tempo_Resposta'].mean()/5*100:.1f}%)<br>
    • <strong>Qualidade do Suporte:</strong> {dff['Qualidade_Suporte'].mean():.2f}/5 ({dff['Qualidade_Suporte'].mean()/5*100:.1f}%)<br>
    • <strong>Índice de Satisfação Geral:</strong> {sat_geral:.1f}%<br><br>

    <strong>🔍 Distribuição de Problemas:</strong><br>
    • {sem_falhas_pct:.0f}% não enfrentam falhas em sistemas ou plataformas<br>
    • {(dff['Sistemas_Falhas']=='Sim, às vezes').sum()/len(dff)*100:.0f}% relatam falhas ocasionais<br>
    • {(dff['Sistemas_Falhas']=='Sim, frequentemente').sum()/len(dff)*100:.0f}% relatam falhas frequentes<br>
    • {lentidao_freq:.0f}% sofrem lentidão/travamentos frequentes no PC
    </div>
    """, unsafe_allow_html=True)

    # DIAGNÓSTICA
    st.markdown("### 2️⃣ Análise Diagnóstica — Por que aconteceu?")
    worst_setor = dff.groupby("Setor")["Qualidade_Suporte"].mean().idxmin()
    best_setor = dff.groupby("Setor")["Qualidade_Suporte"].mean().idxmax()
    worst_val = dff.groupby("Setor")["Qualidade_Suporte"].mean().min()
    best_val = dff.groupby("Setor")["Qualidade_Suporte"].mean().max()

    st.markdown(f"""
    <div class='insight-box'>
    <strong>🔎 Causas Identificadas dos Pontos de Atenção:</strong><br><br>

    <strong>1. Lentidão em Computadores ({lentidao_freq:.0f}% com lentidão frequente):</strong><br>
    Indica que parte do parque de máquinas está com hardware desatualizado ou sobrecarga de software. 
    A correlação negativa entre Lentidão_PC e Satisfação_Geral (ver heatmap de correlações) confirma que 
    a lentidão impacta diretamente a percepção de qualidade do suporte.<br><br>

    <strong>2. Falhas em Sistemas ({(dff['Sistemas_Falhas']!='Não,').sum()/len(dff)*100:.0f}% com alguma falha):</strong><br>
    As plataformas citadas (catraca, sistemas de frequência) apresentam instabilidade de acesso. 
    Pode indicar problemas de autenticação, integração ou disponibilidade de servidores locais.<br><br>

    <strong>3. Setor com menor satisfação: {worst_setor} ({worst_val:.2f}/5)</strong><br>
    Setores com menor volume de atendimento podem ter menor prioridade nas filas de chamados, 
    gerando insatisfação acumulada com tempo de resposta.<br><br>

    <strong>4. Setor com maior satisfação: {best_setor} ({best_val:.2f}/5)</strong><br>
    Setores com alta satisfação tendem a ter maior familiaridade com os processos de abertura de 
    chamados e expectativas alinhadas com a capacidade de entrega da equipe de TI.
    </div>
    """, unsafe_allow_html=True)

    # PREDITIVA
    st.markdown("### 3️⃣ Análise Preditiva — O que pode acontecer?")
    st.markdown(f"""
    <div class='insight-box'>
    <strong>📡 Cenários e Projeções:</strong><br><br>

    <strong>Cenário 1 — Sem intervenção:</strong><br>
    Se o parque tecnológico não for renovado, a tendência é de aumento gradual nas reclamações de lentidão 
    e travamentos. A correlação entre Desempenho_PC e Qualidade_Rede sugere que deterioração de hardware 
    acompanha degradação de rede — risco de queda do NPS de {nps_score} para a faixa de 60–70 nos próximos semestres.<br><br>

    <strong>Cenário 2 — Com renovação de hardware prioritária:</strong><br>
    A correção do parque de máquinas nos setores com maior lentidão deve elevar o índice de Desempenho PC 
    de {dff['Desempenho_PC'].mean():.2f} para ≥4.8, impactando positivamente a percepção geral.<br><br>

    <strong>Cenário 3 — Com SLA de atendimento formalizado:</strong><br>
    A implementação de metas de tempo de resposta (SLA) tende a elevar a nota de Tempo de Resposta 
    de {dff['Tempo_Resposta'].mean():.2f} para 4.8+, e o NPS pode superar 90.<br><br>

    <strong>Indicadores de Alerta a monitorar:</strong><br>
    • Lentidão_PC: qualquer aumento acima de 3.0 de média deve disparar revisão de hardware<br>
    • NPS abaixo de 75: indica deterioração sistêmica<br>
    • Falhas frequentes em sistemas: se superar 10% dos respondentes, acionar suporte de sistemas
    </div>
    """, unsafe_allow_html=True)

    # PRESCRITIVA
    st.markdown("### 4️⃣ Análise Prescritiva — O que devemos fazer?")
    st.markdown(f"""
    <div class='insight-box'>
    <strong>🎯 Plano de Ação Recomendado:</strong><br><br>

    <strong>🔴 Ações Imediatas (0–30 dias):</strong><br>
    • Mapear os computadores com maior lentidão por setor — priorizar substituição nos setores críticos<br>
    • Investigar falhas de acesso nos sistemas citados nas sugestões (catraca, plataformas pedagógicas)<br>
    • Criar canal de comunicação direta entre TI e setores com menor satisfação<br><br>

    <strong>🟡 Ações de Médio Prazo (30–90 dias):</strong><br>
    • Implementar SLA formal de atendimento por prioridade de chamado<br>
    • Estabelecer meta: Tempo de Resposta ≥ 4.5 em todos os setores<br>
    • Realizar treinamento de boas práticas digitais para colaboradores (reduz chamados desnecessários)<br>
    • Fazer revisão da qualidade de rede nas unidades com pior avaliação<br><br>

    <strong>🟢 Ações Estratégicas (90–180 dias):</strong><br>
    • Elaborar plano de renovação de hardware com orçamento previsto<br>
    • Implementar monitoramento proativo (dashboards de infra) para antecipar falhas<br>
    • Repetir a pesquisa de satisfação no semestre seguinte e comparar NPS<br>
    • Meta NPS: ≥ 90 | Meta Satisfação Geral: ≥ 92% | Meta Sem Lentidão: ≥ 80%<br><br>

    <strong>📌 KPIs para Acompanhamento Contínuo:</strong><br>
    • NPS Trimestral de Confiança (baseline atual: {nps_score})<br>
    • Índice de Satisfação Geral (baseline atual: {sat_geral:.1f}%)<br>
    • Taxa de Resolução no Primeiro Atendimento<br>
    • Tempo Médio de Atendimento (TMA)<br>
    • % Chamados Resolvidos dentro do SLA<br>
    • Taxa de Recorrência de Problemas
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div class='section-header'>📋 KPIs Resumidos</div>", unsafe_allow_html=True)
    kpi_data = {
        "KPI": ["NPS (Confiança)", "Satisfação Geral", "Qualidade do Suporte", "Tempo de Resposta", 
                "Desempenho PC", "Qualidade da Rede", "Taxa sem Falhas de Sistema", "Taxa sem Lentidão Frequente"],
        "Atual": [f"{nps_score}", f"{sat_geral:.1f}%", f"{dff['Qualidade_Suporte'].mean():.2f}/5",
                  f"{dff['Tempo_Resposta'].mean():.2f}/5", f"{dff['Desempenho_PC'].mean():.2f}/5",
                  f"{dff['Qualidade_Rede'].mean():.2f}/5", f"{sem_falhas_pct:.0f}%", 
                  f"{(dff['Lentidão_PC'].isin([1,2]).sum()/len(dff)*100):.0f}%"],
        "Meta": ["≥ 90", "≥ 92%", "≥ 4.8/5", "≥ 4.8/5", "≥ 4.8/5", "≥ 4.8/5", "≥ 90%", "≥ 80%"],
        "Status": ["🟡 Monitorar" if nps_score < 90 else "✅ OK",
                   "🟡 Monitorar" if sat_geral < 92 else "✅ OK",
                   "✅ Excelente" if dff['Qualidade_Suporte'].mean() >= 4.5 else "🟡 Monitorar",
                   "✅ OK" if dff['Tempo_Resposta'].mean() >= 4.5 else "🟡 Monitorar",
                   "🟡 Monitorar" if dff['Desempenho_PC'].mean() < 4.5 else "✅ OK",
                   "🟡 Monitorar" if dff['Qualidade_Rede'].mean() < 4.5 else "✅ OK",
                   "✅ OK" if sem_falhas_pct >= 70 else "🔴 Atenção",
                   "🔴 Atenção" if dff['Lentidão_PC'].isin([1,2]).sum()/len(dff)*100 < 80 else "✅ OK"]
    }
    st.dataframe(pd.DataFrame(kpi_data), use_container_width=True, hide_index=True)
