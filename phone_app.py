"""
Phone Upgrade Advisor - Streamlit Dashboard
Run: streamlit run phone_app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Phone Upgrade Advisor", page_icon="", layout="wide")

st.markdown("""
<style>
.main{background-color:#0a0a1a}
h1{color:#FFD700;text-align:center}
</style>""", unsafe_allow_html=True)

USD_TO_SAR = 3.75

PHONES = {
    "iPhone 13":                    {"camera_mp":12,  "battery_mah":3227,"ram_gb":4, "storage_gb":128,"cpu_score":730, "price_usd":599, "brand":"Apple",  "year":2021},
    "iPhone 14":                    {"camera_mp":12,  "battery_mah":3279,"ram_gb":6, "storage_gb":128,"cpu_score":780, "price_usd":699, "brand":"Apple",  "year":2022},
    "iPhone 15":                    {"camera_mp":48,  "battery_mah":3349,"ram_gb":6, "storage_gb":128,"cpu_score":870, "price_usd":799, "brand":"Apple",  "year":2023},
    "iPhone 16":                    {"camera_mp":48,  "battery_mah":3561,"ram_gb":8, "storage_gb":128,"cpu_score":950, "price_usd":799, "brand":"Apple",  "year":2024},
    "iPhone 16 Pro":                {"camera_mp":48,  "battery_mah":3582,"ram_gb":8, "storage_gb":256,"cpu_score":1000,"price_usd":999, "brand":"Apple",  "year":2024},
    "iPhone 16 Pro Max":            {"camera_mp":48,  "battery_mah":4685,"ram_gb":8, "storage_gb":256,"cpu_score":1000,"price_usd":1199,"brand":"Apple",  "year":2024},
    "iPhone 17 (Expected)":         {"camera_mp":48,  "battery_mah":3800,"ram_gb":8, "storage_gb":128,"cpu_score":1080,"price_usd":799, "brand":"Apple",  "year":2025},
    "iPhone 17 Pro Max (Expected)": {"camera_mp":48,  "battery_mah":5000,"ram_gb":12,"storage_gb":256,"cpu_score":1120,"price_usd":1299,"brand":"Apple",  "year":2025},
    "Samsung S23":                  {"camera_mp":50,  "battery_mah":3900,"ram_gb":8, "storage_gb":128,"cpu_score":820, "price_usd":799, "brand":"Samsung","year":2023},
    "Samsung S24":                  {"camera_mp":50,  "battery_mah":4000,"ram_gb":8, "storage_gb":128,"cpu_score":900, "price_usd":799, "brand":"Samsung","year":2024},
    "Samsung S25":                  {"camera_mp":50,  "battery_mah":4000,"ram_gb":12,"storage_gb":128,"cpu_score":980, "price_usd":799, "brand":"Samsung","year":2025},
    "Samsung S25+":                 {"camera_mp":50,  "battery_mah":4900,"ram_gb":12,"storage_gb":256,"cpu_score":980, "price_usd":999, "brand":"Samsung","year":2025},
    "Samsung S25 Ultra":            {"camera_mp":200, "battery_mah":5000,"ram_gb":12,"storage_gb":256,"cpu_score":1050,"price_usd":1299,"brand":"Samsung","year":2025},
    "Samsung S26 (Expected)":       {"camera_mp":50,  "battery_mah":4100,"ram_gb":12,"storage_gb":128,"cpu_score":1100,"price_usd":799, "brand":"Samsung","year":2026},
    "Samsung S26 Ultra (Expected)": {"camera_mp":200, "battery_mah":5100,"ram_gb":16,"storage_gb":256,"cpu_score":1150,"price_usd":1299,"brand":"Samsung","year":2026},
    "Google Pixel 8":               {"camera_mp":50,  "battery_mah":4575,"ram_gb":8, "storage_gb":128,"cpu_score":840, "price_usd":699, "brand":"Google", "year":2023},
    "Google Pixel 9":               {"camera_mp":50,  "battery_mah":4700,"ram_gb":12,"storage_gb":128,"cpu_score":920, "price_usd":799, "brand":"Google", "year":2024},
    "Xiaomi 14":                    {"camera_mp":50,  "battery_mah":4610,"ram_gb":12,"storage_gb":256,"cpu_score":960, "price_usd":699, "brand":"Xiaomi", "year":2024},
    "Xiaomi 15":                    {"camera_mp":50,  "battery_mah":5240,"ram_gb":12,"storage_gb":256,"cpu_score":1020,"price_usd":749, "brand":"Xiaomi", "year":2025},
    "OnePlus 13":                   {"camera_mp":50,  "battery_mah":6000,"ram_gb":12,"storage_gb":256,"cpu_score":970, "price_usd":899, "brand":"OnePlus","year":2025},
    "Huawei Pura 70":               {"camera_mp":50,  "battery_mah":5000,"ram_gb":12,"storage_gb":256,"cpu_score":850, "price_usd":699, "brand":"Huawei", "year":2024},
    "Huawei Mate 60 Pro":           {"camera_mp":50,  "battery_mah":5000,"ram_gb":12,"storage_gb":512,"cpu_score":900, "price_usd":1099,"brand":"Huawei", "year":2024},
    "OPPO Find X8":                 {"camera_mp":50,  "battery_mah":5630,"ram_gb":12,"storage_gb":256,"cpu_score":960, "price_usd":699, "brand":"OPPO",   "year":2024},
    "OPPO Find X8 Pro":             {"camera_mp":50,  "battery_mah":5910,"ram_gb":16,"storage_gb":256,"cpu_score":980, "price_usd":899, "brand":"OPPO",   "year":2024},
    "OPPO Find X8 Ultra":           {"camera_mp":50,  "battery_mah":6000,"ram_gb":16,"storage_gb":512,"cpu_score":1000,"price_usd":1099,"brand":"OPPO",   "year":2025},
}

WEIGHTS = {"cpu_score":0.30,"camera_mp":0.25,"battery_mah":0.25,"ram_gb":0.15,"storage_gb":0.05}
SPEC_LABELS = {"cpu_score":"Processor","camera_mp":"Camera (MP)","battery_mah":"Battery (mAh)","ram_gb":"RAM (GB)","storage_gb":"Storage (GB)"}

def calculate_score(curr_name, new_name, weights=None):
    if weights is None:
        weights = WEIGHTS
    curr = PHONES[curr_name]
    new  = PHONES[new_name]
    improvements = {}
    total = 0
    for spec, w in weights.items():
        old, nw = curr[spec], new[spec]
        chg = (nw - old) / old * 100 if old > 0 else 0
        chg = max(-100, min(100, chg))
        improvements[spec] = chg
        total += max(0, chg) * w
    score = min(100, total)
    diff_usd = new["price_usd"] - curr["price_usd"]
    if diff_usd > 300:   score *= 0.80
    elif diff_usd > 150: score *= 0.90
    return {"score":round(score,1),"improvements":improvements,
            "diff_usd":diff_usd,"diff_sar":diff_usd*USD_TO_SAR,
            "curr":curr,"new":new}

# Header
st.markdown("<h1>Phone Upgrade Advisor</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:#aaa'>Is your upgrade worth it? USD & SAR prices</p>", unsafe_allow_html=True)
st.markdown("<hr style='border-color:#FFD700'>", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### Select Phones")
    phone_list = list(PHONES.keys())
    current_phone = st.selectbox("Your Current Phone", phone_list, index=phone_list.index("iPhone 15"))
    new_phone     = st.selectbox("Phone You Want",     phone_list, index=phone_list.index("iPhone 16"))
    st.markdown("---")
    usd_rate = st.number_input("1 USD = ? SAR", value=3.75, step=0.01)
    st.markdown("---")
    st.markdown("### Adjust Weights")
    w_cpu = st.slider("Processor", 0, 100, 30)
    w_cam = st.slider("Camera",    0, 100, 25)
    w_bat = st.slider("Battery",   0, 100, 25)
    w_ram = st.slider("RAM",       0, 100, 15)
    w_sto = st.slider("Storage",   0, 100,  5)
    total_w = w_cpu + w_cam + w_bat + w_ram + w_sto or 1
    custom_weights = {
        "cpu_score":   w_cpu/total_w,
        "camera_mp":   w_cam/total_w,
        "battery_mah": w_bat/total_w,
        "ram_gb":      w_ram/total_w,
        "storage_gb":  w_sto/total_w,
    }

if current_phone == new_phone:
    st.warning("Please select two different phones.")
    st.stop()

result = calculate_score(current_phone, new_phone, custom_weights)
score  = result["score"]

if score >= 40:
    sc = "#2ea84a"; verdict_ar = "Worth It!"
elif score >= 20:
    sc = "#FF9500"; verdict_ar = "Wait"
else:
    sc = "#FF3B30"; verdict_ar = "Skip"

diff_usd = result["diff_usd"]
diff_sar = diff_usd * usd_rate
sign = "+" if diff_usd >= 0 else ""
pc = "#FF3B30" if diff_usd > 0 else "#2ea84a"

# Metric cards
c1, c2, c3, c4 = st.columns(4)
card_data = [
    (c1, str(score)+"/100", verdict_ar, sc),
    (c2, sign+str(int(diff_usd))+"$", sign+str(int(diff_sar))+" SAR", pc),
    (c3, str(result['curr']['price_usd'])+"$", str(int(result['curr']['price_usd']*usd_rate))+" SAR", "#4C72B0"),
    (c4, str(result['new']['price_usd'])+"$",  str(int(result['new']['price_usd']*usd_rate))+" SAR",  "#FFD700"),
]
labels_for_cards = [verdict_ar, "Price Diff", current_phone, new_phone]
for col, val, label, color in card_data:
    col.markdown(
        "<div style='background:#1a1a2e;border:2px solid "+color+";border-radius:12px;"
        "padding:1rem;text-align:center'>"
        "<div style='font-size:2rem;font-weight:bold;color:"+color+"'>"+val+"</div>"
        "<div style='color:#aaa;font-size:0.8rem'>"+label+"</div>"
        "</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Charts
col_l, col_r = st.columns([3, 2])

with col_l:
    st.markdown("### Spec Comparison")
    specs  = list(SPEC_LABELS.values())
    c_vals = [result["curr"][s] for s in WEIGHTS]
    n_vals = [result["new"][s]  for s in WEIGHTS]
    maxv   = [max(c,n) for c,n in zip(c_vals,n_vals)]
    c_norm = [c/m*100 if m else 0 for c,m in zip(c_vals,maxv)]
    n_norm = [n/m*100 if m else 0 for n,m in zip(n_vals,maxv)]
    fig = go.Figure()
    fig.add_trace(go.Bar(name=current_phone, y=specs, x=c_norm, orientation='h',
                         marker_color='#4C72B0', text=[str(v) for v in c_vals], textposition='inside'))
    fig.add_trace(go.Bar(name=new_phone, y=specs, x=n_norm, orientation='h',
                         marker_color='#FFD700', text=[str(v) for v in n_vals], textposition='inside'))
    fig.update_layout(barmode='group', paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(13,13,32,0.8)', font=dict(color='white'),
                      legend=dict(bgcolor='#1a1a2e', font=dict(color='white')),
                      xaxis=dict(gridcolor='#222',color='white'),
                      yaxis=dict(color='white'), height=300,
                      margin=dict(l=10,r=20,t=10,b=30))
    st.plotly_chart(fig, use_container_width=True)

with col_r:
    st.markdown("### Improvement %")
    imp_vals   = [result["improvements"][s] for s in WEIGHTS]
    bar_colors = ['#2ea84a' if v>0 else ('#FF3B30' if v<0 else '#888') for v in imp_vals]
    fig2 = go.Figure(go.Bar(x=specs, y=imp_vals, marker_color=bar_colors,
                            text=["{:+.1f}%".format(v) for v in imp_vals], textposition='outside'))
    fig2.add_hline(y=0, line_color='#555')
    fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(13,13,32,0.8)',
                       font=dict(color='white'),
                       yaxis=dict(gridcolor='#222',color='white'),
                       xaxis=dict(color='white',tickangle=-20),
                       height=300, margin=dict(l=10,r=20,t=30,b=60))
    st.plotly_chart(fig2, use_container_width=True)

# Full specs table
st.markdown("### Full Specs")
rows = []
for spec, label in SPEC_LABELS.items():
    cv  = result["curr"][spec]
    nv  = result["new"][spec]
    chg = result["improvements"][spec]
    rows.append({"Spec":label,
                 "Weight":"{:.0%}".format(custom_weights[spec]),
                 current_phone:cv,
                 new_phone:nv,
                 "Change":"{:+.1f}%".format(chg)})
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# All upgrades heatmap
with st.expander("All Upgrades Heatmap"):
    names = list(PHONES.keys())
    matrix = [[calculate_score(a,b)["score"] if a!=b else 0 for b in names] for a in names]
    fig3 = go.Figure(go.Heatmap(z=matrix, x=names, y=names,
                                colorscale=[[0,'#FF3B30'],[0.4,'#FF9500'],[1,'#2ea84a']],
                                zmin=0, zmax=60,
                                hovertemplate='%{y} to %{x}: %{z:.1f}<extra></extra>'))
    fig3.update_layout(paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white',size=8),
                       xaxis=dict(tickangle=-45,color='white'),
                       yaxis=dict(color='white'), height=600,
                       margin=dict(l=10,r=10,t=20,b=100))
    st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")
st.markdown("<p style='text-align:center;color:#444;font-size:0.8rem'>Phone Upgrade Advisor | Python + Streamlit | <a href='https://github.com/Talal-Harmali' style='color:#4C72B0'>GitHub</a></p>", unsafe_allow_html=True)
