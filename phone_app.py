"""
Phone Upgrade Advisor - Streamlit Dashboard
Run: streamlit run phone_app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="Phone Upgrade Advisor",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main { background-color: #0a0a1a; }
    h1 { color: #FFD700; text-align: center; }
    .score-card {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        border-radius: 16px; padding: 1.5rem;
        text-align: center; border: 2px solid #FFD700;
    }
    .spec-card {
        background: #0d0d20; border-radius: 10px;
        padding: 1rem; margin: 0.3rem 0;
        border-left: 3px solid #4C72B0;
    }
</style>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────
USD_TO_SAR = 3.75

PHONES = {
    "iPhone 13":        {"camera_mp": 12,  "battery_mah": 3227, "ram_gb": 4,  "storage_gb": 128, "cpu_score": 730,  "price_usd": 599,  "brand": "Apple",   "year": 2021},
    "iPhone 14":        {"camera_mp": 12,  "battery_mah": 3279, "ram_gb": 6,  "storage_gb": 128, "cpu_score": 780,  "price_usd": 699,  "brand": "Apple",   "year": 2022},
    "iPhone 15":        {"camera_mp": 48,  "battery_mah": 3349, "ram_gb": 6,  "storage_gb": 128, "cpu_score": 870,  "price_usd": 799,  "brand": "Apple",   "year": 2023},
    "iPhone 16":        {"camera_mp": 48,  "battery_mah": 3561, "ram_gb": 8,  "storage_gb": 128, "cpu_score": 950,  "price_usd": 799,  "brand": "Apple",   "year": 2024},
    "iPhone 16 Pro":    {"camera_mp": 48,  "battery_mah": 3582, "ram_gb": 8,  "storage_gb": 256, "cpu_score": 1000, "price_usd": 999,  "brand": "Apple",   "year": 2024},
    "Samsung S23":      {"camera_mp": 50,  "battery_mah": 3900, "ram_gb": 8,  "storage_gb": 128, "cpu_score": 820,  "price_usd": 799,  "brand": "Samsung", "year": 2023},
    "Samsung S24":      {"camera_mp": 50,  "battery_mah": 4000, "ram_gb": 8,  "storage_gb": 128, "cpu_score": 900,  "price_usd": 799,  "brand": "Samsung", "year": 2024},
    "Samsung S25":      {"camera_mp": 50,  "battery_mah": 4000, "ram_gb": 12, "storage_gb": 128, "cpu_score": 980,  "price_usd": 799,  "brand": "Samsung", "year": 2025},
    "Samsung S25 Ultra":{"camera_mp": 200, "battery_mah": 5000, "ram_gb": 12, "storage_gb": 256, "cpu_score": 1050, "price_usd": 1299, "brand": "Samsung", "year": 2025},
    "Google Pixel 8":   {"camera_mp": 50,  "battery_mah": 4575, "ram_gb": 8,  "storage_gb": 128, "cpu_score": 840,  "price_usd": 699,  "brand": "Google",  "year": 2023},
    "Google Pixel 9":   {"camera_mp": 50,  "battery_mah": 4700, "ram_gb": 12, "storage_gb": 128, "cpu_score": 920,  "price_usd": 799,  "brand": "Google",  "year": 2024},
    "Xiaomi 14":        {"camera_mp": 50,  "battery_mah": 4610, "ram_gb": 12, "storage_gb": 256, "cpu_score": 960,  "price_usd": 699,  "brand": "Xiaomi",  "year": 2024},
    "Xiaomi 15":        {"camera_mp": 50,  "battery_mah": 5240, "ram_gb": 12, "storage_gb": 256, "cpu_score": 1020, "price_usd": 749,  "brand": "Xiaomi",  "year": 2025},
    "OnePlus 13":       {"camera_mp": 50,  "battery_mah": 6000, "ram_gb": 12, "storage_gb": 256, "cpu_score": 970,  "price_usd": 899,  "brand": "OnePlus", "year": 2025},
}

WEIGHTS = {
    "cpu_score":   0.30,
    "camera_mp":   0.25,
    "battery_mah": 0.25,
    "ram_gb":      0.15,
    "storage_gb":  0.05,
}

SPEC_LABELS = {
    "cpu_score":   "Processor",
    "camera_mp":   "Camera (MP)",
    "battery_mah": "Battery (mAh)",
    "ram_gb":      "RAM (GB)",
    "storage_gb":  "Storage (GB)",
}

def calculate_score(curr_name, new_name):
    curr = PHONES[curr_name]
    new  = PHONES[new_name]
    improvements = {}
    total = 0
    for spec, w in WEIGHTS.items():
        old, nw = curr[spec], new[spec]
        chg = (nw - old) / old * 100 if old > 0 else 0
        chg = max(-100, min(100, chg))
        improvements[spec] = chg
        total += max(0, chg) * w
    score = min(100, total)
    diff_usd = new["price_usd"] - curr["price_usd"]
    if diff_usd > 300:   score *= 0.80
    elif diff_usd > 150: score *= 0.90
    return {
        "score": round(score, 1),
        "improvements": improvements,
        "diff_usd": diff_usd,
        "diff_sar": diff_usd * USD_TO_SAR,
        "curr": curr, "new": new,
    }

# ── Header ────────────────────────────────────────────────────
st.markdown("<h1>📱 Phone Upgrade Advisor</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:#aaa'>Is your upgrade worth it? — Weighted Scoring System</p>", unsafe_allow_html=True)
st.markdown("<hr style='border-color:#FFD700'>", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📱 Select Phones")
    phone_list = list(PHONES.keys())

    current_phone = st.selectbox(
        "Your Current Phone",
        phone_list,
        index=phone_list.index("iPhone 15")
    )
    new_phone = st.selectbox(
        "Phone You Want",
        phone_list,
        index=phone_list.index("iPhone 16")
    )

    st.markdown("---")
    st.markdown("### 💱 Exchange Rate")
    usd_rate = st.number_input("1 USD = ? SAR", value=3.75, step=0.01)
    USD_TO_SAR = usd_rate

    st.markdown("---")
    st.markdown("### ⚖️ Adjust Weights")
    st.caption("What matters most to you?")
    w_cpu = st.slider("Processor", 0, 100, 30)
    w_cam = st.slider("Camera",    0, 100, 25)
    w_bat = st.slider("Battery",   0, 100, 25)
    w_ram = st.slider("RAM",       0, 100, 15)
    w_sto = st.slider("Storage",   0, 100,  5)
    total_w = w_cpu + w_cam + w_bat + w_ram + w_sto
    if total_w > 0:
        WEIGHTS["cpu_score"]   = w_cpu / total_w
        WEIGHTS["camera_mp"]   = w_cam / total_w
        WEIGHTS["battery_mah"] = w_bat / total_w
        WEIGHTS["ram_gb"]      = w_ram / total_w
        WEIGHTS["storage_gb"]  = w_sto / total_w

# ── Guard ─────────────────────────────────────────────────────
if current_phone == new_phone:
    st.warning("Please select two different phones.")
    st.stop()

result = calculate_score(current_phone, new_phone)
score  = result["score"]

# ── Score color ───────────────────────────────────────────────
if score >= 40:
    score_color = "#2ea84a"
    verdict     = "Worth Upgrading!"
    verdict_ar  = "يستاهل الترقية!"
elif score >= 20:
    score_color = "#FF9500"
    verdict     = "Wait for Next Gen"
    verdict_ar  = "انتظر جيل قادم"
else:
    score_color = "#FF3B30"
    verdict     = "Not Worth It Now"
    verdict_ar  = "ما يستاهل الحين"

# ── Top row: 4 metric cards ───────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div style='background:#1a1a2e;border:2px solid {score_color};
    border-radius:12px;padding:1rem;text-align:center'>
    <div style='font-size:2.8rem;font-weight:bold;color:{score_color}'>{score}</div>
    <div style='color:#aaa;font-size:0.85rem'>Upgrade Score / 100</div>
    <div style='color:{score_color};font-weight:bold;margin-top:0.3rem'>{verdict_ar}</div>
    </div>""", unsafe_allow_html=True)

diff_usd = result["diff_usd"]
diff_sar = result["diff_sar"]
price_color = "#FF3B30" if diff_usd > 0 else "#2ea84a"
sign = "+" if diff_usd >= 0 else ""

with c2:
    st.markdown(f"""
    <div style='background:#1a1a2e;border:2px solid {price_color};
    border-radius:12px;padding:1rem;text-align:center'>
    <div style='font-size:2rem;font-weight:bold;color:{price_color}'>{sign}{diff_usd:.0f}$</div>
    <div style='color:{price_color};font-size:1rem'>{sign}{diff_sar:.0f} SAR</div>
    <div style='color:#aaa;font-size:0.85rem'>Price Difference</div>
    </div>""", unsafe_allow_html=True)

with c3:
    curr_price_sar = result["curr"]["price_usd"] * USD_TO_SAR
    st.markdown(f"""
    <div style='background:#1a1a2e;border:2px solid #4C72B0;
    border-radius:12px;padding:1rem;text-align:center'>
    <div style='font-size:1.3rem;font-weight:bold;color:#4C72B0'>{current_phone}</div>
    <div style='color:#fff;font-size:1.5rem'>{result["curr"]["price_usd"]}$</div>
    <div style='color:#aaa;font-size:0.85rem'>{curr_price_sar:.0f} SAR</div>
    </div>""", unsafe_allow_html=True)

with c4:
    new_price_sar = result["new"]["price_usd"] * USD_TO_SAR
    st.markdown(f"""
    <div style='background:#1a1a2e;border:2px solid #FFD700;
    border-radius:12px;padding:1rem;text-align:center'>
    <div style='font-size:1.3rem;font-weight:bold;color:#FFD700'>{new_phone}</div>
    <div style='color:#fff;font-size:1.5rem'>{result["new"]["price_usd"]}$</div>
    <div style='color:#aaa;font-size:0.85rem'>{new_price_sar:.0f} SAR</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts row ────────────────────────────────────────────────
col_left, col_right = st.columns([3, 2])

with col_left:
    st.markdown("### 📊 Spec Comparison")

    specs  = list(SPEC_LABELS.values())
    c_vals = [result["curr"][s] for s in WEIGHTS.keys()]
    n_vals = [result["new"][s]  for s in WEIGHTS.keys()]
    maxv   = [max(c, n) for c, n in zip(c_vals, n_vals)]
    c_norm = [c/m*100 if m else 0 for c, m in zip(c_vals, maxv)]
    n_norm = [n/m*100 if m else 0 for n, m in zip(n_vals, maxv)]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name=current_phone, y=specs, x=c_norm,
        orientation='h', marker_color='#4C72B0',
        text=[str(v) for v in c_vals], textposition='inside',
        hovertemplate='%{text}<extra>' + current_phone + '</extra>'
    ))
    fig.add_trace(go.Bar(
        name=new_phone, y=specs, x=n_norm,
        orientation='h', marker_color='#FFD700',
        text=[str(v) for v in n_vals], textposition='inside',
        hovertemplate='%{text}<extra>' + new_phone + '</extra>'
    ))
    fig.update_layout(
        barmode='group',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(13,13,32,0.8)',
        font=dict(color='white'),
        legend=dict(bgcolor='#1a1a2e', font=dict(color='white')),
        xaxis=dict(title='Relative Score (%)', gridcolor='#222', color='white'),
        yaxis=dict(color='white'),
        height=320,
        margin=dict(l=10, r=20, t=10, b=40)
    )
    st.plotly_chart(fig, use_container_width=True)

with col_right:
    st.markdown("### 📈 Improvement per Spec")

    imp_vals  = [result["improvements"][s] for s in WEIGHTS.keys()]
    bar_colors = ['#2ea84a' if v > 0 else ('#FF3B30' if v < 0 else '#888') for v in imp_vals]

    fig2 = go.Figure(go.Bar(
        x=specs, y=imp_vals,
        marker_color=bar_colors,
        text=[f"{v:+.1f}%" for v in imp_vals],
        textposition='outside',
        hovertemplate='%{x}: %{y:+.1f}%<extra></extra>'
    ))
    fig2.add_hline(y=0, line_color='#555', line_width=1)
    fig2.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(13,13,32,0.8)',
        font=dict(color='white'),
        yaxis=dict(title='Change (%)', gridcolor='#222', color='white', zeroline=False),
        xaxis=dict(color='white', tickangle=-20),
        height=320,
        margin=dict(l=10, r=20, t=30, b=60)
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── Full specs table ──────────────────────────────────────────
st.markdown("### 🔍 Full Specs")
specs_data = []
for spec, label in SPEC_LABELS.items():
    cv = result["curr"][spec]
    nv = result["new"][spec]
    chg = result["improvements"][spec]
    arrow = "↑" if chg > 0 else ("↓" if chg < 0 else "→")
    specs_data.append({
        "Spec": label,
        "Weight": f"{WEIGHTS[spec]:.0%}",
        current_phone: cv,
        new_phone: nv,
        "Change": f"{arrow} {chg:+.1f}%"
    })

tbl = pd.DataFrame(specs_data)
st.dataframe(tbl, use_container_width=True, hide_index=True)

# ── All upgrades heatmap ──────────────────────────────────────
with st.expander("🗺️ All Possible Upgrades — Heatmap"):
    phone_names = list(PHONES.keys())
    matrix = np.zeros((len(phone_names), len(phone_names)))
    for i, a in enumerate(phone_names):
        for j, b in enumerate(phone_names):
            if i != j:
                matrix[i][j] = calculate_score(a, b)["score"]

    fig3 = go.Figure(go.Heatmap(
        z=matrix, x=phone_names, y=phone_names,
        colorscale=[[0,'#FF3B30'],[0.4,'#FF9500'],[1,'#2ea84a']],
        zmin=0, zmax=60,
        text=[[f"{v:.0f}" if v > 0 else "" for v in row] for row in matrix],
        texttemplate="%{text}",
        hovertemplate='%{y} → %{x}: %{z:.1f}<extra></extra>'
    ))
    fig3.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white', size=9),
        xaxis=dict(tickangle=-45, color='white'),
        yaxis=dict(color='white'),
        height=500,
        margin=dict(l=10, r=10, t=20, b=80)
    )
    st.plotly_chart(fig3, use_container_width=True)
    st.caption("Green = worth upgrading | Orange = wait | Red = not worth it")

# ── Footer ────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<p style='text-align:center;color:#444;font-size:0.8rem'>
Phone Upgrade Advisor &nbsp;·&nbsp; Python + Streamlit &nbsp;·&nbsp;
Prices in USD & SAR &nbsp;·&nbsp;
<a href='https://github.com/TalalXw' style='color:#4C72B0'>GitHub</a>
</p>""", unsafe_allow_html=True)
