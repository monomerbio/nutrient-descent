"""Nutrient Descent — Plate Map Viewer.

Interactive visualization of ND experiment plate layouts.
Supports Round 0 (32 LHS baseline) and Round 1 (15 ART + 15 Optuna).

Usage:
    streamlit run app.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Nutrient Descent Plate Map", layout="wide")

BASE_DIR = Path(__file__).parent

# ─── Sidebar: Round selector (top) ────────────────────────────────────────────
st.sidebar.header("Nutrient Descent")
round_choice = st.sidebar.radio("Experiment round", ["Round 1 — ND_ROUND1_001", "Round 0 — ND_ROUND0_001"], index=0)
IS_R1 = round_choice.startswith("Round 1")

st.sidebar.divider()
st.sidebar.header("View Mode")
view_mode = st.sidebar.radio("", ["Sample Map", "Reagent Heatmap", "Composition Table"])


# ─── Load data for selected round ─────────────────────────────────────────────
@st.cache_data
def load_round(round_dir: str):
    data_dir = BASE_DIR / "data" / round_dir
    samples_df = pd.read_csv(data_dir / "samples.csv")

    with open(data_dir / "well_map.json") as f:
        well_map = json.load(f)

    with open(data_dir / "transfer_array_seed42.json") as f:
        ta_data = json.load(f)

    reagent_plate_map = ta_data["reagent_plate_map"]
    source_to_reagent = {v: k for k, v in reagent_plate_map.items()}

    # Build per-well volumes from transfer array
    well_volumes = {}
    for src, dest, vol in ta_data["transfer_array"]:
        reagent = source_to_reagent.get(src, src)
        if dest not in well_volumes:
            well_volumes[dest] = {}
        well_volumes[dest][reagent] = well_volumes[dest].get(reagent, 0) + vol

    return samples_df, well_map, ta_data, reagent_plate_map, source_to_reagent, well_volumes


if IS_R1:
    samples_df, WELL_MAP, ta_data, REAGENT_PLATE_MAP, SOURCE_TO_REAGENT, WELL_VOLUMES = load_round("round1")
    PLATE_BARCODE = "ND_ROUND1_001"

    # Build compositions from CSV
    COMPOSITIONS = {}
    for _, row in samples_df.iterrows():
        sid = row["Sample_ID"]
        comp = {col.replace("_uL", ""): int(row[col]) for col in samples_df.columns if col.endswith("_uL") and col != "Total_uL"}
        COMPOSITIONS[sid] = comp

    # NM controls get 180 uL Novel_Bio
    for i in range(1, 7):
        ctrl_id = f"NM_CTRL_{i}"
        comp = {r: 0 for r in REAGENT_PLATE_MAP}
        comp["Novel_Bio"] = 180
        COMPOSITIONS[ctrl_id] = comp

    ART_SAMPLES = sorted([s for s in WELL_MAP if s.startswith("art_")])
    OPTUNA_SAMPLES = sorted([s for s in WELL_MAP if s.startswith("optuna_")])
    NM_CONTROLS = sorted([s for s in WELL_MAP if s.startswith("NM_CTRL")])
    SAMPLE_IDS = NM_CONTROLS + ART_SAMPLES + OPTUNA_SAMPLES

else:
    samples_df, WELL_MAP, ta_data, REAGENT_PLATE_MAP, SOURCE_TO_REAGENT, WELL_VOLUMES = load_round("round0")
    PLATE_BARCODE = "ND_ROUND0_001"

    COMPOSITIONS = {}
    for _, row in samples_df.iterrows():
        sid = row["Sample_ID"]
        comp = {col.replace("_uL", ""): int(row[col]) for col in samples_df.columns if col.endswith("_uL") and col != "Total_uL"}
        COMPOSITIONS[sid] = comp

    ART_SAMPLES = []
    OPTUNA_SAMPLES = []
    NM_CONTROLS = [s for s in WELL_MAP if s.endswith("_NM")]
    SAMPLE_IDS = sorted(WELL_MAP.keys(), key=lambda s: (not s.endswith("_NM"), s))

REAGENTS = list(REAGENT_PLATE_MAP.keys())
ROWS = list("ABCDEFGH")
COLS = list(range(1, 13))

well_to_sample = {w: s for s, wells in WELL_MAP.items() for w in wells}

# ─── Sidebar: reagent selector + info ─────────────────────────────────────────
if view_mode == "Reagent Heatmap":
    selected_reagent = st.sidebar.selectbox("Reagent", REAGENTS)

st.sidebar.divider()
st.sidebar.markdown("**Experiment info**")
if IS_R1:
    st.sidebar.markdown(
        f"- **ART samples:** {len(ART_SAMPLES)} × 3 = {len(ART_SAMPLES)*3} wells\n"
        f"- **Optuna samples:** {len(OPTUNA_SAMPLES)} × 3 = {len(OPTUNA_SAMPLES)*3} wells\n"
        f"- **NM controls:** {len(NM_CONTROLS)} × 1 = {len(NM_CONTROLS)} wells\n"
        f"- **Total wells:** 96\n"
        f"- **Reagents:** 14\n"
        f"- **Volume/well:** 180 uL reagent + 20 uL seed\n"
        f"- **Seed plate:** SEED_STOCK_004, col 1\n"
        f"- **Random seed:** 42"
    )
else:
    st.sidebar.markdown(
        "- **Samples:** 32 (31 LHS + 1 Novel Media control)\n"
        "- **Replicates:** 3 per sample\n"
        "- **Total wells:** 96\n"
        "- **Reagents:** 14\n"
        "- **Volume/well:** 180 uL reagent + 20 uL seed\n"
        "- **Seed plate:** SEED_STOCK_004, col 1\n"
        "- **Random seed:** 42"
    )

st.sidebar.divider()
st.sidebar.markdown("**Reagent source plate**")
for reagent, well in REAGENT_PLATE_MAP.items():
    st.sidebar.markdown(f"- `{well}` {reagent}")

# ─── Title ────────────────────────────────────────────────────────────────────
if IS_R1:
    st.title(f"Nutrient Descent Round 1 — {PLATE_BARCODE}")
    st.caption("15 ART + 15 Optuna proposals × 3 replicates + 6 NM controls = 96 wells")
else:
    st.title(f"Nutrient Descent Round 0 — {PLATE_BARCODE}")
    st.caption("32 LHS samples (31 exploration + 1 Novel Media control) × 3 replicates = 96 wells")

sample_to_num = {s: i for i, s in enumerate(SAMPLE_IDS)}


# ─── Sample Map ───────────────────────────────────────────────────────────────
if view_mode == "Sample Map":
    st.subheader("96-Well Plate — Sample Layout")
    if IS_R1:
        st.caption("Hover for composition. **Red** = NM controls | **Blue** = ART | **Green** = Optuna")
    else:
        st.caption("Hover for composition. **Red** = Novel Media control | **Alphabet colors** = LHS samples")

    z, hover_text = [], []
    for r in ROWS:
        z_row, hover_row = [], []
        for c in COLS:
            well = f"{r}{c}"
            sample = well_to_sample[well]
            z_row.append(sample_to_num[sample])
            vols = WELL_VOLUMES.get(well, {})
            nonzero = {k: v for k, v in sorted(vols.items(), key=lambda x: -x[1]) if v > 0}
            comp_str = "<br>".join(f"  {k}: {v:.0f} uL" for k, v in nonzero.items())

            extra = ""
            if IS_R1:
                row_data = samples_df[samples_df["Sample_ID"] == sample] if sample in COMPOSITIONS and not sample.startswith("NM") else pd.DataFrame()
                if len(row_data) > 0 and "strategy" in row_data.columns:
                    extra = f"<br>Strategy: {row_data['strategy'].iloc[0]}"
                source = "ART" if sample.startswith("art_") else ("Optuna" if sample.startswith("optuna_") else "Control")
                extra = f"<br>Source: {source}{extra}"

            hover_row.append(
                f"<b>{well}</b> — {sample}{extra}<br>"
                f"<b>Composition ({sum(vols.values()):.0f} uL):</b><br>{comp_str}"
            )
        z.append(z_row)
        hover_text.append(hover_row)

    # Build colorscale
    n_total = len(SAMPLE_IDS)
    if IS_R1:
        art_blues = px.colors.sample_colorscale("Blues", [0.35 + 0.65 * i / max(len(ART_SAMPLES) - 1, 1) for i in range(len(ART_SAMPLES))])
        optuna_greens = px.colors.sample_colorscale("Greens", [0.35 + 0.65 * i / max(len(OPTUNA_SAMPLES) - 1, 1) for i in range(len(OPTUNA_SAMPLES))])
        color_map = (
            ["rgb(255, 50, 50)"] * len(NM_CONTROLS)
            + list(art_blues)
            + list(optuna_greens)
        )
    else:
        palette = px.colors.qualitative.Alphabet + px.colors.qualitative.Dark24
        color_map = [
            "rgb(255, 50, 50)" if SAMPLE_IDS[i].endswith("_NM") else palette[i % len(palette)]
            for i in range(n_total)
        ]

    colorscale = []
    for i, clr in enumerate(color_map):
        colorscale += [[i / n_total, clr], [(i + 1) / n_total, clr]]

    fig = go.Figure(data=go.Heatmap(
        z=z, x=[str(c) for c in COLS], y=ROWS,
        hovertext=hover_text, hoverinfo="text",
        colorscale=colorscale, showscale=False,
        xgap=3, ygap=3,
    ))

    for i, r in enumerate(ROWS):
        for j, c in enumerate(COLS):
            well = f"{r}{c}"
            sample = well_to_sample[well]
            if IS_R1:
                if sample.startswith("NM_CTRL"):
                    label = "NM"
                elif sample.startswith("art_r1_sample"):
                    label = "A" + sample.replace("art_r1_sample", "")
                elif sample.startswith("optuna_r1_sample"):
                    label = "O" + sample.replace("optuna_r1_sample", "")
                else:
                    label = sample[:4]
            else:
                label = "NM" if sample.endswith("_NM") else sample.replace("S0", "").lstrip("0") or "0"
            fig.add_annotation(x=str(c), y=r, text=f"<b>{label}</b>", showarrow=False, font=dict(size=10, color="white"))

    fig.update_layout(
        height=450,
        xaxis=dict(title="Column", side="top", dtick=1),
        yaxis=dict(title="Row", autorange="reversed"),
        margin=dict(l=40, r=40, t=60, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Legend / replicate table
    if IS_R1:
        cols_per_row = 3
        st.subheader("ART Proposals (Blue)")
        for i in range(0, len(ART_SAMPLES), cols_per_row):
            ui_cols = st.columns(cols_per_row)
            for j, s in enumerate(ART_SAMPLES[i:i+cols_per_row]):
                wells = WELL_MAP[s]
                row_data = samples_df[samples_df["Sample_ID"] == s]
                strat = row_data["strategy"].iloc[0] if len(row_data) > 0 else ""
                ui_cols[j].markdown(f"**{s}** ({strat}): `{', '.join(wells)}`")

        st.subheader("Optuna Proposals (Green)")
        for i in range(0, len(OPTUNA_SAMPLES), cols_per_row):
            ui_cols = st.columns(cols_per_row)
            for j, s in enumerate(OPTUNA_SAMPLES[i:i+cols_per_row]):
                wells = WELL_MAP[s]
                row_data = samples_df[samples_df["Sample_ID"] == s]
                strat = row_data["strategy"].iloc[0] if len(row_data) > 0 else ""
                ui_cols[j].markdown(f"**{s}** ({strat}): `{', '.join(wells)}`")

        st.subheader("Novel Media Controls (Red)")
        ui_cols = st.columns(6)
        for i, s in enumerate(NM_CONTROLS):
            ui_cols[i].markdown(f"**{s}**: `{WELL_MAP[s][0]}`")
    else:
        st.subheader("Sample Replicates")
        cols_per_row = 4
        sample_list = sorted(WELL_MAP.keys())
        for i in range(0, len(sample_list), cols_per_row):
            ui_cols = st.columns(cols_per_row)
            for j, s in enumerate(sample_list[i:i+cols_per_row]):
                wells = WELL_MAP[s]
                marker = " (Novel Media)" if s.endswith("_NM") else ""
                ui_cols[j].markdown(f"**{s}**{marker}: `{', '.join(wells)}`")


# ─── Reagent Heatmap ──────────────────────────────────────────────────────────
elif view_mode == "Reagent Heatmap":
    st.subheader(f"Reagent Heatmap — {selected_reagent} (uL)")
    st.caption(f"Source well on reagent plate: **{REAGENT_PLATE_MAP[selected_reagent]}**")

    z, hover_text = [], []
    for r in ROWS:
        z_row, hover_row = [], []
        for c in COLS:
            well = f"{r}{c}"
            sample = well_to_sample[well]
            vol = COMPOSITIONS.get(sample, {}).get(selected_reagent, 0)
            z_row.append(vol)
            hover_row.append(f"<b>{well}</b> — {sample}<br>{selected_reagent}: {vol} uL")
        z.append(z_row)
        hover_text.append(hover_row)

    fig = go.Figure(data=go.Heatmap(
        z=z, x=[str(c) for c in COLS], y=ROWS,
        hovertext=hover_text, hoverinfo="text",
        colorscale="YlOrRd", colorbar=dict(title="uL"),
        xgap=3, ygap=3,
    ))

    for i, r in enumerate(ROWS):
        for j, c in enumerate(COLS):
            well = f"{r}{c}"
            vol = COMPOSITIONS.get(well_to_sample[well], {}).get(selected_reagent, 0)
            fig.add_annotation(x=str(c), y=r, text=str(vol) if vol > 0 else "", showarrow=False,
                               font=dict(size=10, color="black" if vol < 25 else "white"))

    fig.update_layout(
        height=450,
        xaxis=dict(title="Column", side="top", dtick=1),
        yaxis=dict(title="Row", autorange="reversed"),
        margin=dict(l=40, r=40, t=60, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

    all_vols = [COMPOSITIONS.get(well_to_sample[f"{r}{c}"], {}).get(selected_reagent, 0) for r in ROWS for c in COLS]
    nonzero = [v for v in all_vols if v > 0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Wells with reagent", len(nonzero))
    c2.metric("Min (uL)", min(nonzero) if nonzero else 0)
    c3.metric("Max (uL)", max(nonzero) if nonzero else 0)
    c4.metric("Mean (uL)", f"{np.mean(nonzero):.1f}" if nonzero else "0")


# ─── Composition Table ────────────────────────────────────────────────────────
elif view_mode == "Composition Table":
    st.subheader("Full Composition Table")

    highlight_sample = st.selectbox("Highlight sample", ["All"] + sorted(WELL_MAP.keys()))

    rows = []
    for sample in sorted(COMPOSITIONS.keys()):
        comp = COMPOSITIONS[sample]
        wells = WELL_MAP.get(sample, [])
        if IS_R1:
            source = "ART" if sample.startswith("art_") else ("Optuna" if sample.startswith("optuna_") else "Control")
            row_data = samples_df[samples_df["Sample_ID"] == sample]
            strat = row_data["strategy"].iloc[0] if len(row_data) > 0 and "strategy" in row_data.columns else ""
            row = {"Sample": sample, "Source": source, "Strategy": strat, "Wells": ", ".join(wells), **comp, "Total": sum(comp.values())}
        else:
            row = {"Sample": sample, "Wells": ", ".join(wells), **comp, "Total": sum(comp.values())}
        rows.append(row)

    df = pd.DataFrame(rows)

    if highlight_sample != "All":
        def highlight_row(row):
            return ["background-color: #fff3cd"] * len(row) if row["Sample"] == highlight_sample else [""] * len(row)
        st.dataframe(df.style.apply(highlight_row, axis=1), use_container_width=True, height=600)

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
                st.markdown(f"- {k}: **{v} uL** ({v/180*100:.0f}%)")
        with det_cols[1]:
            st.markdown("**Absent reagents:**")
            for k in zero:
                st.markdown(f"- ~~{k}~~")
    else:
        st.dataframe(df, use_container_width=True, height=600)

    fname = f"nd_round{'1' if IS_R1 else '0'}_compositions.csv"
    st.download_button("Download CSV", df.to_csv(index=False), fname, "text/csv")
