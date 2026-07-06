from datetime import datetime
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Motor Industrial · Panel de Control",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ═════════════════════════════════════════════════════════════════════════
#  PALETA LIGHT MODE
# ═════════════════════════════════════════════════════════════════════════
C = {
    "bg":      "#f8fafc",
    "bg2":     "#ffffff",
    "bg3":     "#f1f5f9",
    "border":  "#e2e8f0",
    "border2": "#cbd5e1",
    "text":    "#0f172a",
    "text2":   "#475569",
    "text3":   "#94a3b8",
    "green":   "#059669",
    "yellow":  "#d97706",
    "orange":  "#ea580c",
    "red":     "#dc2626",
    "blue":    "#1d4ed8",
    "blue2":   "#dbeafe",
}

LEVELS = {
    "normal":   {"label": "Normal",         "color": C["green"]},
    "low":      {"label": "Riesgo bajo",     "color": C["yellow"]},
    "moderate": {"label": "Riesgo moderado", "color": C["orange"]},
    "high":     {"label": "Riesgo alto",     "color": C["red"]},
}
ORDER = ["normal", "low", "moderate", "high"]
RANK  = {"normal": 0, "low": 1, "moderate": 2, "high": 3}

THRESHOLDS = {
    "temperature": {"icon": "🌡️", "name": "Temperatura", "unit": "°C",
                    "normal": (30, 60), "scale": (0, 130), "step": 0.5},
    "vibration":   {"icon": "📳", "name": "Vibración",   "unit": "mm/s",
                    "normal": (0, 5),   "scale": (0, 35),  "step": 0.1},
    "voltage":     {"icon": "⚡", "name": "Voltaje",     "unit": "V",
                    "normal": (380, 420), "scale": (200, 480), "step": 1.0},
    "current":     {"icon": "🔌", "name": "Corriente",   "unit": "A",
                    "normal": (10, 20), "scale": (0, 50),  "step": 0.1},
}

BRAND = "MOTOR INDUSTRIAL"


# ═════════════════════════════════════════════════════════════════════════
#  CSS
# ═════════════════════════════════════════════════════════════════════════
def inject_css():
    st.markdown(f"""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap');

      .stApp {{ background:{C['bg']}; }}
      html, body, [class*="css"], p, span, div {{ font-family:'Inter',sans-serif; color:{C['text']}; }}
      [data-testid="stHeader"] {{ display:none !important; }}
      .block-container {{ padding:2rem 3rem 3rem; max-width:1300px; }}
      #MainMenu, footer, [data-testid="stSidebar"] {{ display:none !important; }}

      /* Header de la app */
      .app-header {{
        display:flex;align-items:center;justify-content:space-between;
        background:white;border:1px solid {C['border']};border-radius:14px;
        padding:18px 28px;margin-bottom:28px;
        box-shadow:0 1px 3px rgba(0,0,0,0.05);
      }}
      .app-title {{ font-size:22px;font-weight:700;color:{C['text']};letter-spacing:-.4px; }}
      .app-sub {{ font-size:13px;color:{C['text2']};margin-top:3px; }}
      .app-badge {{
        background:{C['blue2']};color:{C['blue']};
        font-size:11px;font-weight:600;font-family:'JetBrains Mono',monospace;
        padding:5px 12px;border-radius:20px;border:1px solid #bfdbfe;
        letter-spacing:.3px;
      }}

      /* Tabs */
      .stTabs [data-baseweb="tab-list"] {{
        gap:0;border-bottom:2px solid {C['border']};background:transparent;
        margin-bottom:28px;
      }}
      .stTabs [data-baseweb="tab"] {{
        font-family:'Inter',sans-serif;font-size:13px;font-weight:500;
        color:{C['text2']};background:transparent;
        padding:10px 22px;border-radius:0;border-bottom:2px solid transparent;
        margin-bottom:-2px;
      }}
      .stTabs [aria-selected="true"] {{
        color:{C['blue']} !important;border-bottom:2px solid {C['blue']} !important;
        font-weight:600;
      }}

      /* Cards KPI */
      .kpi-card {{
        background:white;border:1px solid {C['border']};border-radius:12px;
        padding:20px 22px;position:relative;overflow:hidden;
        box-shadow:0 1px 3px rgba(0,0,0,0.04);
      }}
      .kpi-card::before {{
        content:'';position:absolute;top:0;left:0;right:0;height:3px;
        background:var(--ac,{C['blue']});border-radius:12px 12px 0 0;
      }}
      .kpi-label {{ font-size:11px;font-weight:600;color:{C['text3']};
        text-transform:uppercase;letter-spacing:1px;margin-bottom:10px; }}
      .kpi-value {{ font-size:30px;font-weight:700;color:{C['text']};
        font-family:'JetBrains Mono',monospace;line-height:1; }}
      .kpi-unit  {{ font-size:14px;font-weight:400;color:{C['text2']};margin-left:4px; }}
      .kpi-sub   {{ font-size:11px;color:{C['text3']};margin-top:8px; }}

      /* Badge de nivel */
      .badge {{
        display:inline-flex;align-items:center;gap:6px;
        padding:4px 12px;border-radius:20px;font-size:12px;font-weight:600;
        border:1px solid;
      }}
      .badge-normal   {{ background:#d1fae5;color:{C['green']};border-color:#6ee7b7; }}
      .badge-low      {{ background:#fef3c7;color:{C['yellow']};border-color:#fcd34d; }}
      .badge-moderate {{ background:#ffedd5;color:{C['orange']};border-color:#fdba74; }}
      .badge-high     {{ background:#fee2e2;color:{C['red']};border-color:#fca5a5; }}

      /* Veredicto */
      .verdict-box {{
        border-radius:14px;padding:22px 28px;border:1px solid var(--vc);
        background:var(--vbg);display:flex;align-items:center;gap:20px;margin-bottom:24px;
      }}
      .verdict-icon  {{ font-size:32px;flex-shrink:0; }}
      .verdict-level {{ font-size:20px;font-weight:700;color:var(--vc);margin-bottom:4px; }}
      .verdict-action {{ font-size:13px;color:{C['text2']};font-weight:500; }}

      /* Tabla de referencia */
      .ref-table {{ width:100%;border-collapse:collapse;border-radius:12px;overflow:hidden;
        border:1px solid {C['border']}; }}
      .ref-table th {{ padding:12px 16px;font-size:11px;font-weight:700;
        text-transform:uppercase;letter-spacing:.8px;color:{C['text2']};
        background:{C['bg3']};border-bottom:1px solid {C['border']};text-align:left; }}
      .ref-table td {{ padding:13px 16px;border-bottom:1px solid {C['border']};
        font-size:13px;vertical-align:middle;background:white; }}
      .ref-table tr:last-child td {{ border-bottom:none; }}
      .ref-table tr:hover td {{ background:{C['bg3']}; }}
      .ref-table code {{
        background:{C['bg3']};padding:2px 8px;border-radius:5px;
        font-family:'JetBrains Mono',monospace;font-size:12px;color:{C['blue']};
      }}

      /* Param row (diagnóstico) */
      .param-row {{
        display:flex;justify-content:space-between;align-items:center;
        background:{C['bg3']};border:1px solid {C['border']};
        border-radius:10px;padding:12px 18px;margin-bottom:8px;
      }}
      .param-name {{ font-weight:600;font-size:14px; }}
      .param-val  {{ font-family:'JetBrains Mono',monospace;font-size:13px;color:{C['text2']}; }}

      /* Eq box */
      .eq-box {{
        background:{C['bg3']};border:1px solid {C['border2']};
        border-left:4px solid {C['blue']};border-radius:0 12px 12px 0;
        padding:20px 28px;margin-bottom:24px;
      }}
      .eq-label {{ font-size:11px;font-weight:700;color:{C['text3']};
        text-transform:uppercase;letter-spacing:1px;margin-bottom:10px; }}
      .eq-formula {{ font-family:'JetBrains Mono',monospace;font-size:20px;
        font-weight:700;color:{C['text']}; }}
      .eq-meta {{ font-size:12px;color:{C['text3']};margin-top:8px;
        font-family:'JetBrains Mono',monospace; }}

      /* Overfit banner */
      .overfit-banner {{
        display:flex;align-items:center;gap:14px;border-radius:10px;
        padding:14px 20px;margin:16px 0 24px;border:1px solid var(--ovc);
        background:var(--ovbg);
      }}
      .overfit-msg {{ font-size:13px;font-weight:500;color:var(--ovc); }}

      /* Result box */
      .result-box {{
        background:white;border:1px solid {C['border']};border-radius:12px;
        padding:22px 28px;text-align:center;box-shadow:0 1px 3px rgba(0,0,0,0.04);
      }}
      .result-label {{ font-size:12px;font-weight:600;color:{C['text3']};
        text-transform:uppercase;letter-spacing:1px;margin-bottom:10px; }}
      .result-value {{ font-family:'JetBrains Mono',monospace;font-size:28px;
        font-weight:700;color:{C['blue']}; }}
      .result-unit  {{ font-size:15px;color:{C['text2']};margin-left:4px; }}

      /* Alert card */
      .alert-card {{
        background:#fff5f5;border:1px solid #fecaca;border-radius:12px;
        padding:16px 18px;margin-bottom:12px;
        border-left:4px solid {C['red']};
      }}
      .alert-title {{ font-size:12px;font-weight:700;color:{C['red']};
        text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px; }}
      .alert-val   {{ font-size:18px;font-weight:700;color:{C['red']};
        font-family:'JetBrains Mono',monospace;margin:6px 0; }}
      .alert-desc  {{ font-size:12px;color:{C['text2']};line-height:1.6; }}

      /* Inputs y sliders */
      label {{ color:{C['text2']} !important;font-size:12px !important;font-weight:500 !important; }}
      .stButton button {{
        background:{C['blue']} !important;color:white !important;
        border:none !important;border-radius:9px !important;
        font-family:'Inter',sans-serif !important;font-weight:600 !important;
      }}
      .stDownloadButton button {{
        background:white !important;color:{C['blue']} !important;
        border:1px solid {C['blue']} !important;border-radius:9px !important;
        font-weight:600 !important;
      }}
      [data-testid="stDataFrame"] {{ border:1px solid {C['border']};border-radius:10px;overflow:hidden; }}

      /* Section header */
      .sec-header {{
        font-size:11px;font-weight:700;color:{C['text3']};
        text-transform:uppercase;letter-spacing:1.5px;
        margin:28px 0 16px;display:flex;align-items:center;gap:10px;
      }}
      .sec-header::after {{ content:'';flex:1;height:1px;background:{C['border']}; }}
    </style>
    """, unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════
#  HELPERS
# ═════════════════════════════════════════════════════════════════════════
def section(title):
    st.markdown(f'<div class="sec-header">{title}</div>', unsafe_allow_html=True)


def badge(level):
    return f'<span class="badge badge-{level}">{LEVELS[level]["label"]}</span>'


def style_fig(fig, height=340, legend=True):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=C["text2"], size=12),
        margin=dict(l=10, r=10, t=46, b=10),
        showlegend=legend,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=12, color=C["text"]),
                    orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0),
        hoverlabel=dict(bgcolor=C["bg2"], font_size=12, font_family="Inter"),
    )
    fig.update_xaxes(gridcolor=C["border"], zerolinecolor=C["border"],
                     linecolor=C["border"], tickfont=dict(size=10, color=C["text3"]))
    fig.update_yaxes(gridcolor=C["border"], zerolinecolor=C["border"],
                     linecolor=C["border"], tickfont=dict(size=10, color=C["text3"]))
    return fig


# ═════════════════════════════════════════════════════════════════════════
#  CLASIFICACIÓN
# ═════════════════════════════════════════════════════════════════════════
def classify(param, value):
    if param == "temperature":
        if 30 <= value <= 60: return "normal"
        if 60 < value <= 70:  return "low"
        if 70 < value <= 90:  return "moderate"
        return "high"
    if param == "vibration":
        if 0 <= value <= 5:   return "normal"
        if 5 < value <= 10:   return "low"
        if 10 < value <= 20:  return "moderate"
        return "high"
    if param == "voltage":
        if 380 <= value <= 420: return "normal"
        if 360 <= value < 380:  return "low"
        if 340 <= value < 360:  return "moderate"
        return "high"
    if param == "current":
        if 10 <= value <= 20:  return "normal"
        if 5 <= value < 10:    return "low"
        if 20 < value <= 35:   return "moderate"
        return "high"
    return "normal"


def diagnose(values: dict):
    detail = {p: classify(p, v) for p, v in values.items()}
    levels = list(detail.values())
    n_bad  = sum(1 for l in levels if RANK[l] >= 2)
    worst  = max(levels, key=lambda x: RANK[x])
    if n_bad >= 2:
        verdict, action = "high", "DETENER EQUIPO PARA INSPECCIÓN"
    else:
        verdict = worst
        action = {
            "normal":   "Operación segura · sin acción requerida",
            "low":      "Vigilar · monitorear con mayor frecuencia",
            "moderate": "Inspeccionar · programar mantenimiento",
            "high":     "Detener equipo · intervención inmediata",
        }[worst]
    return verdict, action, detail


def make_gauge(param, value, level):
    cfg = THRESHOLDS[param]
    lo, hi = cfg["scale"]
    n_lo, n_hi = cfg["normal"]
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number=dict(font=dict(family="JetBrains Mono", size=20, color=C["text"]),
                    suffix=f" {cfg['unit']}"),
        gauge=dict(
            axis=dict(range=[lo, hi], tickfont=dict(size=8, color=C["text3"])),
            bar=dict(color=LEVELS[level]["color"], thickness=0.28),
            bordercolor=C["border"], borderwidth=1, bgcolor=C["bg3"],
            steps=[
                dict(range=[lo, n_lo], color="rgba(220,38,38,0.08)"),
                dict(range=[n_lo, n_hi], color="rgba(5,150,105,0.12)"),
                dict(range=[n_hi, hi], color="rgba(234,88,12,0.08)"),
            ],
            threshold=dict(line=dict(color=LEVELS[level]["color"], width=3),
                           thickness=0.85, value=value),
        ),
    ))
    fig.update_layout(height=170, paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=15, r=15, t=10, b=5))
    return fig


def mean_by_level(df, col, lvl):
    sub = df[df["label"] == lvl][col] if "label" in df else pd.Series(dtype=float)
    return sub.mean() if len(sub) else float("nan")


# ═════════════════════════════════════════════════════════════════════════
#  DATOS
# ═════════════════════════════════════════════════════════════════════════
@st.cache_data(ttl=300, show_spinner=False)
def load_data():
    loaded_at = datetime.now()
    try:
        url   = st.secrets["SUPABASE_URL"]
        key   = st.secrets["SUPABASE_KEY"]
        table = st.secrets.get("SUPABASE_TABLE", "motor_sensor_data")
        from supabase import create_client
        client = create_client(url, key)
        rows, start, page = [], 0, 1000
        while True:
            resp  = client.table(table).select("*").range(start, start + page - 1).execute()
            batch = resp.data or []
            rows.extend(batch)
            if len(batch) < page:
                break
            start += page
        df = pd.DataFrame(rows)
        if not df.empty:
            return normalize(df), "supabase", loaded_at
    except Exception:
        pass
    try:
        return normalize(pd.read_csv("industrial_motor_sensor_data_8000csv.csv")), "csv", loaded_at
    except Exception:
        return pd.DataFrame(), "none", loaded_at


def normalize(df):
    rename = {}
    for col in df.columns:
        low = col.strip().lower()
        if "volt" in low:                          rename[col] = "voltage"
        elif "curr" in low or "amp" in low:        rename[col] = "current"
        elif "temp" in low:                        rename[col] = "temperature"
        elif "vibr" in low:                        rename[col] = "vibration"
        elif "label" in low or "nivel" in low or "risk" in low: rename[col] = "label"
    df = df.rename(columns=rename)
    for c in ["voltage", "current", "temperature", "vibration"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    if "label" in df.columns:
        df["label"] = df["label"].astype(str).str.strip().str.lower()
    keep = [c for c in ["voltage", "current", "temperature", "vibration"] if c in df.columns]
    return df.dropna(subset=keep)


@st.cache_data(ttl=300, show_spinner=False)
def enrich(df):
    out    = df.copy()
    params = [p for p in THRESHOLDS if p in out.columns]
    for p in params:
        out[f"lvl_{p}"] = out[p].apply(lambda v: classify(p, v))
    def row_verdict(r):
        levels = [r[f"lvl_{p}"] for p in params]
        n_bad  = sum(1 for l in levels if RANK[l] >= 2)
        worst  = max(levels, key=lambda x: RANK[x])
        return "high" if n_bad >= 2 else worst
    out["sys_verdict"] = out.apply(row_verdict, axis=1)
    return out


# ═════════════════════════════════════════════════════════════════════════
#  VISTAS
# ═════════════════════════════════════════════════════════════════════════
def view_overview(df):
    has_label = "label" in df.columns
    n = len(df)

    section("Indicadores generales")
    pct_norm = (df["label"] == "normal").mean() * 100 if has_label else float("nan")
    pct_crit = (df["label"] == "high").mean() * 100   if has_label else float("nan")
    avg_temp = df["temperature"].mean() if "temperature" in df else float("nan")

    kpis = [
        ("Registros totales",  f"{n:,}",           "",   "muestras analizadas",        C["blue"]),
        ("Operación normal",   f"{pct_norm:.0f}",   "%",  "dentro de zona segura",      C["green"]),
        ("Riesgo alto",        f"{pct_crit:.0f}",   "%",  "requieren intervención",     C["red"]),
        ("Temp. promedio",     f"{avg_temp:.1f}",   "°C", "todas las muestras",         C["orange"]),
    ]
    cols = st.columns(4)
    for col, (lbl, val, unit, sub, ac) in zip(cols, kpis):
        col.markdown(f"""<div class="kpi-card" style="--ac:{ac}">
          <div class="kpi-label">{lbl}</div>
          <div class="kpi-value">{val}<span class="kpi-unit">{unit}</span></div>
          <div class="kpi-sub">{sub}</div></div>""", unsafe_allow_html=True)

    section("Zona de operación segura")
    safe = [
        ("🌡️", "Temperatura", "30 – 60", "°C",   C["green"]),
        ("📳", "Vibración",   "0 – 5",   "mm/s", C["yellow"]),
        ("⚡", "Voltaje",     "380 – 420","V",   C["orange"]),
        ("🔌", "Corriente",   "10 – 20", "A",    C["red"]),
    ]
    cols = st.columns(4)
    for col, (ic, lbl, val, unit, ac) in zip(cols, safe):
        col.markdown(f"""<div class="kpi-card" style="--ac:{ac}">
          <div class="kpi-label">{ic} {lbl}</div>
          <div class="kpi-value">{val}<span class="kpi-unit">{unit}</span></div>
          <div class="kpi-sub">✓ Zona segura</div></div>""", unsafe_allow_html=True)

    section("Distribución por nivel de riesgo")
    if has_label:
        counts = df["label"].value_counts().reindex(ORDER).fillna(0)
        c1, c2 = st.columns([1, 1.4])
        fig = go.Figure(go.Pie(
            labels=[LEVELS[l]["label"] for l in ORDER],
            values=[counts[l] for l in ORDER],
            hole=.6,
            marker=dict(colors=[LEVELS[l]["color"] for l in ORDER],
                        line=dict(color="white", width=2)),
            textinfo="percent",
            textfont=dict(family="Inter", size=12),
            sort=False,
        ))
        fig.add_annotation(text=f"<b>{n:,}</b><br>registros", showarrow=False,
                           font=dict(family="JetBrains Mono", size=14, color=C["text"]))
        c1.plotly_chart(style_fig(fig, 320), use_container_width=True)
        fig2 = go.Figure(go.Bar(
            y=[LEVELS[l]["label"] for l in ORDER][::-1],
            x=[counts[l] for l in ORDER][::-1],
            orientation="h",
            marker=dict(color=[LEVELS[l]["color"] for l in ORDER][::-1]),
            text=[f"{int(counts[l]):,}" for l in ORDER][::-1],
            textposition="outside",
        ))
        c2.plotly_chart(style_fig(fig2, 320, legend=False), use_container_width=True)


def view_diagnostic(df):
    section("Ingresa la lectura actual de los 4 sensores")
    cols = st.columns(4)
    values   = {}
    defaults = {"temperature": 45.0, "vibration": 2.5, "voltage": 400.0, "current": 15.0}
    for col, (param, cfg) in zip(cols, THRESHOLDS.items()):
        lo, hi = cfg["scale"]
        values[param] = col.slider(
            f"{cfg['icon']} {cfg['name']} ({cfg['unit']})",
            float(lo), float(hi), float(defaults[param]), float(cfg["step"]),
        )

    verdict, action, detail = diagnose(values)
    vcolor = LEVELS[verdict]["color"]
    vbg    = {"normal": "#d1fae5", "low": "#fef3c7",
              "moderate": "#ffedd5", "high": "#fee2e2"}[verdict]
    vborder= {"normal": "#6ee7b7", "low": "#fcd34d",
              "moderate": "#fdba74", "high": "#fca5a5"}[verdict]
    vicon  = {"normal": "✅", "low": "👁️", "moderate": "🔧", "high": "🛑"}[verdict]

    st.markdown(f"""<div class="verdict-box" style="--vc:{vcolor};--vbg:{vbg};border-color:{vborder}">
      <div class="verdict-icon">{vicon}</div>
      <div>
        <div class="verdict-level">{LEVELS[verdict]['label'].upper()}</div>
        <div class="verdict-action">{action}</div>
      </div></div>""", unsafe_allow_html=True)

    section("Lecturas por sensor")
    gcols = st.columns(4)
    for col, (param, cfg) in zip(gcols, THRESHOLDS.items()):
        lvl = detail[param]
        col.markdown(f"<div style='text-align:center;font-size:12px;font-weight:600;"
                     f"color:{C['text2']};text-transform:uppercase;letter-spacing:.5px'>"
                     f"{cfg['icon']} {cfg['name']}</div>", unsafe_allow_html=True)
        col.plotly_chart(make_gauge(param, values[param], lvl), use_container_width=True)
        col.markdown(f"<div style='text-align:center;margin-top:-6px'>"
                     f"{badge(lvl)}</div>", unsafe_allow_html=True)


def view_analytics(df):
    if "label" not in df.columns:
        st.info("Se necesita la columna 'label' para el análisis comparativo.")
        return

    section("Distribución de cada variable por nivel")
    param = st.selectbox("Variable", list(THRESHOLDS.keys()),
                         format_func=lambda p: f"{THRESHOLDS[p]['icon']} {THRESHOLDS[p]['name']} ({THRESHOLDS[p]['unit']})")
    unit  = THRESHOLDS[param]["unit"]
    fig   = go.Figure()
    for lvl in ORDER:
        sub = df[df["label"] == lvl][param]
        fig.add_trace(go.Box(
            y=sub, name=LEVELS[lvl]["label"],
            marker_color=LEVELS[lvl]["color"], line=dict(width=1.5),
            boxpoints=False,
            hovertemplate=(f"<b>{LEVELS[lvl]['label']}</b><br>"
                           f"Mediana: %{{median:.1f}} {unit}<extra></extra>"),
        ))
    fig.update_yaxes(title=f"{THRESHOLDS[param]['name']} ({unit})")
    st.plotly_chart(style_fig(fig, 380), use_container_width=True)

    section("Promedio por nivel de riesgo")
    c1, c2 = st.columns(2)
    for i, (param, cfg) in enumerate(THRESHOLDS.items()):
        means = [mean_by_level(df, param, l) for l in ORDER]
        fig   = go.Figure(go.Bar(
            x=[LEVELS[l]["label"] for l in ORDER], y=means,
            marker=dict(color=[LEVELS[l]["color"] for l in ORDER]),
            text=[f"{m:.1f}" for m in means], textposition="outside",
        ))
        fig.update_layout(title=dict(text=f"{cfg['icon']} {cfg['name']} ({cfg['unit']})",
                                     font=dict(size=12, color=C["text2"]), x=0.02))
        (c1 if i % 2 == 0 else c2).plotly_chart(style_fig(fig, 300, legend=False),
                                                 use_container_width=True)

    section("Correlación entre variables")
    c1, c2 = st.columns(2)
    xparam = c1.selectbox("Eje X", list(THRESHOLDS.keys()), index=0,
                          format_func=lambda p: THRESHOLDS[p]["name"], key="xp")
    yparam = c2.selectbox("Eje Y", list(THRESHOLDS.keys()), index=2,
                          format_func=lambda p: THRESHOLDS[p]["name"], key="yp")
    fig    = go.Figure()
    sample = df.sample(min(2000, len(df)), random_state=1)
    for lvl in ORDER:
        sub = sample[sample["label"] == lvl]
        fig.add_trace(go.Scatter(
            x=sub[xparam], y=sub[yparam], mode="markers",
            name=LEVELS[lvl]["label"],
            marker=dict(color=LEVELS[lvl]["color"], size=5, opacity=0.55),
        ))
    fig.update_xaxes(title=THRESHOLDS[xparam]["name"])
    fig.update_yaxes(title=THRESHOLDS[yparam]["name"])
    st.plotly_chart(style_fig(fig, 420), use_container_width=True)


def view_reference(df):
    t_norm = mean_by_level(df, "temperature", "normal")
    t_high = mean_by_level(df, "temperature", "high")
    v_norm = mean_by_level(df, "vibration",   "normal")
    v_high = mean_by_level(df, "vibration",   "high")
    c_norm = mean_by_level(df, "current",     "normal")
    volt_n = mean_by_level(df, "voltage",     "normal")

    section("Tabla de umbrales operacionales")
    st.markdown(f"""
    <table class="ref-table"><thead><tr>
      <th>Parámetro</th>
      <th><span class="badge badge-normal">Normal</span></th>
      <th><span class="badge badge-low">Riesgo bajo</span></th>
      <th><span class="badge badge-moderate">Riesgo moderado</span></th>
      <th><span class="badge badge-high">Riesgo alto</span></th>
    </tr></thead><tbody>
      <tr>
        <td><strong>🌡️ Temperatura</strong><br><small style="color:{C['text3']}">Media normal: {t_norm:.1f}°C</small></td>
        <td><code>30 – 60 °C</code></td><td><code>60 – 70 °C</code></td>
        <td><code>70 – 90 °C</code></td><td><code>&gt; 90 °C</code></td>
      </tr>
      <tr>
        <td><strong>📳 Vibración</strong><br><small style="color:{C['text3']}">Media normal: {v_norm:.1f} mm/s</small></td>
        <td><code>0 – 5 mm/s</code></td><td><code>5 – 10 mm/s</code></td>
        <td><code>10 – 20 mm/s</code></td><td><code>&gt; 20 mm/s</code></td>
      </tr>
      <tr>
        <td><strong>⚡ Voltaje</strong><br><small style="color:{C['text3']}">Media normal: {volt_n:.0f} V</small></td>
        <td><code>380 – 420 V</code></td><td><code>360 – 380 V</code></td>
        <td><code>340 – 360 V</code></td><td><code>&lt; 340 o &gt; 420 V</code></td>
      </tr>
      <tr>
        <td><strong>🔌 Corriente</strong><br><small style="color:{C['text3']}">Media normal: {c_norm:.1f} A</small></td>
        <td><code>10 – 20 A</code></td><td><code>5 – 10 A</code></td>
        <td><code>20 – 35 A</code></td><td><code>&lt; 5 o &gt; 35 A</code></td>
      </tr>
    </tbody></table>""", unsafe_allow_html=True)

    section("Alertas críticas")
    alerts = [
        ("🌡️", "Temperatura crítica", f"> 90 °C",
         f"Media en falla alta: <strong>{t_high:.1f}°C</strong>. Detener y enfriar el equipo de inmediato."),
        ("📳", "Vibración severa", f"> 20 mm/s",
         f"Media en falla alta: <strong>{v_high:.0f} mm/s</strong>. Indica desgaste mecánico o desbalance."),
        ("⚡", "Voltaje fuera de rango", "< 340 V o > 420 V",
         "Fluctuaciones extremas dañan el aislamiento del bobinado."),
        ("🔌", "Corriente anormal", "< 5 A o > 35 A",
         "Corriente alta: sobrecarga. Corriente baja: pérdida de fase. Inspección inmediata."),
    ]
    cc = st.columns(2)
    for i, (ic, t, v, d) in enumerate(alerts):
        cc[i % 2].markdown(f"""<div class="alert-card">
          <div class="alert-title">{ic} {t}</div>
          <div class="alert-val">{v}</div>
          <div class="alert-desc">{d}</div></div>""", unsafe_allow_html=True)

    section("Regla de operación segura")
    st.info("El equipo opera con **riesgo mínimo** cuando los **4 parámetros** están simultáneamente "
            "en zona normal: Temperatura 30–60°C · Vibración 0–5 mm/s · Voltaje 380–420 V · Corriente 10–20 A. "
            "Si **dos o más** parámetros están en riesgo moderado o alto al mismo tiempo, detener el equipo.")


def view_explorer(df):
    rich      = enrich(df)
    has_label = "label" in df.columns
    params    = [p for p in THRESHOLDS if p in df.columns]

    section("Filtros")
    focus_options = {
        "Todos los registros": None,
        "🛑 Solo registros críticos": ("verdict_high", None),
        "🌡️ Temperatura fuera de zona": ("oob", "temperature"),
        "📳 Vibración fuera de zona":   ("oob", "vibration"),
        "⚡ Voltaje fuera de zona":     ("oob", "voltage"),
        "🔌 Corriente fuera de zona":   ("oob", "current"),
    }
    c1, c2 = st.columns([1.4, 1])
    focus  = c1.selectbox("Condición operacional", list(focus_options.keys()))
    sel    = ORDER
    if has_label:
        sel = c2.multiselect("Nivel etiquetado", ORDER, default=ORDER,
                             format_func=lambda x: LEVELS[x]["label"])

    view = rich.copy()
    if has_label and sel:
        view = view[view["label"].isin(sel)]
    rule = focus_options[focus]
    if rule and rule[0] == "verdict_high":
        view = view[view["sys_verdict"] == "high"]
    elif rule and rule[0] == "oob":
        view = view[view[f"lvl_{rule[1]}"] != "normal"]

    if not len(view):
        st.warning("Ningún registro cumple esa combinación de filtros.")
        return

    oob_counts = {p: int((view[f"lvl_{p}"] != "normal").sum()) for p in params}
    driver     = max(oob_counts, key=oob_counts.get)
    driver_pct = oob_counts[driver] / len(view) * 100
    crit       = int((view["sys_verdict"] == "high").sum())
    dom_level  = view["sys_verdict"].mode()[0]

    section("Hallazgos automáticos")
    cards = [
        ("Registros",         f"{len(view):,}",              f"de {len(df):,} totales",                      C["blue"]),
        ("Veredicto dominante", LEVELS[dom_level]["label"],  "según reglas del sistema",                     LEVELS[dom_level]["color"]),
        ("Variable crítica",  THRESHOLDS[driver]["name"],    f"fuera de zona en {driver_pct:.0f}% de casos", C["orange"]),
        ("Requieren detención", f"{crit:,}",                 "veredicto = riesgo alto",                      C["red"]),
    ]
    cc = st.columns(4)
    for col, (lbl, val, sub, ac) in zip(cc, cards):
        col.markdown(f"""<div class="kpi-card" style="--ac:{ac}">
          <div class="kpi-label">{lbl}</div>
          <div class="kpi-value" style="font-size:20px">{val}</div>
          <div class="kpi-sub">{sub}</div></div>""", unsafe_allow_html=True)

    section("Inspector de registro")
    id_col  = "id" if "id" in view.columns else None
    options = view[id_col].tolist() if id_col else list(view.index)
    pick    = st.selectbox(f"Selecciona un registro ({len(options):,} disponibles)",
                           options, format_func=lambda x: f"Registro #{x}")
    row     = view[view[id_col] == pick].iloc[0] if id_col else view.loc[pick]
    vals    = {p: float(row[p]) for p in params}
    verdict, action, detail = diagnose(vals)

    vcolor  = LEVELS[verdict]["color"]
    vbg     = {"normal": "#d1fae5", "low": "#fef3c7",
               "moderate": "#ffedd5", "high": "#fee2e2"}[verdict]
    vborder = {"normal": "#6ee7b7", "low": "#fcd34d",
               "moderate": "#fdba74", "high": "#fca5a5"}[verdict]
    vicon   = {"normal": "✅", "low": "👁️", "moderate": "🔧", "high": "🛑"}[verdict]
    label_txt = (f" · etiqueta original: {LEVELS.get(row['label'], {}).get('label', row['label'])}"
                 if has_label else "")

    st.markdown(f"""<div class="verdict-box" style="--vc:{vcolor};--vbg:{vbg};border-color:{vborder}">
      <div class="verdict-icon">{vicon}</div>
      <div>
        <div class="verdict-level">{LEVELS[verdict]['label'].upper()}</div>
        <div class="verdict-action">{action}{label_txt}</div>
      </div></div>""", unsafe_allow_html=True)

    gcols = st.columns(len(params))
    for col, p in zip(gcols, params):
        lvl = detail[p]
        col.markdown(f"<div style='text-align:center;font-size:12px;font-weight:600;"
                     f"color:{C['text2']};text-transform:uppercase'>"
                     f"{THRESHOLDS[p]['icon']} {THRESHOLDS[p]['name']}</div>", unsafe_allow_html=True)
        col.plotly_chart(make_gauge(p, vals[p], lvl), use_container_width=True)
        col.markdown(f"<div style='text-align:center;margin-top:-6px'>{badge(lvl)}</div>",
                     unsafe_allow_html=True)

    out_of_zone = [p for p in params if detail[p] != "normal"]
    if out_of_zone:
        items = " · ".join(
            f"{THRESHOLDS[p]['name']} ({vals[p]:.1f} {THRESHOLDS[p]['unit']} → {LEVELS[detail[p]]['label']})"
            for p in out_of_zone)
        st.markdown(f"<p style='font-size:13px;color:{C['text2']};margin-top:10px'>"
                    f"<strong style='color:{vcolor}'>Motivo:</strong> {items}</p>", unsafe_allow_html=True)

    section("Detalle de la selección")
    show_cols = ([id_col] if id_col else []) + params + (["label"] if has_label else []) + ["sys_verdict"]
    table = view[show_cols].rename(columns={
        "voltage": "Voltaje (V)", "current": "Corriente (A)",
        "temperature": "Temp (°C)", "vibration": "Vibración (mm/s)",
        "label": "Etiqueta", "sys_verdict": "Veredicto sistema", "id": "ID",
    })
    st.dataframe(table, use_container_width=True, height=360, hide_index=True)
    st.download_button("⬇ Descargar selección (CSV)",
                       view[show_cols].to_csv(index=False).encode("utf-8"),
                       "motor_seleccion.csv", "text/csv")


# ═════════════════════════════════════════════════════════════════════════
#  MACHINE LEARNING · Regresión Lineal
# ═════════════════════════════════════════════════════════════════════════
def _sklearn_ok():
    try:
        import sklearn  # noqa: F401
        return True
    except ImportError:
        return False


@st.cache_data(show_spinner=False)
def train_model(df):
    from sklearn.linear_model import LinearRegression
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
    import numpy as np

    X = df[["temperature"]].values
    y = df["vibration"].values
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    model   = LinearRegression()
    model.fit(X_tr, y_tr)
    pred_tr = model.predict(X_tr)
    pred_te = model.predict(X_te)
    metrics = {
        "r2_train":   r2_score(y_tr, pred_tr),
        "r2_test":    r2_score(y_te, pred_te),
        "mae_train":  mean_absolute_error(y_tr, pred_tr),
        "mae_test":   mean_absolute_error(y_te, pred_te),
        "rmse_train": np.sqrt(mean_squared_error(y_tr, pred_tr)),
        "rmse_test":  np.sqrt(mean_squared_error(y_te, pred_te)),
    }
    residuals = y_te - pred_te
    return model, metrics, residuals, pred_te, y_te, X_te.flatten(), len(X_tr), len(X_te)


def view_ml(df):
    import numpy as np

    section("Modelo de Regresión Lineal · Temperatura → Vibración")
    if not _sklearn_ok():
        st.warning("Instala scikit-learn: `pip install scikit-learn`")
        return
    if "temperature" not in df.columns or "vibration" not in df.columns:
        st.info("Se necesitan las columnas de temperatura y vibración.")
        return

    st.markdown(
        f"<p style='color:{C['text2']};font-size:13px;margin-top:-8px'>"
        "Regresión Lineal Simple entre las dos variables más correlacionadas (r = 0.775). "
        "<strong>Temperatura</strong> como variable independiente (X) y "
        "<strong>Vibración</strong> como variable dependiente (Y). "
        "Sin etiquetas — solo datos numéricos. 80% entrenamiento · 20% prueba.</p>",
        unsafe_allow_html=True,
    )

    model, metrics, residuals, pred_te, y_te, X_te, ntr, nte = train_model(df)
    b0   = model.intercept_
    b1   = model.coef_[0]
    sign = "+" if b1 >= 0 else "−"

    st.markdown(
        f"""<div class="eq-box">
        <div class="eq-label">Ecuación del modelo</div>
        <div class="eq-formula">
          Vibración = <span style='color:{C["blue"]}'>{b0:.4f}</span>
          &nbsp;{sign}&nbsp;
          <span style='color:{C["orange"]}'>{abs(b1):.4f}</span>
          &nbsp;·&nbsp;Temperatura
        </div>
        <div class="eq-meta">β₀ = {b0:.4f} &nbsp;·&nbsp; β₁ = {b1:.4f} &nbsp;·&nbsp; Vibración en mm/s · Temperatura en °C</div>
        </div>""",
        unsafe_allow_html=True,
    )

    section("Métricas de validación · detección de sobreentrenamiento")
    kpi_data = [
        ("R² Entrenamiento",   f"{metrics['r2_train']:.4f}",   "",     "varianza explicada · train",    C["blue"]),
        ("R² Prueba",          f"{metrics['r2_test']:.4f}",    "",     "varianza explicada · test",     C["green"]),
        ("MAE Entrenamiento",  f"{metrics['mae_train']:.4f}",  "mm/s", "error absoluto medio · train",  C["orange"]),
        ("MAE Prueba",         f"{metrics['mae_test']:.4f}",   "mm/s", "error absoluto medio · test",   C["yellow"]),
        ("RMSE Entrenamiento", f"{metrics['rmse_train']:.4f}", "mm/s", "raíz error cuadrático · train", C["orange"]),
        ("RMSE Prueba",        f"{metrics['rmse_test']:.4f}",  "mm/s", "raíz error cuadrático · test",  C["yellow"]),
    ]
    cc = st.columns(3)
    for i, (lbl, val, unit, sub, ac) in enumerate(kpi_data):
        cc[i % 3].markdown(f"""<div class="kpi-card" style="--ac:{ac};margin-bottom:14px">
          <div class="kpi-label">{lbl}</div>
          <div class="kpi-value">{val}<span class="kpi-unit">{unit}</span></div>
          <div class="kpi-sub">{sub}</div></div>""", unsafe_allow_html=True)

    r2_diff = abs(metrics["r2_train"] - metrics["r2_test"])
    if r2_diff < 0.05:
        ovc, ovi, ovm = C["green"],  "✅", f"Sin sobreentrenamiento · ΔR² = {r2_diff:.4f} (< 0.05)"
        ovbg = "#d1fae5"
    elif r2_diff < 0.10:
        ovc, ovi, ovm = C["yellow"], "⚠️", f"Sobreentrenamiento leve · ΔR² = {r2_diff:.4f} (0.05 – 0.10)"
        ovbg = "#fef3c7"
    else:
        ovc, ovi, ovm = C["red"],    "🛑", f"Sobreentrenamiento significativo · ΔR² = {r2_diff:.4f} (> 0.10)"
        ovbg = "#fee2e2"

    st.markdown(
        f"<div class='overfit-banner' style='--ovc:{ovc};--ovbg:{ovbg};background:{ovbg};border-color:{ovc}'>"
        f"<span style='font-size:22px'>{ovi}</span>"
        f"<span class='overfit-msg'>{ovm}</span></div>",
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        section("Dispersión + recta de regresión (test)")
        x_line = np.linspace(X_te.min(), X_te.max(), 200)
        y_line = b0 + b1 * x_line
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=X_te, y=y_te, mode="markers", name="Datos reales",
            marker=dict(color=C["blue"], size=5, opacity=0.35),
            hovertemplate="Temp: %{x:.1f}°C<br>Vibración real: %{y:.2f} mm/s<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=x_line, y=y_line, mode="lines", name="Recta de regresión",
            line=dict(color=C["red"], width=2),
        ))
        fig.update_xaxes(title="Temperatura (°C)")
        fig.update_yaxes(title="Vibración (mm/s)")
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)

    with c2:
        section("Distribución de residuos (test)")
        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=residuals, nbinsx=40,
            marker=dict(color=C["blue"], opacity=0.6, line=dict(color="white", width=0.5)),
            hovertemplate="Residuo: %{x:.2f} mm/s<br>Frecuencia: %{y}<extra></extra>",
        ))
        fig.add_vline(x=0, line=dict(color=C["green"], width=2, dash="dash"))
        fig.update_xaxes(title="Error (real − predicho) en mm/s")
        fig.update_yaxes(title="Frecuencia")
        st.plotly_chart(style_fig(fig, 340, legend=False), use_container_width=True)
        st.caption("Residuos centrados en 0 indican modelo bien calibrado.")

    section("Predicción en vivo")
    st.markdown(f"<p style='color:{C['text2']};font-size:13px;margin-top:-8px'>"
                "Ingresa una temperatura y el modelo predice la vibración esperada.</p>",
                unsafe_allow_html=True)
    temp_val = st.slider("🌡️ Temperatura (°C)", 0.0, 130.0, 45.0, 0.5, key="ml_temp")
    vib_pred = b0 + b1 * temp_val

    st.markdown(
        f"<div style='background:{C['bg3']};border:1px solid {C['border2']};"
        f"border-left:4px solid {C['blue']};border-radius:0 12px 12px 0;"
        f"padding:16px 24px;margin:16px 0;font-family:JetBrains Mono,monospace;font-size:14px'>"
        f"<span style='color:{C['text3']};font-size:11px;font-weight:700;letter-spacing:1px'>CÁLCULO</span><br><br>"
        f"Vibración = {b0:.4f} {sign} {abs(b1):.4f} × {temp_val:.1f} = "
        f"<strong style='color:{C['blue']};font-size:20px'>{vib_pred:.4f} mm/s</strong>"
        f"</div>",
        unsafe_allow_html=True,
    )

    mm = st.columns(4)
    mm[0].markdown(f"""<div class="kpi-card" style="--ac:{C['green']}">
      <div class="kpi-label">R² Test</div>
      <div class="kpi-value">{metrics['r2_test']:.4f}</div>
      <div class="kpi-sub">varianza explicada</div></div>""", unsafe_allow_html=True)
    mm[1].markdown(f"""<div class="kpi-card" style="--ac:{C['blue']}">
      <div class="kpi-label">MAE Test</div>
      <div class="kpi-value">{metrics['mae_test']:.4f}<span class="kpi-unit">mm/s</span></div>
      <div class="kpi-sub">error absoluto medio</div></div>""", unsafe_allow_html=True)
    mm[2].markdown(f"""<div class="kpi-card" style="--ac:{C['orange']}">
      <div class="kpi-label">RMSE Test</div>
      <div class="kpi-value">{metrics['rmse_test']:.4f}<span class="kpi-unit">mm/s</span></div>
      <div class="kpi-sub">raíz error cuadrático</div></div>""", unsafe_allow_html=True)
    mm[3].markdown(f"""<div class="kpi-card" style="--ac:{ovc}">
      <div class="kpi-label">Sobreentrenamiento</div>
      <div class="kpi-value" style="font-size:22px">{ovi}</div>
      <div class="kpi-sub">ΔR² = {r2_diff:.4f}</div></div>""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════
#  MAIN
# ═════════════════════════════════════════════════════════════════════════
def main():
    inject_css()
    df, source, loaded_at = load_data()
    now = datetime.now()
    n   = len(df)

    src_label = "Supabase · en vivo" if source == "supabase" else "CSV local"
    src_color = C["green"] if source == "supabase" else C["yellow"]
    dot       = f"<span style='display:inline-block;width:8px;height:8px;border-radius:50%;background:{src_color};margin-right:6px'></span>"

    st.markdown(
        f"""<div class="app-header">
        <div>
          <div class="app-title">⚙️ {BRAND} · Panel de Control</div>
          <div class="app-sub">Monitoreo de riesgo operacional · 4 variables · 4 niveles · {n:,} registros</div>
        </div>
        <div style="display:flex;align-items:center;gap:16px">
          <span class="app-badge">{dot}{src_label}</span>
          <span class="app-badge">{now:%d/%m/%Y %H:%M}</span>
        </div>
        </div>""",
        unsafe_allow_html=True,
    )

    if df.empty:
        st.error("No se pudieron cargar datos.")
        st.stop()

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Resumen",
        "🩺 Diagnóstico",
        "📈 Análisis",
        "🤖 Modelo ML",
        "📋 Referencia",
        "🔍 Registros",
    ])
    with tab1: view_overview(df)
    with tab2: view_diagnostic(df)
    with tab3: view_analytics(df)
    with tab4: view_ml(df)
    with tab5: view_reference(df)
    with tab6: view_explorer(df)

    st.markdown(
        f"<div style='border-top:1px solid {C['border']};margin-top:34px;padding-top:14px;"
        f"display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px'>"
        f"<span style='font-size:11px;color:{C['text3']}'>MOTOR INDUSTRIAL · PANEL DE CONTROL</span>"
        f"<span style='font-size:11px;color:{C['text3']}'>{n:,} registros · última carga {loaded_at:%H:%M}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
