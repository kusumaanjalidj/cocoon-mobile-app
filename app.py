import re
from collections import defaultdict

import streamlit as st
import pandas as pd
import plotly.express as px
from PIL import Image
import pytesseract

st.set_page_config(page_title="Cocoon Classification Dashboard", page_icon="🧵", layout="wide")

st.title("🧵 Silkworm Cocoon Classification")
st.write("Upload your model output image to view class counts, a pie chart, confidence graph, and workflow.")

uploaded = st.file_uploader("Choose output image", type=["png", "jpg", "jpeg", "webp"])

def extract_rows(image):
    # OCR reads text printed in the output screenshot.
    text = pytesseract.image_to_string(image, config="--psm 6")
    rows = []
    # Supports lines such as: "Cocoon class: stained confidence: 97.65%"
    # and detection labels such as: "stained 0.97" or "pierced 0.96".
    pattern1 = re.compile(
        r"(?:cocoon\s*)?class\s*[:\-]?\s*([a-zA-Z][a-zA-Z _-]*?)\s*[,;]?\s*confidence\s*[:=]?\s*(\d+(?:\.\d+)?)\s*%?",
        re.I
    )
    pattern2 = re.compile(
        r"\b(stained|double|pierced|flimsy|good)\b[^\d\n]{0,20}(\d?\.\d{1,4}|\d{2,3}(?:\.\d+)?)\s*%?",
        re.I
    )
    for line in text.splitlines():
        line = line.strip()
        m = pattern1.search(line)
        if m:
            label = re.sub(r"[_-]+", " ", m.group(1)).strip().title()
            conf = float(m.group(2))
            if conf <= 1:
                conf *= 100
            rows.append({"Class": label, "Confidence (%)": min(conf, 100.0)})
            continue
        m = pattern2.search(line)
        if m:
            label = m.group(1).title()
            conf = float(m.group(2))
            if conf <= 1:
                conf *= 100
            rows.append({"Class": label, "Confidence (%)": min(conf, 100.0)})
    # Remove accidental duplicate OCR detections while preserving order.
    seen, unique = set(), []
    for r in rows:
        key = (r["Class"].lower(), round(r["Confidence (%)"], 1))
        if key not in seen:
            seen.add(key)
            unique.append(r)
    return text, unique

if uploaded:
    image = Image.open(uploaded).convert("RGB")
    st.subheader("Uploaded image")
    st.image(image, use_container_width=True)

    with st.spinner("Reading classification labels from the image..."):
        raw_text, rows = extract_rows(image)

    st.subheader("Extracted classification results")
    if rows:
        st.caption("Please check the extracted values. OCR can misread tilted, blurry, or small text.")
        df = pd.DataFrame(rows)
    else:
        st.warning("Could not confidently read class names and confidence values from this image. Enter the results manually below, or upload a clearer screenshot.")
        df = pd.DataFrame([
            {"Class": "Stained", "Confidence (%)": 97.0},
            {"Class": "Double", "Confidence (%)": 96.0},
            {"Class": "Pierced", "Confidence (%)": 95.0},
        ])

    edited = st.data_editor(
        df,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Class": st.column_config.TextColumn("Class name", required=True),
            "Confidence (%)": st.column_config.NumberColumn("Confidence (%)", min_value=0.0, max_value=100.0, format="%.2f", required=True),
        },
        key="results_editor",
    )

    edited = edited.dropna(subset=["Class"])
    edited["Class"] = edited["Class"].astype(str).str.strip().str.title()
    edited["Confidence (%)"] = pd.to_numeric(edited["Confidence (%)"], errors="coerce")
    edited = edited.dropna(subset=["Confidence (%)"])
    edited = edited[(edited["Class"] != "") & (edited["Confidence (%)"] >= 0) & (edited["Confidence (%)"] <= 100)]

    if not edited.empty:
        counts = edited["Class"].value_counts().rename_axis("Class").reset_index(name="Count")
        avg = edited.groupby("Class", as_index=False)["Confidence (%)"].mean()

        st.subheader("📊 Charts")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Pie chart — number of cocoons in each class**")
            fig_pie = px.pie(counts, names="Class", values="Count", hole=0.25)
            st.plotly_chart(fig_pie, use_container_width=True)
        with c2:
            st.markdown("**Graph — average confidence by class**")
            fig_bar = px.bar(avg, x="Class", y="Confidence (%)", text_auto=".1f", range_y=[0, 100])
            st.plotly_chart(fig_bar, use_container_width=True)

        st.subheader("🔄 Project flowchart")
        st.graphviz_chart("""
        digraph {
          rankdir=LR;
          node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#527A9A"];
          A [label="Upload output image"];
          B [label="Read text (OCR)"];
          C [label="Check / edit results"];
          D [label="Count cocoon classes"];
          E [label="Create pie chart & graph"];
          A -> B -> C -> D -> E;
        }
        """)

        csv = edited.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download extracted results (CSV)", csv, "cocoon_results.csv", "text/csv")
    else:
        st.info("Add at least one valid class row to generate charts.")

    with st.expander("OCR text read from the image"):
        st.text(raw_text if raw_text.strip() else "No readable text found.")
else:
    st.info("Start by uploading a JPG or PNG screenshot of your cocoon model output.")
    st.graphviz_chart("""
    digraph {
      rankdir=LR;
      node [shape=box, style="rounded,filled", fillcolor="#EAF2F8", color="#527A9A"];
      A [label="Choose image"];
      B [label="Extract classes"];
      C [label="Pie chart"];
      D [label="Confidence graph"];
      A -> B -> C;
      B -> D;
    }
    """)

st.caption("Note: This starter app reads text from an output screenshot. It does not run your original cocoon AI model. Check OCR results before using the charts.")
