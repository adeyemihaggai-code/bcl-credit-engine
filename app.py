import streamlit as st

st.set_page_config(page_title="Beyond Credit — SME Credit Decision Engine", page_icon="💳", layout="wide")

# ──────────────────────────────────────────────────────────────────────────
# SCORECARD DEFINITION (1,000-point scale across 5 weighted pillars)
# ──────────────────────────────────────────────────────────────────────────
SCORECARD = {
    "Business Profile": {
        "max": 230,
        "fields": {
            "Business Age": {
                "weight": 60,
                "options": {
                    "< 6 months": 0, "6 – 12 months": 15, "1 – 2 years": 30,
                    "2 – 5 years": 50, "> 5 years": 60,
                },
            },
            "Business Registration": {
                "weight": 40,
                "options": {
                    "Unregistered": 0, "Informal / Market Trader": 10,
                    "Business Name (CAC)": 25, "Ltd / LLP (CAC)": 40,
                },
            },
            "Business Sector": {
                "weight": 50,
                "options": {
                    "Agriculture / Agro-processing": 45, "Manufacturing / Production": 50,
                    "Retail / Trading": 35, "Services (ICT, Professional)": 40,
                    "Hospitality / Food": 30, "Construction / Real Estate": 25,
                    "Transport / Logistics": 35,
                },
            },
            "Number of Employees": {
                "weight": 30,
                "options": {
                    "Owner only (1)": 5, "2 – 5": 15, "6 – 20": 25,
                    "21 – 50": 30, "> 50": 30,
                },
            },
            "Business Location": {
                "weight": 20,
                "options": {
                    "Lagos / Abuja / Port Harcourt": 20, "Other State Capital": 15,
                    "Secondary City / Town": 10, "Rural / Remote": 5,
                },
            },
            "Premises Ownership": {
                "weight": 30,
                "options": {
                    "Owned": 30, "Long-term Lease (>2yrs)": 20,
                    "Short-term Lease/Rent": 10, "No Fixed Premises": 0,
                },
            },
        },
    },
    "Financial Capacity": {
        "max": 260,
        "fields": {
            "Monthly Turnover (₦)": {
                "weight": 70,
                "options": {
                    "< 500,000": 10, "500,000 – 2,000,000": 30,
                    "2,000,000 – 5,000,000": 50, "5,000,000 – 15,000,000": 60,
                    "> 15,000,000": 70,
                },
            },
            "Net Profit Margin": {
                "weight": 50,
                "options": {
                    "Loss-making": 0, "0 – 5%": 15, "5 – 15%": 30,
                    "15 – 25%": 42, "> 25%": 50,
                },
            },
            "Debt Service Coverage Ratio (DSCR)": {
                "weight": 60,
                "options": {
                    "< 1.0x": 0, "1.0x – 1.25x": 20, "1.25x – 1.5x": 38,
                    "1.5x – 2.0x": 52, "> 2.0x": 60,
                },
            },
            "Existing Debt Obligations": {
                "weight": 40,
                "options": {
                    "None": 40, "Low (<20% of turnover)": 30,
                    "Moderate (20–40%)": 15, "High (>40%)": 0,
                },
            },
            "Bank Account / Transaction History": {
                "weight": 40,
                "options": {
                    "No formal bank account": 0, "< 6 months active": 12,
                    "6 – 12 months active": 22, "> 12 months, consistent inflows": 40,
                },
            },
        },
    },
    "Credit History": {
        "max": 200,
        "fields": {
            "Credit Bureau Score Band": {
                "weight": 80,
                "options": {
                    "No bureau record": 20, "Poor (<500)": 0, "Fair (500–650)": 35,
                    "Good (650–750)": 60, "Excellent (>750)": 80,
                },
            },
            "Repayment History (existing/past loans)": {
                "weight": 70,
                "options": {
                    "No prior credit": 30, "Active default(s)": 0,
                    "History of late payments": 25, "Mostly on-time": 50,
                    "Always on-time": 70,
                },
            },
            "Fraud / Watchlist Flags": {
                "weight": 50,
                "options": {
                    "None": 50, "Minor flag (resolved)": 25, "Active flag": 0,
                },
            },
        },
    },
    "Collateral": {
        "max": 180,
        "fields": {
            "Collateral Type": {
                "weight": 100,
                "options": {
                    "None": 0, "Movable Asset (equipment/inventory)": 35,
                    "Vehicle": 50, "Landed Property (no title)": 65,
                    "Landed Property (with title/C of O)": 100,
                },
            },
            "Collateral Coverage Ratio": {
                "weight": 50,
                "options": {
                    "< 50% of loan value": 0, "50 – 100%": 25,
                    "100 – 150%": 40, "> 150%": 50,
                },
            },
            "Guarantor(s) Provided": {
                "weight": 30,
                "options": {
                    "None": 0, "One guarantor": 15, "Two or more guarantors": 30,
                },
            },
        },
    },
    "Management & Compliance": {
        "max": 130,
        "fields": {
            "Owner/Management Experience": {
                "weight": 40,
                "options": {
                    "< 1 year in sector": 5, "1 – 3 years": 18,
                    "3 – 7 years": 30, "> 7 years": 40,
                },
            },
            "Record-Keeping Quality": {
                "weight": 30,
                "options": {
                    "No records kept": 0, "Informal notebook/receipts": 10,
                    "Basic digital (spreadsheet/app)": 20, "Formal bookkeeping/accountant": 30,
                },
            },
            "Regulatory Compliance (TIN, CAC, Permits)": {
                "weight": 30,
                "options": {
                    "None": 0, "Partial": 12, "Fully compliant": 30,
                },
            },
            "KYC Verification (BVN/NIN/CAC matched)": {
                "weight": 30,
                "options": {
                    "Failed / mismatch": 0, "Pending verification": 10, "Verified": 30,
                },
            },
        },
    },
}

TOTAL_MAX = sum(p["max"] for p in SCORECARD.values())  # 1,000


def get_decision(score):
    """Return grade, decision, and indicative loan terms for a given score (out of 1,000)."""
    if score >= 800:
        return {
            "grade": "A+", "decision": "AUTO APPROVE", "color": "#16a34a",
            "ltv": 80, "tenor": 48, "rate": "22% – 26% p.a.", "multiple": 3,
        }
    if score >= 700:
        return {
            "grade": "A", "decision": "APPROVE", "color": "#22c55e",
            "ltv": 70, "tenor": 36, "rate": "26% – 29% p.a.", "multiple": 2.5,
        }
    if score >= 600:
        return {
            "grade": "B", "decision": "CONDITIONAL APPROVAL", "color": "#3b82f6",
            "ltv": 60, "tenor": 36, "rate": "28% – 32% p.a.", "multiple": 2,
        }
    if score >= 500:
        return {
            "grade": "C", "decision": "REFER TO CREDIT COMMITTEE", "color": "#f59e0b",
            "ltv": 50, "tenor": 24, "rate": "32% – 36% p.a.", "multiple": 1.5,
        }
    if score >= 400:
        return {
            "grade": "D", "decision": "DECLINE — REFER TO MFB/DFI", "color": "#f97316",
            "ltv": 0, "tenor": 0, "rate": "N/A", "multiple": 0,
        }
    return {
        "grade": "F", "decision": "DECLINE", "color": "#ef4444",
        "ltv": 0, "tenor": 0, "rate": "N/A", "multiple": 0,
    }


# ──────────────────────────────────────────────────────────────────────────
# UI
# ──────────────────────────────────────────────────────────────────────────
st.title("💳 Beyond Credit — SME Credit Scoring & Decision Engine")
st.caption("Nigeria-aligned SME scorecard | 1,000-point scale | 5 weighted pillars")

with st.sidebar:
    st.header("📋 Applicant Info")
    business_name = st.text_input("Business Name")
    loan_amount = st.number_input("Loan Amount Requested (₦)", min_value=0, step=50000, value=0)
    loan_purpose = st.text_input("Loan Purpose")
    st.divider()
    st.subheader("Live Score")
    score_placeholder = st.empty()

answers = {}
total_score = 0
breakdown = {}

tabs = st.tabs(list(SCORECARD.keys()))

for tab, (pillar_name, pillar) in zip(tabs, SCORECARD.items()):
    with tab:
        st.subheader(f"{pillar_name}  ·  max {pillar['max']} pts")
        pillar_score = 0
        for field_name, field in pillar["fields"].items():
            choice = st.selectbox(
                f"{field_name} (max {field['weight']} pts)",
                options=list(field["options"].keys()),
                key=f"{pillar_name}_{field_name}",
            )
            score = field["options"][choice]
            answers[field_name] = choice
            pillar_score += score
        breakdown[pillar_name] = (pillar_score, pillar["max"])
        total_score += pillar_score
        st.progress(pillar_score / pillar["max"])
        st.caption(f"Pillar score: {pillar_score} / {pillar['max']}")

result = get_decision(total_score)

with score_placeholder.container():
    st.metric("Total Score", f"{total_score} / {TOTAL_MAX}")
    st.markdown(
        f"<div style='padding:10px;border-radius:8px;background:{result['color']};"
        f"color:white;text-align:center;font-weight:bold;'>"
        f"Grade {result['grade']} — {result['decision']}</div>",
        unsafe_allow_html=True,
    )

st.divider()
st.header("📊 Decision Summary")

col1, col2, col3 = st.columns(3)
col1.metric("Credit Grade", result["grade"])
col2.metric("Total Score", f"{total_score} / {TOTAL_MAX}")
col3.metric("Decision", result["decision"])

if result["ltv"] > 0:
    c1, c2, c3 = st.columns(3)
    c1.metric("Max LTV", f"{result['ltv']}%")
    c2.metric("Max Tenor", f"{result['tenor']} months")
    c3.metric("Indicative Rate", result["rate"])
    if loan_amount:
        st.info(
            f"Indicative max recommended exposure: "
            f"₦{loan_amount * result['multiple']:,.0f} "
            f"(based on {result['multiple']}x turnover/score multiple — verify against affordability)"
        )
else:
    st.warning("This application does not currently meet minimum thresholds for SME lending products.")

with st.expander("🔍 Full Pillar Breakdown"):
    for pillar_name, (score, max_score) in breakdown.items():
        st.write(f"**{pillar_name}**: {score} / {max_score}")

with st.expander("📝 Applicant Answers (for the file / audit trail)"):
    st.json({"business_name": business_name, "loan_amount": loan_amount,
             "loan_purpose": loan_purpose, **answers})

st.divider()
st.caption("Beyond Credit Limited — Internal SME Credit Decision Tool · Built for pilot use")
