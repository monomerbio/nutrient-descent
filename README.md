# Nutrient Descent

Autonomous media optimization for *Vibrio natriegens* using robotic liquid handling and iterative optimization algorithms.

This project runs on [Monomer Bio's](https://monomerbio.com) Levi Montalcini workcell — a fully automated cell culture platform with a Kawasaki robot arm, Opentrons Flex liquid handler, Liconic incubators, and a Tecan plate reader.

## What is this?

We're teaching a robot to find the optimal growth medium for *V. natriegens* by systematically exploring a 14-dimensional reagent space. Each "round" the system:

1. **Prepares** custom media compositions on a 96-well plate via robotic liquid handling
2. **Seeds** each well with *V. natriegens* culture
3. **Monitors** OD600 absorbance every 5 minutes for hours, capturing full growth curves
4. **Optimizes** — an algorithm analyzes the results and proposes the next set of compositions

The entire cycle runs autonomously on the workcell.

## Case Studies

### CS2: ART vs Optuna Benchmark

Comparing two optimization algorithms head-to-head on identical training data:

- **[ART](https://github.com/gilt/art)** (Adaptive Resonance Theory) — a neural-network-based approach
- **[Optuna](https://optuna.org/)** — a Bayesian optimization framework

**Round 0 (Baseline):** 32 Latin Hypercube Sampled compositions (31 exploration + 1 pure Novel Media control) x 3 replicates = 96 wells. This shared training dataset seeds both algorithms before they diverge in subsequent rounds.

**Reagent space:** 14 components including Novel Bio (proprietary base), Tryptone, Yeast Extract, Glycerol, Glucose, NaCl, MgSO4, KCl, (NH4)2SO4, K2HPO4, KH2PO4, MOPS, CaCl2, and Trace Metals. Each well receives 180 uL of reagent mixture + 20 uL seed culture = 200 uL total.

### Gradient Descent Media Optimization

An iterative on-plate gradient descent approach:

- 8 rounds on a single 96-well plate (columns 2-9)
- Column 1 carries seed culture wells (A1 for round 1, B1 for round 2, ...)
- Each round: 4 reagents varied around current best, 8 wells per column (1 control + 7 perturbations)
- 1.5-hour OD600 monitoring per round (18 readings at 5-min intervals)
- ~13 hours total for a complete 8-round optimization

## Data

| File | Description |
|------|-------------|
| [`data/benchmark_samples.csv`](data/benchmark_samples.csv) | 32 LHS-sampled compositions for CS2 baseline (volumes in uL) |
| [`data/benchmark_well_map.json`](data/benchmark_well_map.json) | Sample ID -> well positions (3 replicates each, randomized) |
| [`data/benchmark_transfer_array.json`](data/benchmark_transfer_array.json) | 900 liquid transfers: `[source_well, dest_well, volume_uL]` |

### Reagent Stock Plate Layout (24-well)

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

## Documentation

- [Experiment Design (Notion)](https://www.notion.so/3028d59ea9ff81a29a3ce4ecfb3a426f) — full experimental design, plate layouts, algorithm details

## Platform

Built on [Monomer Desktop](https://monomerbio.com), which orchestrates:

- **Kawasaki KX-2** robot arm for plate transport
- **Opentrons Flex** single-channel liquid handler (P50/P200/P1000)
- **Liconic STX220** culture incubator (10 shelves)
- **Liconic STX110** reagent storage (5 shelves, temp-controlled)
- **Liconic LPX220** plate handler
- **Tecan Infinite** plate reader (OD600 absorbance)

Workflows are defined as Python DAGs with time constraints between routines. The scheduler resolves dependencies and coordinates all instruments automatically.

## License

MIT
