# Nutrient Descent

Autonomous media optimization for *Vibrio natriegens* on a robotic workcell, comparing two optimization algorithms head-to-head.

This experiment runs on [Monomer Bio's](https://monomerbio.com) Levi Montalcini workcell — a fully automated cell culture platform with a Kawasaki robot arm, Opentrons Flex liquid handler, Liconic incubators, and a Tecan plate reader.

## Experiment Overview

We're comparing **[Optuna](https://optuna.org/)** (Bayesian optimization) against **ART** (Adaptive Resonance Theory) for optimizing *V. natriegens* growth media across a 14-dimensional reagent space.

Both algorithms start from the same shared training data (Round 0), then independently propose new compositions each round. The robot prepares everything, seeds with bacteria, and monitors growth — no human in the loop.

### How It Works

**Round 0 — Shared Baseline:**
32 Latin Hypercube Sampled compositions (31 exploration + 1 Novel Media control) x 3 replicates = 96 wells. Both algorithms train on this identical dataset.

**Round 1+ — Head-to-Head:**
Each round, a fresh 96-well plate is prepared:

| Source | Samples | Replicates | Wells |
|--------|---------|------------|-------|
| Optuna proposals | 15 | x3 | 45 |
| ART proposals | 15 | x3 | 45 |
| Positive controls | 6 | x1 | 6 |
| **Total** | | | **96** |

All 96 wells are randomly scattered across the plate (no spatial bias). Each round:
1. Algorithms propose 15 compositions each based on prior data
2. Robot prepares the compound plate from reagent stocks
3. Robot seeds all wells with *V. natriegens*
4. Plate reader monitors OD600 every 5 minutes for hours

### Objective

**Maximize delta OD600** — the change in absorbance over the monitoring period, reflecting growth rate. Raw OD600 isn't a reliable objective because different media components can affect baseline absorbance independent of cell growth.

### Reagent Space

14 components on a 24-well stock plate. Each well receives 180 uL reagent mixture + 20 uL seed culture = 200 uL total.

| Well | Reagent | Stock Concentration |
|------|---------|-------------------|
| A1 | Novel_Bio | Proprietary base medium |
| B1 | Yeast_Extract | 100 mg/mL |
| C1 | Glycerol | 100% |
| D1 | Glucose | 100 mg/mL |
| A2 | NaCl | 5 M |
| B2 | MgSO4 | 1 M |
| C2 | KCl | 1 M |
| D2 | (NH4)2SO4 | 1 M |
| A3 | K2HPO4 | 1 M |
| B3 | KH2PO4 | 1 M |
| C3 | MOPS | 1 M |
| D3 | CaCl2 | 1 M |
| A4 | Trace_Metals | 1000x |
| B4 | Tryptone | 100 mg/mL |

### Sampling Constraints

- All volumes are integers (uL)
- Minimum volume per reagent: 10 uL (if included)
- Total reagent volume per well: 180 uL
- Wells randomized across plate (replicates non-adjacent)

## Data

### Round 0 (Baseline)

| File | Description |
|------|-------------|
| [`data/round0/samples.csv`](data/round0/samples.csv) | 32 LHS-sampled compositions (volumes in uL per reagent) |
| [`data/round0/well_map.json`](data/round0/well_map.json) | Sample ID to well positions (3 replicates each, randomized) |
| [`data/round0/transfer_array.json`](data/round0/transfer_array.json) | 900 liquid transfers: `[source_well, dest_well, volume_uL]` |

Results data will be added as rounds complete.

### Data Isolation

Each algorithm only sees its own history plus the shared Round 0 baseline. Optuna never sees ART's proposals or results, and vice versa. This ensures a fair comparison — both start from the same data but explore independently.

### Controls

6 wells per plate contain pure Novel Media (180 uL) as positive controls, randomly scattered among the experimental wells.

## Open Questions

- [ ] Number of iterative rounds

## Documentation

- [Experiment Design (Notion)](https://www.notion.so/3028d59ea9ff81a29a3ce4ecfb3a426f)

## Platform

Built on [Monomer Desktop](https://monomerbio.com), which orchestrates:

| Instrument | Role |
|-----------|------|
| Kawasaki KX-2 | Robot arm for plate transport |
| Opentrons Flex | Single-channel liquid handler (P50/P200/P1000) |
| Liconic STX220 | Culture incubator (10 shelves) |
| Liconic STX110 | Reagent storage (5 shelves, temp-controlled) |
| Liconic LPX220 | Plate handler / tip storage |
| Tecan Infinite | Plate reader (OD600 absorbance) |

Workflows are defined as Python DAGs with time constraints between routines. The scheduler resolves dependencies and coordinates all instruments automatically.

## License

MIT
