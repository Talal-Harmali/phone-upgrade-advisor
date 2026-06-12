# 📱 Phone Upgrade Advisor

> Should you upgrade your phone? Enter your current phone and the new one —  
> the model computes an **Upgrade Score (0–100)** and tells you: Worth it / Wait / Skip.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🔍 Example Results

| From | To | Score | Verdict |
|------|----|-------|---------|
| iPhone 13 | iPhone 16 | **46.5** | ✅ Worth it |
| iPhone 15 | iPhone 16 | **9.3** | ❌ Skip |
| Samsung S24 | S25 Ultra | **39.0** | ⚠️ Wait |

---

## 🧠 How the Score Works

### Weighted Spec Improvement

For each spec, we calculate the % improvement:
```
change = (new_value - old_value) / old_value × 100
```

Then multiply by its weight:

| Spec | Weight | Why |
|------|--------|-----|
| Processor | 30% | Biggest impact on performance |
| Camera | 25% | Most visible upgrade |
| Battery | 25% | Daily-use quality of life |
| RAM | 15% | Multitasking |
| Storage | 5% | Cloud era |

**Price penalty:** if the new phone costs $150–300 more → –10% on score.  
If $300+ more → –20%.

### Final Score
```
Upgrade Score = sum(max(0, change%) × weight)  ← capped at 100
```

---

## 🚀 Quick Start

```bash
git clone https://github.com/TalalXw/phone-upgrade-advisor
cd phone-upgrade-advisor
pip install -r requirements.txt
streamlit run phone_app.py
```

---

## 📁 Files

```
phone-upgrade-advisor/
├── phone_app.py          # Streamlit dashboard
├── phone_upgrade.py      # Core scoring logic + charts
├── requirements.txt
└── README.md
```

---

## 💱 Prices

All prices shown in **USD and SAR** (exchange rate adjustable in the dashboard).

---

## 📄 License

MIT — free to use and modify.
