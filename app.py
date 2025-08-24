import streamlit as st
import pandas as pd
import json

st.title("Matching")

# ------------------- Load data -------------------
with open("matches_1to1_special.json", "r", encoding="utf-8") as f:
    matches = json.load(f)

def load_jsonl(file_path):
    data = {}
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            data[d["student_number"]] = d
    return data

seniors = load_jsonl("p_rahat.jsonl")
juniors = load_jsonl("n_rahat.jsonl")

# ------------------- Selectbox -------------------
junior_number = st.selectbox(
    "Select Junior Number:",
    options=sorted(juniors.keys())
)

if junior_number:
    junior_data = juniors[junior_number]

    # ค้นหา senior คู่
    matched_senior = None
    matched_score = None
    for m in matches:
        jn = m["junior_number"]
        # สำหรับ senior พิเศษ อาจเป็น list
        if isinstance(jn, list) and junior_number in jn:
            matched_senior = m["senior_number"]
            matched_score = m["score"][jn.index(junior_number)]
            break
        elif jn == junior_number:
            matched_senior = m["senior_number"]
            matched_score = m["score"]
            break

    if matched_senior is None:
        st.warning("No match found for this junior.")
    else:
        st.write(f"Match score: {matched_score:.3f}")

        senior_data = seniors[matched_senior]

        # ------------------- Compare fields -------------------
        comparison = {}
        fields = ["color", "food", "hobby", "music"]
        for field in fields:
            junior_val = junior_data.get(field, "")
            senior_val = senior_data.get(field, "")
            comparison[field] = {
                "junior": junior_val,
                "senior": senior_val,
            }

    def format_field(field_value, field_compare=None, field_name=None):
        if not field_value:
            return ""
        
        # แยก item
        if field_name == "music":
            items = [i.strip() for i in field_value.split("/") if i.strip()]
            compare_items = [i.strip() for i in field_compare.split("/") if i.strip()] if field_compare else []
        else:
            if "," in field_value:
                items = [i.strip() for i in field_value.split(",") if i.strip()]
                compare_items = [i.strip() for i in field_compare.split(",") if i.strip()] if field_compare else []
            else:
                items = [i.strip() for i in field_value.split() if i.strip()]
                compare_items = [i.strip() for i in field_compare.split() if i.strip()] if field_compare else []

        bullets = ""
        for item in items:
            # highlight เฉพาะเมื่อ exact match กับ compare_items
            if item.lower() in [c.lower() for c in compare_items]:
                bullets += f"<li><span class='highlight'>{item}</span></li>"
            else:
                bullets += f"<li>{item}</li>"
        return f"<ul style='padding-left: 20px;'>{bullets}</ul>"

    st.markdown(f"""
    <style>
    .card {{
        width: 300px;
        min-height: 300px;
        margin: 10px;
        background-color: #F8FBFE;
        border-radius: 8px;
        z-index: 1;
        box-shadow: 0 4px 12px rgb(61 61 61 / 51%);
        display: inline-block;
        vertical-align: top;
    }}

    .tools {{
        display: flex;
        align-items: center;
        padding: 9px;
    }}

    .circle {{
        padding: 0 4px;
    }}

    .box {{
        display: inline-block;
        align-items: center;
        width: 10px;
        height: 10px;
        padding: 1px;
        border-radius: 50%;
    }}

    .red {{ background-color: #ff605c; }}
    .yellow {{ background-color: #ffbd44; }}
    .green {{ background-color: #00ca4e; }}

    .card__content {{
        padding: 12px 30px; 
        text-align: left; 
        font-size: 16px;
        line-height: 1.4;
    }}
    .highlight {{
        font-weight: bold;
        color: green;
    }}

    </style>

    <div class="card">
        <div class="tools">
            <div class="circle"><span class="red box"></span></div>
            <div class="circle"><span class="yellow box"></span></div>
            <div class="circle"><span class="green box"></span></div>
        </div>
        <div class="card__content">
            <p style="text-align: center;font-size: 13px;margin: 0;">น้องรหัส</p>
            <p style="text-align: center;"><strong style="font-size: 23px;">{junior_number}</strong></p>
            <p style="margin: 0;"><strong>Color</strong> {format_field(comparison["color"]["junior"], comparison["color"]["senior"])}</p>
            <p style="margin: 0;"><strong>Food</strong> {format_field(comparison["food"]["junior"], comparison["food"]["senior"])}</p>
            <p style="margin: 0;"><strong>Music</strong> {format_field(comparison["music"]["junior"], comparison["music"]["senior"], field_name="music")}</p>
            <p style="margin: 0;"><strong>Hobby</strong> {format_field(comparison["hobby"]["junior"], comparison["hobby"]["senior"])}</p>
        </div>
    </div>

    <div class="card">
        <div class="tools">
            <div class="circle"><span class="red box"></span></div>
            <div class="circle"><span class="yellow box"></span></div>
            <div class="circle"><span class="green box"></span></div>
        </div>
        <div class="card__content">
            <p style="text-align: center;font-size: 13px;margin: 0;">พี่รหัส</p>
            <p style="text-align: center;"><strong style="font-size: 23px;">{matched_senior}</strong></p>
            <p style="margin: 0;"><strong>Color</strong> {format_field(comparison["color"]["senior"], comparison["color"]["junior"])}</p>
            <p style="margin: 0;"><strong>Food</strong> {format_field(comparison["food"]["senior"], comparison["food"]["junior"])}</p>
            <p style="margin: 0;"><strong>Music</strong> {format_field(comparison["music"]["senior"], comparison["music"]["junior"], field_name="music")}</p>
            <p style="margin: 0;"><strong>Hobby</strong> {format_field(comparison["hobby"]["senior"], comparison["hobby"]["junior"])}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
