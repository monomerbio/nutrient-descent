# Nutrient Descent

Autonomous media optimization for *Vibrio natriegens* using robotic liquid handling and iterative optimization algorithms.

This project runs on [Monomer Bio's](https://monomerbio.com) Levi Montalcini workcell — a fully automated cell culture platform with a Kawasaki robot arm, Opentrons Flex liquid handler, Liconic incubators, and a Tecan plate reader.

## Experiment: ART vs Optuna Benchmark

Comparing two optimization algorithms head-to-head on identical training data for *V. natriegens* growth media optimization:

- **[ART](https://github.com/gilt/art)** (Adaptive Resonance Theory) — a neural-network-based approach
- **[Optuna](https://optuna.org/)** — a Bayesian optimization framework

### Round 0 (Baseline)

32 Latin Hypercube Sampled compositions (31 exploration + 1 pure Novel Media control) x 3 replicates = 96 wells. This shared training dataset seeds both algorithms before they diverge in subsequent rounds.

**Workflow (4 phases, ~12 hours):**
1. **Compound plate generation** — 900 robotic liquid transfers from 14 reagent stock wells to 96 destination wells (~4 hours)
2. **Seed plate absorbance** — OD600 baseline of *V. natriegens* culture before seeding
3. **Seed compound plate** — 20 uL culture from seed plate column 2 to all 96 wells
4. **OD600 monitoring** — absorbance readings every 5 minutes for 8 hours (96 readings per well)

### Reagent Space

14 components, each well receives 180 uL reagent mixture + 20 uL seed culture = 200 uL total.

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

### Sampling Strategy

Compositions were generated via Latin Hypercube Sampling across the 14-dimensional reagent space with the following constraints:
- All volumes are integers (uL)
- Minimum volume per reagent: 10 uL (if included)
- Total reagent volume per well: 180 uL
- Wells are randomized across the plate (3 replicates per sample, non-adjacent)

## Data

| File | Description |
|------|-------------|
| [`data/benchmark_samples.csv`](data/benchmark_samples.csv) | 32 LHS-sampled compositions (volumes in uL per reagent) |
| [`data/benchmark_well_map.json`](data/benchmark_well_map.json) | Sample ID to well positions (3 replicates each, randomized) |
| [`data/benchmark_transfer_array.json`](data/benchmark_transfer_array.json) | 900 liquid transfers: `[source_well, dest_well, volume_uL]` |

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
