import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dubai Property Price Estimator", page_icon="🏙️", layout="centered")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;800&display=swap');
html, body, .stApp, .stApp * { font-family: 'Poppins', sans-serif; }
.stApp {
  background:
    url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 220'><g fill='rgb(8,12,30)'><rect x='0' y='150' width='60' height='70'/><rect x='70' y='120' width='50' height='100'/><rect x='130' y='160' width='70' height='60'/><rect x='210' y='100' width='45' height='120'/><rect x='265' y='140' width='80' height='80'/><rect x='360' y='90' width='40' height='130'/><rect x='410' y='130' width='60' height='90'/><polygon points='560,220 580,120 592,60 598,10 602,60 614,120 634,220'/><rect x='650' y='110' width='50' height='110'/><rect x='710' y='150' width='70' height='70'/><rect x='790' y='95' width='45' height='125'/><rect x='845' y='135' width='65' height='85'/><rect x='920' y='115' width='40' height='105'/><rect x='970' y='155' width='80' height='65'/><rect x='1060' y='105' width='50' height='115'/><rect x='1120' y='145' width='80' height='75'/></g></svg>") bottom center / 100% auto no-repeat fixed,
    radial-gradient(circle at 80% 8%, rgba(255,190,90,.55), transparent 35%),
    linear-gradient(180deg, #0b1226 0%, #1b2447 45%, #5a3a5e 75%, #d98a4e 100%);
}
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
.block-container {
  max-width: 780px; margin-top: 1.5rem; padding: 2.2rem 2.4rem 1.8rem;
  background: rgba(12,18,40,.74); backdrop-filter: blur(10px);
  border: 1px solid rgba(255,255,255,.12); border-radius: 22px;
  box-shadow: 0 20px 60px rgba(0,0,0,.45);
}
.kicker { letter-spacing: .22em; font-size: .72rem; color: #ffd27a; font-weight: 600; }
.title {
  font-size: 2.5rem; font-weight: 800; line-height: 1.15; margin: .4rem 0 .6rem;
  background: linear-gradient(90deg, #ffd27a, #ff8fa3); -webkit-background-clip: text;
  background-clip: text; color: transparent;
}
.tag { color: #cdd5ee; font-size: 1.02rem; margin-bottom: .6rem; }
.chips span {
  display: inline-block; margin: 6px 8px 0 0; padding: 6px 12px; border-radius: 999px;
  background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.15);
  font-size: .76rem; color: #e8ecf7;
}
.sec { font-weight: 600; color: #ffd27a; margin: 1.4rem 0 .2rem; font-size: 1.05rem; }
[data-testid="stWidgetLabel"] p { color: #e8ecf7 !important; font-weight: 500; }
.stButton > button {
  width: 100%; background: linear-gradient(90deg, #ffb347, #ff5e7e); color: #1a1030;
  font-weight: 700; border: none; border-radius: 12px; padding: .7rem 1rem; margin-top: .6rem;
}
.stButton > button:hover { filter: brightness(1.08); transform: translateY(-1px); color: #1a1030; }
.result {
  margin-top: 1.2rem; padding: 1.4rem 1.6rem; border-radius: 16px; text-align: center;
  background: linear-gradient(135deg, rgba(255,210,122,.18), rgba(255,94,126,.18));
  border: 1px solid rgba(255,210,122,.4);
}
.result .label { font-size: .75rem; letter-spacing: .18em; color: #cdd5ee; }
.result .amount { font-size: 2.4rem; font-weight: 800; color: #ffd27a; }
.result .sub { color: #cdd5ee; font-size: .9rem; }
.foot { font-size: .75rem; color: #9aa6cc; text-align: center; margin-top: 1.4rem; }
.foot a { color: #ffd27a; }
</style>""", unsafe_allow_html=True)


@st.cache_resource
def load():
    model = joblib.load("model.joblib")
    cols = joblib.load("columns.joblib")
    lookup = pd.read_csv("area_lookup.csv").set_index("area_name_en")["price_per_sqm"]
    with open("meta.json") as f:
        meta = json.load(f)
    return model, cols, lookup, meta


model, cols, lookup, meta = load()

st.markdown("""<div class="kicker">DUBAI REAL ESTATE · MACHINE LEARNING</div>
<div class="title">Know what your Dubai property is worth</div>
<div class="tag">Instant price estimates learned from 168,000+ real Dubai Land Department sales.</div>
<div class="chips"><span>168K+ sales analysed</span><span>Trained on 2015-2022</span><span>Tested on 2023 sales</span><span>Random Forest + SHAP</span></div>
<div class="sec">Tell us about the property</div>""", unsafe_allow_html=True)

area = st.selectbox("Area", sorted(lookup.index))

c1, c2 = st.columns(2)
with c1:
    size = st.number_input("Size (sqm)", min_value=20.0, max_value=2000.0, value=80.0)
with c2:
    rooms = st.selectbox("Rooms", [r for r in meta["rooms"] if r != "Unknown"])

c3, c4 = st.columns(2)
with c3:
    ptype = st.selectbox("Property type", meta["ptype"])
subtype_opts = ["Flat", "Hotel Rooms"] if ptype == "Unit" else ["Villa"]
subtype_opts = [s for s in subtype_opts if s in meta["subtype"]] or meta["subtype"]
with c4:
    subtype = st.selectbox("Sub type", subtype_opts)

c5, c6 = st.columns(2)
with c5:
    offplan = st.radio("Status", ["Ready", "Off-plan"], horizontal=True) == "Off-plan"
with c6:
    parking = st.checkbox("Has parking")

if rooms not in ("Studio", "1 B/R") and size < 40:
    st.warning("That size looks small for this many rooms, so the estimate may be unreliable.")

if st.button("Estimate price"):
    prev = float(lookup[area])
    row = pd.DataFrame([{
        "area_sqm": size, "is_offplan": int(offplan), "year": 2023,
        "has_parking": int(parking), "rooms_en": rooms,
        "property_type_en": ptype, "property_sub_type_en": subtype,
        "area_name_en": area, "master_project_en": "Unknown",
        "nearest_metro_en": "None nearby", "nearest_mall_en": "None nearby",
        "prev_area_ppsm": prev, "log_expected": np.log(size * prev),
    }])
    for c, top in meta["top"].items():
        row[c] = row[c].where(row[c].isin(top), "Other")
    X = pd.get_dummies(row).reindex(columns=cols, fill_value=0)
    price = float(np.exp(model.predict(X)[0]))
    st.markdown(
        f"""<div class="result"><div class="label">ESTIMATED PRICE</div>
<div class="amount">AED {price:,.0f}</div>
<div class="sub">about AED {price / size:,.0f} per sqm</div></div>""",
        unsafe_allow_html=True,
    )
    st.caption("Typical error on 2023 sales: about 17% (median). An estimate, not a valuation.")

st.markdown("""<div class="foot">Built by Adamya Upadhyay · Data: Dubai Land Department transactions ·
<a href="https://github.com/upadhyayadamya5-bit/Dubai-Property-Price-Prediction">View code on GitHub</a></div>""",
            unsafe_allow_html=True)