import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dubai Property Price Estimator", page_icon="🏙️", layout="centered")

st.markdown("""<style>
.stApp {
  background:
    url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 260' preserveAspectRatio='none'><g fill='rgb(52,38,92)' opacity='.8'><rect x='30' y='120' width='60' height='140'/><rect x='170' y='90' width='50' height='170'/><rect x='330' y='110' width='55' height='150'/><rect x='480' y='70' width='45' height='190'/><rect x='590' y='130' width='60' height='130'/><rect x='760' y='80' width='50' height='180'/><rect x='900' y='125' width='55' height='135'/><rect x='1040' y='95' width='50' height='165'/><rect x='1120' y='135' width='60' height='125'/></g><g fill='rgb(7,9,22)'><rect x='0' y='170' width='70' height='90'/><rect x='80' y='140' width='50' height='120'/><rect x='140' y='185' width='80' height='75'/><rect x='230' y='115' width='48' height='145'/><rect x='288' y='160' width='90' height='100'/><rect x='390' y='100' width='42' height='160'/><rect x='442' y='150' width='70' height='110'/><rect x='525' y='175' width='60' height='85'/><polygon points='640,260 660,150 672,80 680,30 686,6 692,30 700,80 712,150 732,260'/><rect x='745' y='120' width='52' height='140'/><rect x='808' y='165' width='75' height='95'/><rect x='893' y='105' width='46' height='155'/><rect x='949' y='150' width='66' height='110'/><rect x='1025' y='125' width='42' height='135'/><rect x='1078' y='170' width='70' height='90'/><rect x='1155' y='140' width='45' height='120'/></g></svg>") bottom center / 100% 28vh no-repeat fixed,
    radial-gradient(circle at 50% 96%, rgba(255,175,70,.95) 0%, rgba(255,94,126,.45) 22%, transparent 52%) fixed,
    linear-gradient(180deg, #060a1d 0%, #11204d 34%, #4a2f6b 62%, #c0566b 83%, #f2a65a 100%) fixed;
}
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
.block-container {
  max-width: 800px; margin-bottom: 14vh; padding: 2rem 2.2rem 1.5rem;
  background: rgba(10,14,34,.82); border: 1px solid rgba(255,210,122,.4); border-radius: 22px;
}
.kicker { letter-spacing: .25em; font-size: .72rem; color: #ffd27a; font-weight: 600; }
.title { font-size: 2.3rem; font-weight: 800; line-height: 1.15; margin: .4rem 0 .6rem; color: #ffd27a; }
.tag { color: #dbe2f7; font-size: 1rem; margin-bottom: .8rem; }
.stats { display: flex; gap: 10px; flex-wrap: wrap; }
.stat { flex: 1; min-width: 130px; padding: 10px 12px; border-radius: 12px; text-align: center;
        background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.16); }
.stat b { display: block; font-size: 1.25rem; color: #ffd27a; }
.stat span { font-size: .7rem; color: #cdd5ee; }
.sec { font-weight: 700; color: #ffd27a; margin: 1.2rem 0 .2rem; font-size: 1.05rem; }
[data-testid="stWidgetLabel"] p { color: #eef1fb !important; }
.stButton > button { width: 100%; background: linear-gradient(90deg, #ffb347, #ff5e7e);
                     color: #1a1030; font-weight: 700; border: none; border-radius: 12px; padding: .7rem 1rem; }
.stButton > button:hover { color: #1a1030; filter: brightness(1.1); }
.result { margin-top: 1.2rem; padding: 1.4rem; border-radius: 16px; text-align: center;
          background: rgba(255,210,122,.15); border: 1px solid rgba(255,210,122,.5); }
.result .label { font-size: .75rem; letter-spacing: .2em; color: #dbe2f7; }
.result .amount { font-size: 2.5rem; font-weight: 800; color: #ffd27a; }
.result .sub { color: #dbe2f7; font-size: .9rem; }
.foot { font-size: .75rem; color: #aeb8da; text-align: center; margin-top: 1.2rem; }
.foot a { color: #ffd27a; }
</style>""", unsafe_allow_html=True)

st.markdown("""<div class="kicker">DUBAI REAL ESTATE · MACHINE LEARNING</div>
<div class="title">What is your Dubai property really worth?</div>
<div class="tag">Data-driven price estimates, learned from 168,000+ real Dubai Land Department sales.</div>
<div class="stats">
<div class="stat"><b>168K+</b><span>SALES ANALYSED</span></div>
<div class="stat"><b>2015-2023</b><span>MARKET DATA</span></div>
<div class="stat"><b>~17%</b><span>MEDIAN ERROR ON 2023</span></div>
</div>
<div class="sec">Tell us about the property</div>""", unsafe_allow_html=True)


@st.cache_resource
def load():
    model = joblib.load("model.joblib")
    cols = joblib.load("columns.joblib")
    lookup = pd.read_csv("area_lookup.csv").set_index("area_name_en")["price_per_sqm"]
    with open("meta.json") as f:
        meta = json.load(f)
    return model, cols, lookup, meta


with st.spinner("Loading the model..."):
    model, cols, lookup, meta = load()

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
    st.caption("An estimate based on past sales, not a valuation. Typical error on 2023 sales is about 17% (median).")

st.markdown("""<div class="foot">Built by Adamya Upadhyay · Data: Dubai Land Department transactions ·
<a href="https://github.com/upadhyayadamya5-bit/Dubai-Property-Price-Prediction">View code on GitHub</a></div>""",
            unsafe_allow_html=True)