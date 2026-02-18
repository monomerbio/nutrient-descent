"""Nutrient Descent Round 1 — Plate Map Viewer.

Interactive visualization of the ND_ROUND1_001 96-well plate layout.
30 samples (15 ART + 15 Optuna) x 3 replicates + 6 Novel Media controls = 96 wells.

Usage:
    streamlit run plate_viewer_r1.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="ND Round 1 Plate Map", layout="wide")
st.title("Nutrient Descent Round 1 — ND_ROUND1_001 Plate Map")

# --- Load data from files ---
DATA_DIR = Path(__file__).parent / "data" / "round1"

samples_df = pd.read_csv(DATA_DIR / "samples.csv")

with open(DATA_DIR / "well_map.json") as f:
    WELL_MAP = json.load(f)

with open(DATA_DIR / "transfer_array_seed42.json") as f:
    ta_data = json.load(f)

REAGENT_PLATE_MAP = ta_data["reagent_plate_map"]
SOURCE_TO_REAGENT = {v: k for k, v in REAGENT_PLATE_MAP.items()}

# Build compositions dict from CSV (R1 samples only)
COMPOSITIONS = {}
for _, row in samples_df.iterrows():
    sid = row["Sample_ID"]
    comp = {}
    for col in samples_df.columns:
        if col.endswith("_uL") and col != "Total_uL":
            reagent = col.replace("_uL", "")
            comp[reagent] = int(row[col])
    COMPOSITIONS[sid] = comp

# Add NM controls
for i in range(1, 7):
    ctrl_id = f"NM_CTRL_{i}"
    comp = {r: 0 for r in REAGENT_PLATE_MAP}
    comp["Novel_Bio"] = 180
    COMPOSITIONS[ctrl_id] = comp

# Build per-well volume breakdown from transfer array
WELL_VOLUMES = {}
for src, dest, vol in ta_data["transfer_array"]:
    reagent = SOURCE_TO_REAGENT.get(src, src)
    if dest not in WELL_VOLUMES:
        WELL_VOLUMES[dest] = {}
    WELL_VOLUMES[dest][reagent] = WELL_VOLUMES[dest].get(reagent, 0) + vol

REAGENTS = list(REAGENT_PLATE_MAP.keys())
ROWS = list("ABCDEFGH")
COLS = list(range(1, 13))

# Build well -> sample lookup
well_to_sample = {}
for sample, wells in WELL_MAP.items():
    for w in wells:
        well_to_sample[w] = sample

# Categorize samples
ART_SAMPLES = sorted([s for s in WELL_MAP if s.startswith("art_")])
OPTUNA_SAMPLES = sorted([s for s in WELL_MAP if s.startswith("optuna_")])
NM_CONTROLS = sorted([s for s in WELL_MAP if s.startswith("NM_CTRL")])

# --- Sidebar ---
st.sidebar.header("View Mode")
view_mode = st.sidebar.radio("", ["Sample Map", "Reagent Heatmap", "Composition Table"])

if view_mode == "Reagent Heatmap":
    selected_reagent = st.sidebar.selectbox("Reagent", REAGENTS)

st.sidebar.divider()
st.sidebar.markdown("**Experiment info**")
st.sidebar.markdown(
    f"- **ART samples:** {len(ART_SAMPLES)} (x3 replicates = {len(ART_SAMPLES)*3} wells)\n"
    f"- **Optuna samples:** {len(OPTUNA_SAMPLES)} (x3 replicates = {len(OPTUNA_SAMPLES)*3} wells)\n"
    f"- **NM controls:** {len(NM_CONTROLS)} (x1 = {len(NM_CONTROLS)} wells)\n"
    f"- **Total wells:** 96\n"
    f"- **Reagents:** 14 (no Novel_Bio in R1 proposals)\n"
    f"- **Volume/well:** 180 uL reagent + 20 uL seed\n"
    f"- **Random seed:** 42"
)

st.sidebar.divider()
st.sidebar.markdown("**Reagent source plate**")
for reagent, well in REAGENT_PLATE_MAP.items():
    st.sidebar.markdown(f"- `{well}` {reagent}")

# Assign numeric IDs to samples for color coding
# Group: NM controls first, then ART, then Optuna
all_sample_ids = NM_CONTROLS + ART_SAMPLES + OPTUNA_SAMPLES
sample_to_num = {s: i for i, s in enumerate(all_sample_ids)}

# --- Sample Map View ---
if view_mode == "Sample Map":
    st.subheader("96-Well Plate — Sample Layout")
    st.caption(
        "Hover for composition. "
        "**Red** = NM controls, **Blue** = ART proposals, **Green** = Optuna proposals."
    )

    z = []
    hover_text = []
    for r in ROWS:
        z_row = []
        hover_row = []
        for c in COLS:
            well = f"{r}{c}"
            sample = well_to_sample[well]
            z_row.append(sample_to_num[sample])
            vols = WELL_VOLUMES.get(well, {})
            nonzero = {k: v for k, v in sorted(vols.items(), key=lambda x: -x[1]) if v > 0}
            comp_str = "<br>".join(f"  {k}: {v:.0f} uL" for k, v in nonzero.items())

            # Strategy info
            strategy = ""
            if sample in COMPOSITIONS:
                row_data = samples_df[samples_df["Sample_ID"] == sample]
                if len(row_data) > 0 and "strategy" in row_data.columns:
                    strategy = f"<br>Strategy: {row_data['strategy'].iloc[0]}"

            source = ""
            if sample.startswith("art_"):
                source = "ART"
            elif sample.startswith("optuna_"):
                source = "Optuna"
            elif sample.startswith("NM_"):
                source = "Control"

            hover_row.append(
                f"<b>{well}</b> — {sample}<br>"
                f"Source: {source}{strategy}<br>"
                f"<b>Composition ({sum(vols.values()):.0f} uL):</b><br>{comp_str}"
            )
        z.append(z_row)
        hover_text.append(hover_row)

    # Color scale: NM=red, ART=blues, Optuna=greens
    n_total = len(all_sample_ids)
    palette = px.colors.qualitative.Alphabet + px.colors.qualitative.Dark24

    # ART blues
    art_blues = px.colors.sample_colorscale("Blues", [0.3 + 0.7 * i / max(len(ART_SAMPLES) - 1, 1) for i in range(len(ART_SAMPLES))])
    # Optuna greens
    optuna_greens = px.colors.sample_colorscale("Greens", [0.3 + 0.7 * i / max(len(OPTUNA_SAMPLES) - 1, 1) for i in range(len(OPTUNA_SAMPLES))])

    color_map = []
    # NM controls
    for _ in NM_CONTROLS:
        color_map.append("rgb(255, 50, 50)")
    # ART
    for c in art_blues:
        color_map.append(c)
    # Optuna
    for c in optuna_greens:
        color_map.append(c)

    colorscale = []
    for i, clr in enumerate(color_map):
        lo = i / n_total
        hi = (i + 1) / n_total
        colorscale.append([lo, clr])
        colorscale.append([hi, clr])

    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=[str(c) for c in COLS],
            y=ROWS,
            hovertext=hover_text,
            hoverinfo="text",
            colorscale=colorscale,
            showscale=False,
            xgap=3,
            ygap=3,
        )
    )

    # Add labels in each cell
    for i, r in enumerate(ROWS):
        for j, c in enumerate(COLS):
            well = f"{r}{c}"
            sample = well_to_sample[well]
            if sample.startswith("NM_CTRL"):
                label = "NM"
            elif sample.startswith("art_r1_sample"):
                label = "A" + sample.replace("art_r1_sample", "")
            elif sample.startswith("optuna_r1_sample"):
                label = "O" + sample.replace("optuna_r1_sample", "")
            else:
                label = sample[:4]
            fig.add_annotation(
                x=str(c), y=r,
                text=f"<b>{label}</b>",
                showarrow=False,
                font=dict(size=10, color="white"),
            )

    fig.update_layout(
        height=450,
        xaxis=dict(title="Column", side="top", dtick=1),
        yaxis=dict(title="Row", autorange="reversed"),
        margin=dict(l=40, r=40, t=60, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Replicate legend by group
    st.subheader("ART Proposals (Blue)")
    cols_per_row = 3
    for i in range(0, len(ART_SAMPLES), cols_per_row):
        row_samples = ART_SAMPLES[i : i + cols_per_row]
        ui_cols = st.columns(cols_per_row)
        for j, s in enumerate(row_samples):
            wells = WELL_MAP[s]
            row_data = samples_df[samples_df["Sample_ID"] == s]
            strat = row_data["strategy"].iloc[0] if len(row_data) > 0 else ""
            ui_cols[j].markdown(f"**{s}** ({strat}): `{', '.join(wells)}`")

    st.subheader("Optuna Proposals (Green)")
    for i in range(0, len(OPTUNA_SAMPLES), cols_per_row):
        row_samples = OPTUNA_SAMPLES[i : i + cols_per_row]
        ui_cols = st.columns(cols_per_row)
        for j, s in enumerate(row_samples):
            wells = WELL_MAP[s]
            row_data = samples_df[samples_df["Sample_ID"] == s]
            strat = row_data["strategy"].iloc[0] if len(row_data) > 0 else ""
            ui_cols[j].markdown(f"**{s}** ({strat}): `{', '.join(wells)}`")

    st.subheader("Novel Media Controls (Red)")
    ui_cols = st.columns(6)
    for i, s in enumerate(NM_CONTROLS):
        wells = WELL_MAP[s]
        ui_cols[i].markdown(f"**{s}**: `{wells[0]}`")

# --- Reagent Heatmap View ---
elif view_mode == "Reagent Heatmap":
    st.subheader(f"Reagent Heatmap — {selected_reagent} (uL)")
    st.caption(f"Source well on reagent plate: **{REAGENT_PLATE_MAP[selected_reagent]}**")

    z = []
    hover_text = []
    for r in ROWS:
        z_row = []
        hover_row = []
        for c in COLS:
            well = f"{r}{c}"
            sample = well_to_sample[well]
            comp = COMPOSITIONS.get(sample, {})
            vol = comp.get(selected_reagent, 0)
            z_row.append(vol)
            hover_row.append(f"<b>{well}</b> — {sample}<br>{selected_reagent}: {vol} uL")
        z.append(z_row)
        hover_text.append(hover_row)

    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=[str(c) for c in COLS],
            y=ROWS,
            hovertext=hover_text,
            hoverinfo="text",
            colorscale="YlOrRd",
            colorbar=dict(title="uL"),
            xgap=3,
            ygap=3,
        )
    )

    # Volume annotations
    for i, r in enumerate(ROWS):
        for j, c in enumerate(COLS):
            well = f"{r}{c}"
            sample = well_to_sample[well]
            comp = COMPOSITIONS.get(sample, {})
            vol = comp.get(selected_reagent, 0)
            fig.add_annotation(
                x=str(c), y=r,
                text=str(vol) if vol > 0 else "",
                showarrow=False,
                font=dict(size=10, color="black" if vol < 25 else "white"),
            )

    fig.update_layout(
        height=450,
        xaxis=dict(title="Column", side="top", dtick=1),
        yaxis=dict(title="Row", autorange="reversed"),
        margin=dict(l=40, r=40, t=60, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Stats
    all_vols = [COMPOSITIONS.get(well_to_sample[f"{r}{c}"], {}).get(selected_reagent, 0) for r in ROWS for c in COLS]
    nonzero = [v for v in all_vols if v > 0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Wells with reagent", len(nonzero))
    c2.metric("Min (uL)", min(nonzero) if nonzero else 0)
    c3.metric("Max (uL)", max(nonzero) if nonzero else 0)
    c4.metric("Mean (uL)", f"{np.mean(nonzero):.1f}" if nonzero else "0")

# --- Composition Table View ---
elif view_mode == "Composition Table":
    st.subheader("Full Composition Table")

    highlight_sample = st.selectbox(
        "Highlight sample",
        ["All"] + sorted(WELL_MAP.keys()),
    )

    rows = []
    for sample in sorted(COMPOSITIONS.keys()):
        comp = COMPOSITIONS[sample]
        wells = WELL_MAP.get(sample, [])
        source = "ART" if sample.startswith("art_") else ("Optuna" if sample.startswith("optuna_") else "Control")

        # Get strategy
        row_data = samples_df[samples_df["Sample_ID"] == sample]
        strat = row_data["strategy"].iloc[0] if len(row_data) > 0 and "strategy" in row_data.columns else ""

        row = {"Sample": sample, "Source": source, "Strategy": strat, "Wells": ", ".join(wells), **comp, "Total": sum(comp.values())}
        rows.append(row)

    df = pd.DataFrame(rows)

    if highlight_sample != "All":
        def highlight_row(row):
            if row["Sample"] == highlight_sample:
                return ["background-color: #fff3cd"] * len(row)
            return [""] * len(row)
        styled = df.style.apply(highlight_row, axis=1)
        st.dataframe(styled, use_container_width=True, height=600)

        # Detail card
        comp = COMPOSITIONS[highlight_sample]
        wells = WELL_MAP.get(highlight_sample, [])
        st.markdown(f"### {highlight_sample}")
        st.markdown(f"**Wells:** {', '.join(wells)}")
        nonzero = {k: v for k, v in comp.items() if v > 0}
        zero = [k for k, v in comp.items() if v == 0]

        det_cols = st.columns(2)
        with det_cols[0]:
            st.markdown("**Present reagents:**")
            for k, v in nonzero.items():
                pct = v / 180 * 100
                st.markdown(f"- {k}: **{v} uL** ({pct:.0f}%)")
        with det_cols[1]:
            st.markdown("**Absent reagents:**")
            for k in zero:
                st.markdown(f"- ~~{k}~~")
    else:
        st.dataframe(df, use_container_width=True, height=600)

    csv = df.to_csv(index=False)
    st.download_button("Download CSV", csv, "nd_round1_compositions.csv", "text/csv")
