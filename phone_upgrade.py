"""
Phone Upgrade Advisor -- Core Logic + Static Charts
Run: python phone_upgrade.py
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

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

WEIGHTS = {
    "cpu_score":   0.30,
    "camera_mp":   0.25,
    "battery_mah": 0.25,
    "ram_gb":      0.15,
    "storage_gb":  0.05,
}

USD_TO_SAR = 3.75

SPEC_LABELS = {
    "cpu_score":   "Processor",
    "camera_mp":   "Camera (MP)",
    "battery_mah": "Battery (mAh)",
    "ram_gb":      "RAM (GB)",
    "storage_gb":  "Storage (GB)",
}

def calculate_upgrade_score(current_name, new_name):
    curr = PHONES[current_name]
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
        "score":        round(score, 1),
        "improvements": improvements,
        "diff_usd":     diff_usd,
        "diff_sar":     diff_usd * USD_TO_SAR,
        "curr_price":   curr["price_usd"],
        "new_price":    new["price_usd"],
    }

def verdict(score):
    if score >= 40: return "Worth It!", "#2ea84a"
    if score >= 20: return "Wait",      "#FF9500"
    return "Skip",  "#FF3B30"

def chart_iphone_upgrades():
    phones = ["iPhone 13","iPhone 14","iPhone 15","iPhone 16","iPhone 16 Pro","iPhone 16 Pro Max","iPhone 17 (Expected)"]
    scores, colors, labels = [], [], []
    for i in range(len(phones)-1):
        r = calculate_upgrade_score(phones[i], phones[i+1])
        s = r["score"]
        v, c = verdict(s)
        scores.append(s)
        colors.append(c)
        a = phones[i].replace('iPhone ','')
        b = phones[i+1].replace('iPhone ','')
        labels.append(a + "\n-> " + b)

    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor('#0a0a1a')
    ax.set_facecolor('#0a0a1a')
    bars = ax.bar(range(len(scores)), scores, color=colors, width=0.6, edgecolor='#333')
    for b, s in zip(bars, scores):
        v_lbl, _ = verdict(s)
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+1, str(s), ha='center', va='bottom',
                color='white', fontsize=11, fontweight='bold')
        ax.text(b.get_x()+b.get_width()/2, b.get_height()/2, v_lbl, ha='center', va='center',
                color='white', fontsize=9, fontstyle='italic')
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, color='#aaa', fontsize=8)
    ax.set_yticks(range(0, 101, 20))
    ax.set_yticklabels([str(x) for x in range(0,101,20)], color='#aaa')
    ax.axhline(40, color='#2ea84a', linestyle='--', alpha=0.5, linewidth=1)
    ax.axhline(20, color='#FF9500', linestyle='--', alpha=0.5, linewidth=1)
    ax.set_ylim(0, 110)
    ax.set_title("iPhone Upgrade Path - Upgrade Score per Generation",
                 color='#FFD700', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel("Upgrade Path", color='#aaa')
    ax.set_ylabel("Upgrade Score (0-100)", color='#aaa')
    for sp in ['bottom','left']: ax.spines[sp].set_color('#333')
    for sp in ['top','right']:   ax.spines[sp].set_visible(False)
    ax.tick_params(colors='#aaa')
    patches = [
        mpatches.Patch(color='#2ea84a', label='Worth It (40+)'),
        mpatches.Patch(color='#FF9500', label='Wait (20-39)'),
        mpatches.Patch(color='#FF3B30', label='Skip (<20)'),
    ]
    ax.legend(handles=patches, loc='upper right', facecolor='#1a1a2e', edgecolor='#333',
              labelcolor='white', fontsize=9)
    plt.tight_layout()
    plt.savefig('phone_chart_iphone.png', dpi=150, bbox_inches='tight', facecolor='#0a0a1a')
    plt.close()
    print("Saved: phone_chart_iphone.png")

def chart_value_map():
    base_phone = "iPhone 13"
    results = []
    for name, info in PHONES.items():
        if name == base_phone: continue
        r = calculate_upgrade_score(base_phone, name)
        results.append({"name":name,"score":r["score"],"price":info["price_usd"],"brand":info["brand"]})
    results.sort(key=lambda x: x["score"], reverse=True)
    top = results[:12]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor('#0a0a1a')
    ax.set_facecolor('#0a0a1a')
    brand_colors = {"Apple":"#aaaaaa","Samsung":"#4477CC","Google":"#4285F4",
                    "Xiaomi":"#FF6900","OnePlus":"#F5010C","Huawei":"#CF0A2C","OPPO":"#1D8461"}
    for r in top:
        c = brand_colors.get(r["brand"], "#888")
        ax.scatter(r["price"], r["score"], s=120, color=c, zorder=5)
        short = r["name"].replace(" (Expected)","*")
        ax.annotate(short, (r["price"], r["score"]),
                    textcoords="offset points", xytext=(8,4),
                    color='white', fontsize=7)
    ax.set_xlabel("Price (USD)", color='#aaa')
    ax.set_ylabel("Upgrade Score vs iPhone 13", color='#aaa')
    ax.set_title("Phone Value Map - Score vs Price (from iPhone 13)",
                 color='#FFD700', fontsize=13, fontweight='bold', pad=12)
    ax.axhline(40, color='#2ea84a', linestyle='--', alpha=0.4)
    ax.axhline(20, color='#FF9500', linestyle='--', alpha=0.4)
    ax.tick_params(colors='#aaa')
    for sp in ['bottom','left']: ax.spines[sp].set_color('#333')
    for sp in ['top','right']:   ax.spines[sp].set_visible(False)
    legend_patches = [mpatches.Patch(color=c, label=b) for b,c in brand_colors.items()]
    ax.legend(handles=legend_patches, facecolor='#1a1a2e', edgecolor='#333',
              labelcolor='white', fontsize=8, loc='upper right')
    plt.tight_layout()
    plt.savefig('phone_chart_value.png', dpi=150, bbox_inches='tight', facecolor='#0a0a1a')
    plt.close()
    print("Saved: phone_chart_value.png")

def print_summary():
    print("\n" + "="*60)
    print("  PHONE UPGRADE ADVISOR - Results")
    print("="*60)
    pairs = [
        ("iPhone 13",     "iPhone 16"),
        ("iPhone 15",     "iPhone 16 Pro"),
        ("iPhone 15",     "iPhone 17 (Expected)"),
        ("Samsung S24",   "Samsung S25 Ultra"),
        ("Samsung S24",   "Samsung S26 (Expected)"),
        ("iPhone 15",     "Samsung S25"),
        ("Huawei Pura 70","Samsung S25"),
        ("OPPO Find X8",  "iPhone 16"),
    ]
    for curr, new in pairs:
        r = calculate_upgrade_score(curr, new)
        v_lbl, _ = verdict(r["score"])
        sign = "+" if r["diff_usd"] >= 0 else ""
        print("\n  " + curr + " -> " + new)
        print("    Score: " + str(r["score"]) + "   Verdict: " + v_lbl)
        print("    Price diff: " + sign + str(int(r["diff_usd"])) + " USD  (" + sign + str(int(r["diff_sar"])) + " SAR)")
    print("\n" + "="*60)

if __name__ == "__main__":
    print("Running Phone Upgrade Advisor...")
    print("Database: " + str(len(PHONES)) + " phones loaded")
    print_summary()
    print("\nGenerating charts...")
    chart_iphone_upgrades()
    chart_value_map()
    print("\nDone!")
