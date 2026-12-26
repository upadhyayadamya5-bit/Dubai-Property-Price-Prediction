import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dubai Property Price Estimator", page_icon="🏙️", layout="centered")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stApp * { font-family: 'Poppins', sans-serif; }
.stApp { color: #ffffff; }

/* ---------- Background: night sky, stars, sunset glow, skyline ---------- */
.stApp {
  background:
    url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 260' preserveAspectRatio='none'><g fill='rgb(52,38,92)' opacity='.8'><rect x='30' y='120' width='60' height='140'/><rect x='170' y='90' width='50' height='170'/><rect x='330' y='110' width='55' height='150'/><rect x='480' y='70' width='45' height='190'/><rect x='590' y='130' width='60' height='130'/><rect x='760' y='80' width='50' height='180'/><rect x='900' y='125' width='55' height='135'/><rect x='1040' y='95' width='50' height='165'/><rect x='1120' y='135' width='60' height='125'/></g><g fill='rgb(7,9,22)'><rect x='0' y='170' width='70' height='90'/><rect x='80' y='140' width='50' height='120'/><rect x='140' y='185' width='80' height='75'/><rect x='230' y='115' width='48' height='145'/><rect x='288' y='160' width='90' height='100'/><rect x='390' y='100' width='42' height='160'/><rect x='442' y='150' width='70' height='110'/><rect x='525' y='175' width='60' height='85'/><polygon points='640,260 660,150 672,80 680,30 686,6 692,30 700,80 712,150 732,260'/><rect x='745' y='120' width='52' height='140'/><rect x='808' y='165' width='75' height='95'/><rect x='893' y='105' width='46' height='155'/><rect x='949' y='150' width='66' height='110'/><rect x='1025' y='125' width='42' height='135'/><rect x='1078' y='170' width='70' height='90'/><rect x='1155' y='140' width='45' height='120'/></g><g fill='rgb(255,205,110)' opacity='.85'><rect x='14' y='190' width='4' height='4'/><rect x='50' y='225' width='4' height='4'/><rect x='95' y='160' width='4' height='4'/><rect x='108' y='190' width='4' height='4'/><rect x='158' y='205' width='4' height='4'/><rect x='245' y='135' width='4' height='4'/><rect x='258' y='170' width='4' height='4'/><rect x='305' y='185' width='4' height='4'/><rect x='402' y='120' width='4' height='4'/><rect x='412' y='155' width='4' height='4'/><rect x='455' y='175' width='4' height='4'/><rect x='540' y='195' width='4' height='4'/><rect x='684' y='100' width='3' height='3'/><rect x='686' y='150' width='3' height='3'/><rect x='757' y='140' width='4' height='4'/><rect x='830' y='185' width='4' height='4'/><rect x='905' y='125' width='4' height='4'/><rect x='965' y='170' width='4' height='4'/><rect x='1035' y='145' width='4' height='4'/><rect x='1092' y='190' width='4' height='4'/><rect x='1168' y='165' width='4' height='4'/></g></svg>") bottom center / 100% 28vh no-repeat fixed,
    radial-gradient(circle at 50% 96%, rgba(255,175,70,.95) 0%, rgba(255,94,126,.45) 22%, transparent 52%) fixed,
    radial-gradient(1.5px 1.5px at 12% 14%, #fff, transparent) fixed,
    radial-gradient(1.5px 1.5px at 28% 8%, #fff, transparent) fixed,
    radial-gradient(1px 1px at 41% 22%, #fff, transparent) fixed,
    radial-gradient(1.5px 1.5px at 57% 11%, #fff, transparent) fixed,
    radial-gradient(1px 1px at 69% 26%, #fff, transparent) fixed,
    radial-gradient(1.5px 1.5px at 83% 9%, #fff, transparent) fixed,
    radial-gradient(1px 1px at 92% 20%, #fff, transparent) fixed,
    linear-gradient(180deg, #060a1d 0%, #11204d 34%, #4a2f6b 62%, #c0566b 83%, #f2a65a 100%) fixed;
}
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }

/* ---------- Glass card ---------- */
.block-container {
  max-width: 800px; margin-top: 1.2rem; margin-bottom: 14vh; padding: 2.4rem 2.6rem 1.8rem;
  background: rgba(10,14,34,.66); backdrop-filter: blur(12px);
  border: 1px solid rgba(255,210,122,.38); border-radius: 24px;
  box-shadow: 0 0 60px rgba(255,140,80,.18), 0 25px 70px rgba(0,0,0,.55);
}

/* ---------- Text ---------- */
.kicker { letter-spacing: .26em; font-size: .72rem; color: #ffd27a; font-weight: 600; }
.title {
  font-size: 2.7rem; font-weight: 800; line-height: 1.12; margin: .5rem 0 .7rem;
  background: linear-gradient(90deg, #ffd27a, #ff8fa3, #ffd27a); background-size: 200% auto;
  -webkit-background-clip: text; background-clip: text; color: transparent;
  animation: shine 6s linear infinite;
}
@keyframes shine { to { background-position: 200% center; } }
.tag { color: #dbe2f7; font-size: 1.05rem; margin-bottom: 1rem; }
.stats { display: flex; gap: 12px; flex-wrap: wrap; margin: .4rem 0 .2rem; }
.stat {
  flex: 1; min-width: 140px; padding: 12px 14px; border-radius: 14px; text-align: center;
  background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.16);
}
.stat b { display: block; font-size: 1.35rem; color: #ffd27a; }
.stat span { font-size: .72rem; color: #cdd5ee; letter-spacing: .04em; }
.sec { font-weight: 700; color: #ffd27a; margin: 1.5rem 0 .3rem; font-size: 1.1rem; }

/* ---------- Inputs ---------- */
[data-testid="stWidgetLabel"] p { color: #eef1fb !important; font-weight: 500; }
[data-baseweb="select"] > div, [data-baseweb="input"] > div, .stNumberInput input {
  background: rgba(255,255,255,.07) !important; border: 1px solid rgba(255,255,255,.2) !important;
  border-radius: 12px !important; color: #fff !important;
}
[data-baseweb="select"] > div:focus-within, [data-baseweb="input"] > div:focus-within {
  border-color: #ffb347 !important; box-shadow: 0 0 0 2px rgba(255,179,71,.35) !important;
}

/* ---------- Button ---------- */
.stButton > button {
  width: 100%; background: linear-gradient(90deg, #ffb347, #ff5e7e); color: #1a1030;
  font-weight: 700; font-size: 1.05rem; border: none; border-radius: 14px;
  padding: .8rem 1rem; margin-top: .8rem; animation: pulse 2.6s ease-in-out infinite;
}
@keyframes pulse { 0%,100% { box-shadow: 0 0 0 0 rgba(255,150,90,.55); } 50% { box-shadow: 0 0 24px 6px rgba(255,150,90,.45); } }
.stButton > button:hover { filter: brightness(1.1); transform: translateY(-2px); color: #1a1030; }

/* ---------- Result ---------- */
.result {
  margin-top: 1.4rem; padding: 1.6rem; border-radius: 18px; text-align: center;
  background: linear-gradient(135deg, rgba(255,210,122,.22), rgba(255,94,126,.22));
  border: 1px solid rgba(255,210,122,.55); box-shadow: 0 0 40px rgba(255,170,80,.28);
}
.result .label { font-size: .75rem; letter-spacing: .2em; color: #dbe2f7; }
.result .amount { font-size: 2.7rem; font-weight: 800; color: #ffd27a; text-shadow: 0 0 24px rgba(255,190,90,.6); }
.result .sub { color: #dbe2f7; font-size: .92rem; }
.foot { font-size: .75rem; color: #aeb8da; text-align: center; margin-top: 1.5rem; }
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