import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dubai Property Price Estimator")

@st.cache_resource
def load():
    model = joblib.load("model.joblib")
    cols = joblib.load("columns.joblib")
    lookup = pd.read_csv("area_lookup.csv").set_index("area_name_en")["price_per_sqm"]
    with open("meta.json") as f:
        meta = json.load(f)
    return model, cols, lookup, meta

model, cols, lookup, meta = load()

st.title("Dubai Property Price Estimator")
st.caption("Random Forest trained on Dubai Land Department sales, 2015-2022.")

area = st.selectbox("Area", sorted(lookup.index))
size = st.number_input("Size (sqm)", min_value=20.0, max_value=2000.0, value=80.0)
rooms = st.selectbox("Rooms", [r for r in meta["rooms"] if r != "Unknown"])
ptype = st.selectbox("Property type", meta["ptype"])
subtype_opts = ["Flat", "Hotel Rooms"] if ptype == "Unit" else ["Villa"]
subtype_opts = [s for s in subtype_opts if s in meta["subtype"]] or meta["subtype"]
subtype = st.selectbox("Sub type", subtype_opts)
subtype = st.selectbox("Sub type", meta["subtype"])
offplan = st.radio("Status", ["Ready", "Off-plan"]) == "Off-plan"
parking = st.checkbox("Has parking")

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
    st.metric("Estimated price", f"AED {price:,.0f}")
    st.caption("Typical error on a 2023 test: about 17% (median). "
               "An estimate, not a valuation.")