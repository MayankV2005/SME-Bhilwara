"""
SmartSME – AI Machine Health Monitor
Streamlit Frontend  ·  frontend.py

Install:
    pip install streamlit plotly requests pandas

Run (after backend is up on :8000):
    streamlit run frontend.py
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SmartSME – Machine Health Monitor",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
#  CUSTOM CSS  (corporate dark theme)
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Global */
  [data-testid="stAppViewContainer"] { background: #0f1117; }
  [data-testid="stSidebar"]          { background: #161b27; border-right: 1px solid #222; }
  [data-testid="stHeader"]           { background: transparent; }

  /* Metric cards */
  [data-testid="metric-container"] {
    background: #1a1f2e;
    border: 1px solid #2a2f40;
    border-radius: 10px;
    padding: 12px 16px;
    border-top: 3px solid #00d4aa;
  }
  [data-testid="stMetricValue"]  { color: #e2e8f0 !important; font-weight: 700; }
  [data-testid="stMetricLabel"]  { color: #64748b !important; font-size: 11px; letter-spacing: 1px; }
  [data-testid="stMetricDelta"]  { font-size: 11px; }

  /* Headings */
  h1 { color: #e2e8f0 !important; font-size: 22px !important; }
  h2 { color: #94a3b8 !important; font-size: 14px !important; text-transform: uppercase; letter-spacing: 2px; }
  h3 { color: #e2e8f0 !important; font-size: 16px !important; }

  /* DataFrames */
  [data-testid="stDataFrame"] { border-radius: 8px; overflow: hidden; }

  /* Buttons */
  .stButton>button {
    background: #00d4aa; color: #0f1117;
    border: none; border-radius: 6px;
    font-weight: 700; font-size: 13px;
    padding: 8px 20px;
  }
  .stButton>button:hover { background: #00b894; color: #0f1117; }

  /* Tabs */
  .stTabs [role="tab"]         { color: #64748b; font-size: 13px; }
  .stTabs [aria-selected=true] { color: #00d4aa; border-bottom-color: #00d4aa !important; }

  /* Sidebar text */
  [data-testid="stSidebar"] label,
  [data-testid="stSidebar"] .stSelectbox label { color: #94a3b8 !important; font-size: 12px; }

  /* Status badge helpers (HTML in st.markdown) */
  .badge { display:inline-block; padding:2px 9px; border-radius:4px;
           font-size:11px; font-weight:700; letter-spacing:1px; }
  .badge-HEALTHY  { background:rgba(34,197,94,.15);  color:#22c55e; }
  .badge-CAUTION  { background:rgba(249,115,22,.15); color:#f97316; }
  .badge-WARNING  { background:rgba(245,158,11,.15); color:#f59e0b; }
  .badge-CRITICAL { background:rgba(239,68,68,.15);  color:#ef4444; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────
STATUS_COLORS = {
    "HEALTHY":  "#22c55e",
    "CAUTION":  "#f97316",
    "WARNING":  "#f59e0b",
    "CRITICAL": "#ef4444",
}
PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#94a3b8",
    font_size=12,
    margin=dict(l=0, r=0, t=30, b=0),
)


def api(path: str, base: str) -> dict | None:
    try:
        r = requests.get(base.rstrip("/") + path, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"❌ API Error – {path}: {e}")
        return None


def post_api(path: str, body: dict, base: str) -> dict | None:
    try:
        r = requests.post(base.rstrip("/") + path, json=body, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"❌ API Error – {path}: {e}")
        return None


def prob_color(p: float) -> str:
    if p >= 0.7: return "#ef4444"
    if p >= 0.4: return "#f59e0b"
    if p >= 0.2: return "#f97316"
    return "#22c55e"


def badge_html(status: str) -> str:
    return f'<span class="badge badge-{status}">{status}</span>'


# ─────────────────────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ SmartSME")
    st.markdown("**AI Machine Health Monitor**")
    st.markdown("*Predictive Maintenance Platform*")
    st.markdown("---")

    API_BASE = st.text_input("API Base URL", value="http://localhost:8000",
                             label_visibility="visible")

    # Quick connectivity check
    try:
        r = requests.get(API_BASE.rstrip("/") + "/", timeout=3)
        if r.status_code == 200:
            st.success("🟢 Backend Connected")
        else:
            st.warning("🟡 Backend responded with error")
    except Exception:
        st.error("🔴 Backend Unreachable")

    st.markdown("---")
    page = st.radio(
        "Navigation",
        ["📊 Dashboard", "🖥️ Machines", "🚨 Alerts", "🔮 Live Predict",
         "📡 Sensors", "🧠 Model Info"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    if st.button("↺ Refresh Data"):
        st.cache_data.clear()
        st.rerun()

    st.markdown("""
    <div style="font-size:10px;color:#374151;margin-top:20px">
    SmartSME v1.0.0<br>
    RandomForest · dataset.xlsx
    </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
#  CACHED DATA FETCHES
# ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=30)
def fetch_health(base):   return api("/api/health", base)
@st.cache_data(ttl=30)
def fetch_sensors(base):  return api("/api/sensors", base)
@st.cache_data(ttl=30)
def fetch_model(base):    return api("/api/model/info", base)
@st.cache_data(ttl=30)
def fetch_dataset(base):  return api("/api/dataset/stats", base)


# ─────────────────────────────────────────────────────────────
#  PAGE: DASHBOARD
# ─────────────────────────────────────────────────────────────
if page == "📊 Dashboard":
    st.title("📊 Fleet Health Dashboard")
    health = fetch_health(API_BASE)
    if not health:
        st.stop()

    sc  = health["status_distribution"]
    mm  = health["model_metrics"]
    tb  = health["type_breakdown"]
    fmf = health["failure_mode_frequency"]

    # ── KPI Row ───────────────────────────────────────────────
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Machines",    f"{health['total_machines']:,}")
    c2.metric("Predicted Failures", health["predicted_failures"],
              delta=f"{health['predicted_failures']/health['total_machines']*100:.1f}%",
              delta_color="inverse")
    c3.metric("Avg Health Score",  f"{health['average_health_score']}/100")
    c4.metric("🔴 Critical",        sc.get("CRITICAL", 0), delta_color="inverse")
    c5.metric("🟡 Warning",         sc.get("WARNING", 0), delta_color="off")
    c6.metric("🟢 Healthy",         sc.get("HEALTHY", 0))

    st.markdown("---")

    # ── Row 1: Donut + Status bar ─────────────────────────────
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("## Status Distribution")
        fig_donut = go.Figure(go.Pie(
            labels=list(sc.keys()),
            values=list(sc.values()),
            hole=0.6,
            marker_colors=[STATUS_COLORS.get(k, "#555") for k in sc.keys()],
            textinfo="label+percent",
            textfont_size=12,
        ))
        fig_donut.update_layout(
            **PLOTLY_THEME,
            height=280,
            showlegend=True,
            legend=dict(orientation="v", x=1.05, y=0.5, font_color="#94a3b8"),
        )
        fig_donut.add_annotation(
            text=f"<b>{health['total_machines']}</b><br>Machines",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#e2e8f0"),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with col_b:
        st.markdown("## Machine Type Breakdown")
        types  = list(tb.keys())
        healths = [tb[t]["avg_health"] for t in types]
        fails   = [tb[t]["failure_rate_pct"] for t in types]

        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(
            name="Avg Health Score",
            x=types, y=healths,
            marker_color="#00d4aa",
            text=[f"{v:.1f}" for v in healths],
            textposition="outside",
        ))
        fig_bar.add_trace(go.Bar(
            name="Failure Rate %",
            x=types, y=fails,
            marker_color="#ef4444",
            text=[f"{v:.1f}%" for v in fails],
            textposition="outside",
        ))
        fig_bar.update_layout(
            **PLOTLY_THEME, height=280,
            barmode="group",
            legend=dict(font_color="#94a3b8"),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # ── Row 2: Failure modes + Model metrics ──────────────────
    col_c, col_d = st.columns(2)

    with col_c:
        st.markdown("## Failure Mode Frequency")
        modes = list(fmf.keys())
        counts = list(fmf.values())
        fig_fm = go.Figure(go.Bar(
            x=counts, y=modes, orientation="h",
            marker_color="#ef4444",
            text=counts, textposition="outside",
        ))
        fig_fm.update_layout(**PLOTLY_THEME, height=240)
        st.plotly_chart(fig_fm, use_container_width=True)

    with col_d:
        st.markdown("## Model Performance")
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Accuracy",  f"{mm['accuracy']*100:.2f}%")
        col_m2.metric("F1 Score",  f"{mm['f1_score']:.4f}")
        col_m3.metric("ROC AUC",   f"{mm['roc_auc']:.4f}")

        # Gauge chart for avg health
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=health["average_health_score"],
            number={"suffix": "/100", "font": {"color": "#00d4aa", "size": 28}},
            gauge={
                "axis":       {"range": [0, 100], "tickcolor": "#64748b"},
                "bar":        {"color": "#00d4aa"},
                "bgcolor":    "#1a1f2e",
                "bordercolor":"#2a2f40",
                "steps": [
                    {"range": [0,  40], "color": "rgba(239,68,68,.15)"},
                    {"range": [40, 70], "color": "rgba(245,158,11,.15)"},
                    {"range": [70,100], "color": "rgba(34,197,94,.15)"},
                ],
            },
            title={"text": "Average Fleet Health", "font": {"color": "#94a3b8", "size": 13}},
        ))
        fig_gauge.update_layout(**PLOTLY_THEME, height=200)
        st.plotly_chart(fig_gauge, use_container_width=True)


# ─────────────────────────────────────────────────────────────
#  PAGE: MACHINES
# ─────────────────────────────────────────────────────────────
elif page == "🖥️ Machines":
    st.title("🖥️ Machine Fleet View")

    # Filters
    fcol1, fcol2, fcol3 = st.columns([2, 2, 1])
    with fcol1:
        status_filter = st.selectbox("Filter by Status",
            ["All", "HEALTHY", "CAUTION", "WARNING", "CRITICAL"])
    with fcol2:
        type_filter = st.selectbox("Filter by Type", ["All", "H", "M", "L"])
    with fcol3:
        page_size = st.selectbox("Rows / page", [25, 50, 100], index=1)

    params = f"?limit={page_size}&offset=0"
    if status_filter != "All": params += f"&status={status_filter}"
    if type_filter   != "All": params += f"&machine_type={type_filter}"

    data = api(f"/api/machines{params}", API_BASE)
    if not data:
        st.stop()

    machines = data["machines"]
    st.caption(f"Showing {len(machines)} of {data['total']} machines")

    if machines:
        df = pd.DataFrame(machines)
        # Keep useful columns in order
        show_cols = ["machine_id", "type", "status", "health_score",
                     "failure_probability", "tool_wear", "torque",
                     "air_temp", "rotational_speed", "actual_failure", "predicted_failure"]
        df_display = df[[c for c in show_cols if c in df.columns]].copy()
        df_display["failure_probability"] = (df_display["failure_probability"] * 100).round(1).astype(str) + "%"
        df_display.columns = [c.replace("_", " ").title() for c in df_display.columns]

        st.dataframe(
            df_display,
            use_container_width=True,
            height=min(600, len(df_display) * 37 + 38),
        )

        # Distribution charts below table
        st.markdown("---")
        dc1, dc2 = st.columns(2)

        with dc1:
            st.markdown("## Health Score Distribution")
            fig_h = px.histogram(df, x="health_score", nbins=20,
                                 color_discrete_sequence=["#00d4aa"])
            fig_h.update_layout(**PLOTLY_THEME, height=220)
            st.plotly_chart(fig_h, use_container_width=True)

        with dc2:
            st.markdown("## Failure Probability Distribution")
            fig_p = px.histogram(df, x="failure_probability", nbins=20,
                                 color_discrete_sequence=["#ef4444"])
            fig_p.update_layout(**PLOTLY_THEME, height=220)
            st.plotly_chart(fig_p, use_container_width=True)


# ─────────────────────────────────────────────────────────────
#  PAGE: ALERTS
# ─────────────────────────────────────────────────────────────
elif page == "🚨 Alerts":
    st.title("🚨 Active Alerts")

    ac1, ac2 = st.columns([3, 1])
    with ac1:
        threshold = st.slider("Minimum Failure Probability", 0.0, 1.0, 0.4, 0.05)
    with ac2:
        alert_limit = st.selectbox("Max alerts", [25, 50, 100, 200], index=1)

    data = api(f"/api/alerts?min_probability={threshold}&limit={alert_limit}", API_BASE)
    if not data:
        st.stop()

    # Summary counters
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("🔴 Critical", data["critical_count"])
    a2.metric("🟡 Warning",  data["warning_count"])
    a3.metric("🟠 Caution",  data["caution_count"])
    a4.metric("Total Alerts", data["total_alerts"])

    st.markdown("---")

    if not data["alerts"]:
        st.info("✅ No machines above the selected threshold.")
        st.stop()

    alerts = data["alerts"]
    df_a = pd.DataFrame(alerts)

    # Scatter: probability vs health score coloured by status
    st.markdown("## Risk Overview")
    fig_scatter = px.scatter(
        df_a,
        x="failure_probability", y="health_score",
        color="status",
        color_discrete_map=STATUS_COLORS,
        hover_data=["machine_id", "type", "tool_wear", "torque"],
        labels={"failure_probability": "Failure Probability", "health_score": "Health Score"},
        size_max=10,
    )
    fig_scatter.update_layout(**PLOTLY_THEME, height=280)
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.markdown("## Alert List")
    for alert in alerts[:50]:
        status = alert["status"]
        color  = STATUS_COLORS.get(status, "#888")
        prob_pct = f"{alert['failure_probability']*100:.0f}%"
        with st.container():
            cols = st.columns([3, 1, 1, 2])
            with cols[0]:
                st.markdown(
                    f"**{alert['machine_id']}** &nbsp; {badge_html(status)} &nbsp; "
                    f"Type: **{alert['type']}**",
                    unsafe_allow_html=True,
                )
                if alert["maintenance_suggestions"]:
                    st.caption(alert["maintenance_suggestions"][0])
            with cols[1]:
                st.markdown(
                    f"<div style='font-size:22px;font-weight:700;color:{color};text-align:center'>"
                    f"{prob_pct}</div>",
                    unsafe_allow_html=True,
                )
            with cols[2]:
                st.caption(f"Health: **{alert['health_score']}**/100")
            with cols[3]:
                if alert.get("failure_modes"):
                    st.caption(" · ".join(alert["failure_modes"]))
            st.markdown(
                f"<hr style='margin:4px 0;border-color:{color};opacity:.3'>",
                unsafe_allow_html=True,
            )


# ─────────────────────────────────────────────────────────────
#  PAGE: LIVE PREDICT
# ─────────────────────────────────────────────────────────────
elif page == "🔮 Live Predict":
    st.title("🔮 Live Failure Prediction")
    st.caption("Enter real-time sensor values to run a prediction through the ML model.")

    with st.form("predict_form"):
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            machine_type = st.selectbox("Machine Type", ["H", "M", "L"], index=1)
            air_temp     = st.number_input("Air Temperature [K]",    value=300.0, step=0.1)
        with fc2:
            proc_temp    = st.number_input("Process Temp [K]",       value=310.0, step=0.1)
            rpm          = st.number_input("Rotational Speed [rpm]", value=1500,  step=10)
        with fc3:
            torque       = st.number_input("Torque [Nm]",            value=40.0,  step=0.1)
            tool_wear    = st.number_input("Tool Wear [min]",         value=100,   step=1)
        submitted = st.form_submit_button("▶ Run Prediction", use_container_width=True)

    if submitted:
        result = post_api("/api/predict", {
            "type": machine_type,
            "air_temperature":    float(air_temp),
            "process_temperature": float(proc_temp),
            "rotational_speed":   int(rpm),
            "torque":             float(torque),
            "tool_wear":          int(tool_wear),
        }, API_BASE)

        if result:
            prob    = result["failure_probability"]
            status  = result["status"]
            color   = STATUS_COLORS.get(status, "#888")
            pct_str = f"{prob*100:.1f}%"

            st.markdown("---")
            rc1, rc2, rc3, rc4 = st.columns(4)
            rc1.metric("Failure Probability", pct_str)
            rc2.metric("Health Score",        f"{result['health_score']}/100")
            rc3.metric("Status",              status)
            rc4.metric("Predicted Failure",   "YES" if result["predicted_failure"] else "NO")

            # Big probability gauge
            fig_g = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=prob * 100,
                number={"suffix": "%", "font": {"color": color, "size": 40}},
                delta={"reference": 40, "valueformat": ".1f", "suffix": "% vs warning threshold"},
                gauge={
                    "axis":  {"range": [0, 100], "ticksuffix": "%"},
                    "bar":   {"color": color},
                    "bgcolor": "#1a1f2e",
                    "steps": [
                        {"range": [0, 20],  "color": "rgba(34,197,94,.1)"},
                        {"range": [20, 40], "color": "rgba(249,115,22,.1)"},
                        {"range": [40, 70], "color": "rgba(245,158,11,.1)"},
                        {"range": [70,100], "color": "rgba(239,68,68,.15)"},
                    ],
                    "threshold": {"line": {"color": color, "width": 3}, "value": prob*100},
                },
                title={"text": "Failure Probability", "font": {"color": "#94a3b8"}},
            ))
            fig_g.update_layout(**PLOTLY_THEME, height=300)
            st.plotly_chart(fig_g, use_container_width=True)

            # Two columns: failure modes + suggestions
            mc1, mc2 = st.columns(2)
            with mc1:
                st.markdown("### 🔴 Active Failure Modes")
                if result["failure_modes"]:
                    for fm in result["failure_modes"]:
                        st.error(fm)
                else:
                    st.success("No active failure modes detected")

            with mc2:
                st.markdown("### 🔧 Maintenance Recommendations")
                for s in result["maintenance_suggestions"]:
                    if "URGENT" in s or "CRITICAL" in s:
                        st.error(s)
                    elif "Schedule" in s or "Verify" in s or "Inspect" in s:
                        st.warning(s)
                    else:
                        st.info(s)

            # Derived sensor values
            st.markdown("### 📡 Derived Sensor Values")
            sd = result["sensor_data"]
            sc1, sc2, sc3, sc4 = st.columns(4)
            sc1.metric("Temp Diff",  f"{sd.get('temp_diff', 0):.2f} K")
            sc2.metric("Power",      f"{sd.get('power', 0):.3f}")
            sc3.metric("Torque",     f"{sd.get('torque', 0):.1f} Nm")
            sc4.metric("Tool Wear",  f"{sd.get('tool_wear', 0)} min")


# ─────────────────────────────────────────────────────────────
#  PAGE: SENSORS
# ─────────────────────────────────────────────────────────────
elif page == "📡 Sensors":
    st.title("📡 Sensor Analytics")

    sensor_data = fetch_sensors(API_BASE)
    if not sensor_data:
        st.stop()

    SENSOR_NAMES = [
        "Torque [Nm]", "Air temperature [K]", "Process temperature [K]",
        "Rotational speed [rpm]", "Tool wear [min]", "power", "temp_diff",
    ]

    # ── Time-series ───────────────────────────────────────────
    st.markdown("## Sensor Time-Series")
    ts_col1, ts_col2 = st.columns([3, 1])
    with ts_col2:
        selected_sensor = st.selectbox("Sensor", SENSOR_NAMES)

    @st.cache_data(ttl=30)
    def fetch_ts(sensor, base):
        return api(f"/api/sensors/timeseries?sensor={requests.utils.quote(sensor)}&n=300", base)

    ts_data = fetch_ts(selected_sensor, API_BASE)
    if ts_data:
        values   = ts_data["values"]
        failures = ts_data["failures"]
        idx_arr  = list(range(len(values)))

        fig_ts = go.Figure()
        fig_ts.add_trace(go.Scatter(
            x=idx_arr, y=values,
            mode="lines",
            name=selected_sensor,
            line=dict(color="#00d4aa", width=1.5),
            fill="tozeroy", fillcolor="rgba(0,212,170,0.05)",
        ))
        # Failure markers
        fail_idx = [i for i, f in enumerate(failures) if f]
        fail_val = [values[i] for i in fail_idx]
        if fail_idx:
            fig_ts.add_trace(go.Scatter(
                x=fail_idx, y=fail_val,
                mode="markers", name="Failure",
                marker=dict(color="#ef4444", size=5, symbol="circle"),
            ))
        fig_ts.update_layout(
            **PLOTLY_THEME, height=280,
            xaxis_title="Sample Index",
            yaxis_title=selected_sensor,
            legend=dict(font_color="#94a3b8"),
        )
        with ts_col1:
            st.plotly_chart(fig_ts, use_container_width=True)

    st.markdown("---")

    # ── Stats + Correlation ───────────────────────────────────
    sc1, sc2 = st.columns(2)

    with sc1:
        st.markdown("## Sensor Statistics")
        stats = sensor_data["sensor_statistics"]
        rows  = []
        for col, v in stats.items():
            rows.append({
                "Sensor": col, "Mean": v["mean"], "Std": v["std"],
                "Min": v["min"], "Max": v["max"],
                "P25": v["p25"], "P75": v["p75"],
            })
        st.dataframe(pd.DataFrame(rows).set_index("Sensor"),
                     use_container_width=True, height=280)

    with sc2:
        st.markdown("## Correlation with Failure")
        corr = sensor_data["correlation_with_failure"]
        sensors_sorted = sorted(corr.items(), key=lambda x: abs(x[1]), reverse=True)
        names = [k for k, _ in sensors_sorted]
        vals  = [v for _, v in sensors_sorted]
        fig_corr = go.Figure(go.Bar(
            x=vals, y=names, orientation="h",
            marker_color=["#ef4444" if v > 0 else "#5b8cff" for v in vals],
            text=[f"{v:+.4f}" for v in vals], textposition="outside",
        ))
        fig_corr.update_layout(**PLOTLY_THEME, height=280)
        st.plotly_chart(fig_corr, use_container_width=True)

    # ── Histograms ────────────────────────────────────────────
    st.markdown("---")
    st.markdown("## Sensor Value Distributions")
    hists = sensor_data["histograms"]
    sensor_keys = list(hists.keys())
    cols = st.columns(min(4, len(sensor_keys)))
    for i, skey in enumerate(sensor_keys[:4]):
        h = hists[skey]
        midpoints = [(h["bin_edges"][j] + h["bin_edges"][j+1]) / 2
                     for j in range(len(h["counts"]))]
        fig_hist = go.Figure(go.Bar(
            x=midpoints, y=h["counts"],
            marker_color="#5b8cff",
        ))
        fig_hist.update_layout(**PLOTLY_THEME, height=160,
                               title=dict(text=skey[:20], font_size=10))
        with cols[i % 4]:
            st.plotly_chart(fig_hist, use_container_width=True)


# ─────────────────────────────────────────────────────────────
#  PAGE: MODEL INFO
# ─────────────────────────────────────────────────────────────
elif page == "🧠 Model Info":
    st.title("🧠 Model Information & Performance")

    model_data  = fetch_model(API_BASE)
    dataset_data = fetch_dataset(API_BASE)
    if not model_data or not dataset_data:
        st.stop()

    mm = model_data["metrics"]

    # Top metrics
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Accuracy",       f"{mm['accuracy']*100:.2f}%")
    m2.metric("F1 Score",       f"{mm['f1_score']:.4f}")
    m3.metric("ROC AUC",        f"{mm['roc_auc']:.4f}")
    m4.metric("Train Samples",  f"{mm['train_samples']:,}")
    m5.metric("Test Samples",   f"{mm['test_samples']:,}")

    st.markdown("---")
    col1, col2 = st.columns(2)

    # ── Feature Importances ───────────────────────────────────
    with col1:
        st.markdown("## Feature Importances")
        fi = mm["feature_importances"]
        fi_sorted = sorted(fi.items(), key=lambda x: x[1], reverse=True)
        feat_names = [k for k, _ in fi_sorted]
        feat_vals  = [v for _, v in fi_sorted]

        fig_fi = go.Figure(go.Bar(
            x=feat_vals, y=feat_names, orientation="h",
            marker=dict(
                color=feat_vals,
                colorscale=[[0, "#1a1f2e"], [1, "#00d4aa"]],
            ),
            text=[f"{v:.4f}" for v in feat_vals],
            textposition="outside",
        ))
        fig_fi.update_layout(**PLOTLY_THEME, height=320)
        st.plotly_chart(fig_fi, use_container_width=True)

    # ── Confusion Matrix ──────────────────────────────────────
    with col2:
        st.markdown("## Confusion Matrix")
        cm = mm["confusion_matrix"]
        cm_labels = [["True Neg (TN)", "False Pos (FP)"],
                     ["False Neg (FN)", "True Pos (TP)"]]
        cm_vals = [[cm[0][0], cm[0][1]], [cm[1][0], cm[1][1]]]

        fig_cm = go.Figure(go.Heatmap(
            z=cm_vals,
            text=[[f"<b>{cm_vals[r][c]}</b><br><small>{cm_labels[r][c]}</small>"
                   for c in range(2)] for r in range(2)],
            texttemplate="%{text}",
            textfont=dict(size=14),
            colorscale=[[0, "#1a1f2e"], [0.5, "#00d4aa55"], [1, "#00d4aa"]],
            showscale=False,
            xgap=3, ygap=3,
        ))
        fig_cm.update_layout(
            **PLOTLY_THEME, height=320,
            xaxis=dict(tickvals=[0, 1], ticktext=["Pred: No Fail", "Pred: Fail"],
                       title="Predicted", tickfont_color="#94a3b8"),
            yaxis=dict(tickvals=[0, 1], ticktext=["True: No Fail", "True: Fail"],
                       title="Actual", tickfont_color="#94a3b8"),
        )
        st.plotly_chart(fig_cm, use_container_width=True)

    st.markdown("---")
    col3, col4 = st.columns(2)

    # ── Dataset Stats ─────────────────────────────────────────
    with col3:
        st.markdown("## Dataset Statistics")
        ds = dataset_data
        rows = [
            ("Raw Rows",       f"{ds['raw_rows']:,}"),
            ("Clean Rows",     f"{ds['clean_rows']:,}"),
            ("Removed Rows",   f"{ds['removed_rows']:,}"),
            ("Failure Rate",   f"{ds['failure_rate_pct']}%"),
        ]
        for mt_name, mt_val in ds.get("machine_types", {}).items():
            rows.append((f"Type {mt_name} Machines", f"{mt_val:,}"))
        for cls, cnt in ds.get("class_distribution", {}).items():
            rows.append((f"Class {cls}", f"{cnt:,}"))
        st.table(pd.DataFrame(rows, columns=["Metric", "Value"]).set_index("Metric"))

    # ── Model Config ──────────────────────────────────────────
    with col4:
        st.markdown("## Model Configuration")
        cfg = [
            ("Algorithm",   model_data["model_type"]),
            ("Estimators",  str(model_data["n_estimators"])),
            ("Features",    str(len(model_data["features"]))),
            ("Train Split", "80%"),
            ("Stratified",  "Yes"),
            ("Class Weight","balanced"),
        ]
        st.table(pd.DataFrame(cfg, columns=["Parameter", "Value"]).set_index("Parameter"))

        st.markdown("---")
        if st.button("↺ Retrain Model"):
            with st.spinner("Training model… this may take 30–60 seconds"):
                result = post_api("/api/model/retrain", {}, API_BASE)
                if result:
                    st.success(
                        f"✅ Model retrained — "
                        f"Accuracy: {result['metrics']['accuracy']*100:.2f}% | "
                        f"AUC: {result['metrics']['roc_auc']:.4f}"
                    )
                    st.cache_data.clear()
                    st.rerun()