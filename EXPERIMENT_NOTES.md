# Nutrient Descent — Experiment Notes

## Experiment: ND_ROUND0_001

**Objective:** Generate Round 0 baseline training data for Optuna vs ART media optimization comparison.

**Started:** 2026-02-17
**Workcell:** Levi Montalcini
**Workflow Instance:** `RjdlxoalPCwwz4D84LjF` (registered as workflow definition ID 110)

## Algorithm Parameters

- **Sampling method:** Latin Hypercube Sampling (LHS)
- **Random seed:** 42
- **Samples:** 32 (31 exploration + 1 Novel Media control, S006_NM)
- **Replicates:** 3 per sample = 96 wells total
- **Reagent volume per well:** 180 uL
- **Seed volume per well:** 20 uL
- **Total volume per well:** 200 uL
- **Seed plate:** SEED_STOCK_004, column 1
- **Plate barcode:** ND_ROUND0_001
- **Transfer array:** 900 transfers from 14 source wells (seed=42)
- **Compound plate tip usage:** 13 P50 + 1 P200 (reuse_tips_for_same_source=True)
- **Seeding dispense mode:** wet_dispense (changed from reuse_tips before seeding phase, see Known Issues)
- **Seeding tip usage:** 12 P50 columns (96 tips) + 1 P200 column (8 tips)
- **Monitoring:** 96 OD600 readings at 5-minute intervals (8 hours)

## Workflow Phases

| Phase | Routine | Description | Time Constraint |
|-------|---------|-------------|-----------------|
| 1 | Compound Plate Generation | 900 transfers from 24-well reagent plate to 96-well plate | Start |
| 2 | Seed Plate Absorbance | OD600 of SEED_STOCK_004 column 1 | 240 min after Phase 1 start |
| 3 | Seed Compound Plate | 20 uL from seed plate col 1 to all 96 wells (wet_dispense) | 1 min after Phase 2 start |
| 4 | OD600 Monitoring | 96 readings x 5 min intervals = 8 hours | 1 min after Phase 3 start |

## Known Issues

### Seeding Mode Changed to wet_dispense (between workflow registration and seeding)

**Problem:** The initial workflow was registered with `dispense_mode: "reuse_tips"` for the seeding routine. This mode reuses a single column of 8 P50 tips for all 12 destination columns, dispensing from the top of the well without mixing. This risks cross-contamination between columns and poor cell distribution since cells settle in the seed plate.

**Impact:** The original workflow instance (`Bikf8h3O2aDsbpIwLZ8q`, definition ID 109) was cancelled before seeding occurred. Only Phase 1 (compound plate generation) may have started under the old instance — the seeding params were not used.

**Fix:** Changed to `wet_dispense` mode:
- Fresh P50 tips for each of 12 destination columns (96 tips total)
- Bottom-of-well dispensing with 3x 50 uL post-dispense mixing
- 1 P200 column (8 tips) for source plate mixing before aspiration
- Updated `p50_columns_to_consume` from 1 to 12

**Resolution:** Cancelled old instance, re-registered as definition ID 110, new instance `RjdlxoalPCwwz4D84LjF` created with corrected parameters. The compound plate generation is unaffected — only the seeding routine changed.

## Code Changes During Experiment

No additional code changes.

## Iteration Log

| Iteration | Plate | Status | Start Time | Notes |
|-----------|-------|--------|------------|-------|
| Round 0 | ND_ROUND0_001 | Running | 2026-02-17 | Baseline LHS data generation |
