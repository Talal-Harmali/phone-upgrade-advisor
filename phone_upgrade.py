"""
╔══════════════════════════════════════════════════════════════╗
║        هل يستاهل تغيير جوالك؟ — Phone Upgrade Advisor      ║
║        دليل شامل مع شرح كل خطوة                            ║
╚══════════════════════════════════════════════════════════════╝

المتطلبات:
    pip install pandas numpy matplotlib

فكرة المشروع:
    تدخل جوالك الحالي والجوال الجديد
    البرنامج يحسب Upgrade Score من 0 إلى 100
    ويقول لك: يستاهل / انتظر / ما يستاهل
"""

# ==============================================================
# الخطوة 1: استيراد المكتبات
# ==============================================================
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

print("✅ تم استيراد المكتبات")


# ==============================================================
# الخطوة 2: قاعدة البيانات
# ==============================================================
"""
ليش نحتاج قاعدة بيانات؟
════════════════════════
النموذج ما يقدر يفكر بدون بيانات.
كل جوال عنده مواصفات نقيسها بأرقام:
  • كاميرا: كم ميغابيكسل؟
  • بطارية: كم mAh؟
  • RAM: كم GB؟
  • معالج: كم نقطة Benchmark؟
  • سعر: كم دولار وريال؟

سعر الدولار = 3.75 ريال سعودي (ثابت تقريباً)
"""

USD_TO_SAR = 3.75  # سعر صرف الدولار بالريال

# قاعدة بيانات الجوالات
# المواصفات المستخدمة:
#   camera_mp    → دقة الكاميرا الرئيسية (ميغابيكسل)
#   battery_mah  → سعة البطارية (mAh)
#   ram_gb       → ذاكرة الوصول العشوائي (GB)
#   storage_gb   → التخزين الأساسي (GB)
#   cpu_score    → نقاط الأداء (Benchmark تقريبي)
#   price_usd    → السعر بالدولار الأمريكي
#   brand        → الشركة المصنّعة
#   year         → سنة الإصدار

PHONES = {
    # ━━━━━━━━━━━━━━ iPhone ━━━━━━━━━━━━━━
    "iPhone 13": {
        "camera_mp": 12, "battery_mah": 3227, "ram_gb": 4,
        "storage_gb": 128, "cpu_score": 730, "price_usd": 599,
        "brand": "Apple", "year": 2021
    },
    "iPhone 14": {
        "camera_mp": 12, "battery_mah": 3279, "ram_gb": 6,
        "storage_gb": 128, "cpu_score": 780, "price_usd": 699,
        "brand": "Apple", "year": 2022
    },
    "iPhone 15": {
        "camera_mp": 48, "battery_mah": 3349, "ram_gb": 6,
        "storage_gb": 128, "cpu_score": 870, "price_usd": 799,
        "brand": "Apple", "year": 2023
    },
    "iPhone 16": {
        "camera_mp": 48, "battery_mah": 3561, "ram_gb": 8,
        "storage_gb": 128, "cpu_score": 950, "price_usd": 799,
        "brand": "Apple", "year": 2024
    },
    "iPhone 16 Pro": {
        "camera_mp": 48, "battery_mah": 3582, "ram_gb": 8,
        "storage_gb": 256, "cpu_score": 1000, "price_usd": 999,
        "brand": "Apple", "year": 2024
    },
    # ━━━━━━━━━━━━━━ Samsung Galaxy S ━━━━━━━━━━━━━━
    "Samsung S23": {
        "camera_mp": 50, "battery_mah": 3900, "ram_gb": 8,
        "storage_gb": 128, "cpu_score": 820, "price_usd": 799,
        "brand": "Samsung", "year": 2023
    },
    "Samsung S24": {
        "camera_mp": 50, "battery_mah": 4000, "ram_gb": 8,
        "storage_gb": 128, "cpu_score": 900, "price_usd": 799,
        "brand": "Samsung", "year": 2024
    },
    "Samsung S25": {
        "camera_mp": 50, "battery_mah": 4000, "ram_gb": 12,
        "storage_gb": 128, "cpu_score": 980, "price_usd": 799,
        "brand": "Samsung", "year": 2025
    },
    "Samsung S25 Ultra": {
        "camera_mp": 200, "battery_mah": 5000, "ram_gb": 12,
        "storage_gb": 256, "cpu_score": 1050, "price_usd": 1299,
        "brand": "Samsung", "year": 2025
    },
    # ━━━━━━━━━━━━━━ Google Pixel ━━━━━━━━━━━━━━
    "Google Pixel 8": {
        "camera_mp": 50, "battery_mah": 4575, "ram_gb": 8,
        "storage_gb": 128, "cpu_score": 840, "price_usd": 699,
        "brand": "Google", "year": 2023
    },
    "Google Pixel 9": {
        "camera_mp": 50, "battery_mah": 4700, "ram_gb": 12,
        "storage_gb": 128, "cpu_score": 920, "price_usd": 799,
        "brand": "Google", "year": 2024
    },
    # ━━━━━━━━━━━━━━ Xiaomi ━━━━━━━━━━━━━━
    "Xiaomi 14": {
        "camera_mp": 50, "battery_mah": 4610, "ram_gb": 12,
        "storage_gb": 256, "cpu_score": 960, "price_usd": 699,
        "brand": "Xiaomi", "year": 2024
    },
    "Xiaomi 15": {
        "camera_mp": 50, "battery_mah": 5240, "ram_gb": 12,
        "storage_gb": 256, "cpu_score": 1020, "price_usd": 749,
        "brand": "Xiaomi", "year": 2025
    },
    # ━━━━━━━━━━━━━━ OnePlus ━━━━━━━━━━━━━━
    "OnePlus 13": {
        "camera_mp": 50, "battery_mah": 6000, "ram_gb": 12,
        "storage_gb": 256, "cpu_score": 970, "price_usd": 899,
        "brand": "OnePlus", "year": 2025
    },
}

print(f"✅ قاعدة البيانات: {len(PHONES)} جوال")
print(f"   الشركات: Apple, Samsung, Google, Xiaomi, OnePlus")
print(f"   سعر الصرف: 1 دولار = {USD_TO_SAR} ريال")


# ==============================================================
# الخطوة 3: خوارزمية Upgrade Score
# ==============================================================
"""
كيف نحسب هل الترقية تستاهل؟
════════════════════════════
نقيس التحسن في كل مواصفة بالنسبة المئوية:
  تحسن = (جديد - قديم) / قديم × 100

مثال:
  بطارية قديمة = 3000 mAh
  بطارية جديدة = 4000 mAh
  التحسن = (4000 - 3000) / 3000 × 100 = 33.3%

ثم نعطي كل مواصفة وزن (weight) حسب أهميتها:
  المعالج   → 30% (أهم شيء للأداء)
  الكاميرا  → 25%
  البطارية  → 25%
  الذاكرة   → 15%
  التخزين   → 5%

الـ Score النهائي = مجموع (تحسن × وزن)
"""

# أوزان المواصفات (مجموعها = 1.0)
WEIGHTS = {
    "cpu_score":    0.30,  # المعالج أهم عامل للأداء
    "camera_mp":    0.25,  # الكاميرا مهمة جداً للناس
    "battery_mah":  0.25,  # البطارية تؤثر على اليومية
    "ram_gb":       0.15,  # الذاكرة تؤثر على التعدد
    "storage_gb":   0.05,  # التخزين الآن في السحابة
}

def calculate_upgrade_score(current_phone, new_phone):
    """
    يحسب Upgrade Score من 0 إلى 100

    المدخلات:
        current_phone: اسم جوالك الحالي
        new_phone: اسم الجوال الجديد

    المخرجات:
        dict يحتوي على:
            - score: النقاط الإجمالية
            - improvements: التحسن في كل مواصفة
            - price_diff_usd: فرق السعر بالدولار
            - price_diff_sar: فرق السعر بالريال
            - recommendation: التوصية النهائية
    """
    curr = PHONES[current_phone]
    new  = PHONES[new_phone]

    improvements = {}
    total_score = 0

    for spec, weight in WEIGHTS.items():
        old_val = curr[spec]
        new_val = new[spec]

        # نسبة التحسن (مقيّدة بين -100% و +100%)
        if old_val > 0:
            change_pct = (new_val - old_val) / old_val * 100
            change_pct = max(-100, min(100, change_pct))
        else:
            change_pct = 0

        improvements[spec] = change_pct
        # نضيف للـ Score فقط إذا في تحسن
        total_score += max(0, change_pct) * weight

    # تطبيع الـ Score بين 0 و 100
    # الحد الأقصى النظري = 100% تحسن في كل مواصفة
    score = min(100, total_score)

    # فرق السعر
    price_diff_usd = new["price_usd"] - curr["price_usd"]
    price_diff_sar = price_diff_usd * USD_TO_SAR

    # خصم من الـ Score إذا السعر غالي كثيراً
    if price_diff_usd > 300:
        score *= 0.80  # خصم 20% إذا الفرق أكثر من 300 دولار
    elif price_diff_usd > 150:
        score *= 0.90  # خصم 10% إذا الفرق أكثر من 150 دولار

    # التوصية بناءً على الـ Score
    if score >= 40:
        recommendation = "✅ يستاهل الترقية!"
        rec_color = "green"
    elif score >= 20:
        recommendation = "⚠️  انتظر جيل قادم"
        rec_color = "orange"
    else:
        recommendation = "❌ ما يستاهل الحين"
        rec_color = "red"

    return {
        "score": round(score, 1),
        "improvements": improvements,
        "price_diff_usd": price_diff_usd,
        "price_diff_sar": price_diff_sar,
        "recommendation": recommendation,
        "rec_color": rec_color,
        "current": curr,
        "new": new,
    }


# ==============================================================
# الخطوة 4: اختبار الخوارزمية
# ==============================================================
print("\n" + "="*55)
print("🔍 اختبار: iPhone 15 → iPhone 16")
print("="*55)

result = calculate_upgrade_score("iPhone 15", "iPhone 16")

print(f"\n📱 الجوال الحالي : iPhone 15")
print(f"📱 الجوال الجديد : iPhone 16")
print(f"\n💰 فرق السعر:")
print(f"   بالدولار: {result['price_diff_usd']:+.0f}$")
print(f"   بالريال:  {result['price_diff_sar']:+.0f} ريال")

print(f"\n📊 تحسن المواصفات:")
spec_names = {
    "cpu_score": "المعالج",
    "camera_mp": "الكاميرا",
    "battery_mah": "البطارية",
    "ram_gb": "الذاكرة",
    "storage_gb": "التخزين"
}
for spec, pct in result["improvements"].items():
    arrow = "↑" if pct > 0 else ("↓" if pct < 0 else "→")
    name = spec_names.get(spec, spec)
    curr_val = result["current"][spec]
    new_val  = result["new"][spec]
    print(f"   {arrow} {name:<12} {curr_val} → {new_val}  ({pct:+.1f}%)")

print(f"\n⭐ Upgrade Score: {result['score']}/100")
print(f"💡 التوصية: {result['recommendation']}")

# اختبار ثاني
print("\n" + "="*55)
print("🔍 اختبار: iPhone 13 → iPhone 16")
print("="*55)

result2 = calculate_upgrade_score("iPhone 13", "iPhone 16")
print(f"⭐ Upgrade Score: {result2['score']}/100")
print(f"💡 التوصية: {result2['recommendation']}")
print(f"💰 فرق السعر: {result2['price_diff_usd']:+.0f}$ ({result2['price_diff_sar']:+.0f} ريال)")

# اختبار ثالث
print("\n" + "="*55)
print("🔍 اختبار: Samsung S24 → Samsung S25 Ultra")
print("="*55)

result3 = calculate_upgrade_score("Samsung S24", "Samsung S25 Ultra")
print(f"⭐ Upgrade Score: {result3['score']}/100")
print(f"💡 التوصية: {result3['recommendation']}")
print(f"💰 فرق السعر: {result3['price_diff_usd']:+.0f}$ ({result3['price_diff_sar']:+.0f} ريال)")


# ==============================================================
# الخطوة 5: رسم بياني للمقارنة
# ==============================================================

def plot_comparison(current_name, new_name, save_path="phone_comparison.png"):
    """
    ينشئ رسم بياني احترافي يقارن بين جوالين
    """
    result = calculate_upgrade_score(current_name, new_name)

    fig = plt.figure(figsize=(14, 8))
    fig.patch.set_facecolor('#0a0a1a')

    # ── عنوان ─────────────────────────────────────
    fig.text(0.5, 0.95,
             f"Phone Upgrade Analysis: {current_name}  →  {new_name}",
             ha='center', color='#FFD700', fontsize=14, fontweight='bold')

    score = result['score']
    rec   = result['recommendation']

    # ── الرسم الأول: مقارنة المواصفات ─────────────
    ax1 = fig.add_axes([0.05, 0.12, 0.55, 0.72])
    ax1.set_facecolor('#0d0d20')

    specs     = list(spec_names.values())
    curr_vals = [result["current"][s] for s in WEIGHTS.keys()]
    new_vals  = [result["new"][s]     for s in WEIGHTS.keys()]

    # نطبّع القيم للمقارنة البصرية (كل مواصفة تقسم على أكبر قيمة)
    max_vals = [max(c, n) for c, n in zip(curr_vals, new_vals)]
    curr_norm = [c/m*100 if m > 0 else 0 for c, m in zip(curr_vals, max_vals)]
    new_norm  = [n/m*100 if m > 0 else 0 for n, m in zip(new_vals,  max_vals)]

    y_pos = np.arange(len(specs))
    height = 0.35

    bars1 = ax1.barh(y_pos - height/2, curr_norm, height,
                     color='#4C72B0', alpha=0.85, label=current_name)
    bars2 = ax1.barh(y_pos + height/2, new_norm,  height,
                     color='#FFD700', alpha=0.85, label=new_name)

    # قيم فعلية على الأشرطة
    for i, (c, n) in enumerate(zip(curr_vals, new_vals)):
        ax1.text(curr_norm[i] + 1, i - height/2, str(c),
                 va='center', color='white', fontsize=8)
        ax1.text(new_norm[i]  + 1, i + height/2, str(n),
                 va='center', color='white', fontsize=8)

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(specs, color='white', fontsize=10)
    ax1.set_xlabel('Relative Score (%)', color='#aaa', fontsize=9)
    ax1.set_xlim(0, 130)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.spines['bottom'].set_color('#333')
    ax1.spines['left'].set_color('#333')
    ax1.tick_params(colors='#aaa')
    ax1.legend(loc='lower right', facecolor='#1a1a2e',
               labelcolor='white', fontsize=9)

    # ── الرسم الثاني: Score + معلومات ─────────────
    ax2 = fig.add_axes([0.65, 0.12, 0.32, 0.72])
    ax2.set_facecolor('#0d0d20')
    ax2.set_xlim(0, 10); ax2.set_ylim(0, 10)
    ax2.axis('off')

    # دائرة الـ Score
    score_color = '#2ea84a' if score >= 40 else ('#FF9500' if score >= 20 else '#FF3B30')
    circle = plt.Circle((5, 7.2), 1.8, color=score_color, alpha=0.15)
    ax2.add_patch(circle)
    circle2 = plt.Circle((5, 7.2), 1.8, color=score_color, fill=False, linewidth=3)
    ax2.add_patch(circle2)
    ax2.text(5, 7.3, str(int(score)), ha='center', va='center',
             color=score_color, fontsize=28, fontweight='bold')
    ax2.text(5, 6.0, '/100', ha='center', color='#888', fontsize=10)
    ax2.text(5, 5.5, 'Upgrade Score', ha='center', color='#aaa', fontsize=9)

    # التوصية
    ax2.text(5, 4.7, rec, ha='center', color=score_color,
             fontsize=11, fontweight='bold')

    # فرق السعر
    price_usd = result['price_diff_usd']
    price_sar = result['price_diff_sar']
    price_color = '#FF3B30' if price_usd > 0 else '#2ea84a'
    ax2.text(5, 3.8, 'Price Difference', ha='center', color='#aaa', fontsize=9)
    ax2.text(5, 3.2,
             ('+' if price_usd >= 0 else '') + f'${price_usd:.0f}',
             ha='center', color=price_color, fontsize=16, fontweight='bold')
    ax2.text(5, 2.6,
             ('+' if price_sar >= 0 else '') + f'{price_sar:.0f} SAR',
             ha='center', color=price_color, fontsize=12)

    # مواصفات مختصرة
    ax2.text(5, 1.8, f"{current_name}  {result['current']['price_usd']}$",
             ha='center', color='#4C72B0', fontsize=8)
    ax2.text(5, 1.3, f"{new_name}  {result['new']['price_usd']}$",
             ha='center', color='#FFD700', fontsize=8)

    fig.text(0.98, 0.02, 'Phone Upgrade Advisor | Python Project',
             ha='right', color='#333', fontsize=7, style='italic')

    plt.savefig(save_path, dpi=180, bbox_inches='tight', facecolor='#0a0a1a')
    plt.close()
    print(f"✅ تم حفظ الصورة: {save_path}")


# إنشاء صور المقارنة
print("\n🎨 جاري إنشاء الرسوم البيانية...")
plot_comparison("iPhone 15", "iPhone 16",        "phone_iphone15_16.png")
plot_comparison("iPhone 13", "iPhone 16",        "phone_iphone13_16.png")
plot_comparison("Samsung S24", "Samsung S25 Ultra", "phone_samsung.png")

# ==============================================================
# الخطوة 6: تقرير كامل لكل الترقيات الممكنة
# ==============================================================
print("\n" + "="*55)
print("📊 تقرير: أفضل ترقيات iPhone")
print("="*55)

iphones = ["iPhone 13", "iPhone 14", "iPhone 15", "iPhone 16", "iPhone 16 Pro"]
print(f"\n{'من':<18} {'إلى':<18} {'Score':>7}  {'التوصية'}")
print("-" * 60)
for i in range(len(iphones)-1):
    for j in range(i+1, len(iphones)):
        r = calculate_upgrade_score(iphones[i], iphones[j])
        print(f"{iphones[i]:<18} {iphones[j]:<18} {r['score']:>7.1f}  {r['recommendation']}")

print("\n✅ اكتمل البرنامج!")
print("\nالخطوة التالية: شغّل phone_app.py للداشبورد التفاعلي")
print("   streamlit run phone_app.py")
