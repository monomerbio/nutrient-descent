#!/usr/bin/env python3
# ruff: noqa: T201
"""AI Scientist Transfer Array Generator.

Processes CSV files with sample compositions and generates transfer arrays
for the ai_scientist_compound_plate_generation routine.

Usage:
    python generate_transfer_array.py input.csv [--seed SEED] [--output OUTPUT.json]
"""

import argparse
import csv
import json
import random
from pathlib import Path

# =============================================================================
# CONFIGURATION
# =============================================================================

NUM_REPLICATES = 3
DEFAULT_RANDOM_SEED = 42

# Reagent plate well mapping (24-well plate)
# Column 1: A1-D1 (4 reagents)
# Column 2: A2-D2 (4 reagents)
# Column 3: A3-D3 (4 reagents)
# Column 4: A4-B4 (2 reagents)
REAGENT_PLATE_MAP = {
    "Novel_Bio": "A1",
    "Yeast_Extract": "B1",
    "Glycerol": "C1",
    "Glucose": "D1",
    "NaCl": "A2",
    "MgSO4": "B2",
    "KCl": "C2",
    "NH4SO4": "D2",
    "K2HPO4": "A3",
    "KH2PO4": "B3",
    "MOPS": "C3",
    "CaCl2": "D3",
    "Trace_Metals": "A4",
    "Tryptone": "B4",
}

# Component names as they appear in CSV (with _uL suffix)
COMPONENT_NAMES = [
    "Novel_Bio",
    "Yeast_Extract",
    "Glycerol",
    "Glucose",
    "NaCl",
    "MgSO4",
    "KCl",
    "NH4SO4",
    "K2HPO4",
    "KH2PO4",
    "MOPS",
    "CaCl2",
    "Trace_Metals",
    "Tryptone",
]


# =============================================================================
# FUNCTIONS
# =============================================================================


def parse_sample_csv(csv_path: Path) -> list[dict]:
    """Parse CSV file with sample compositions.

    Expected format:
    - First column: Sample_ID
    - Subsequent columns: ComponentName_uL (e.g., Novel_Bio_uL, Yeast_Extract_uL)
    - Last column: Total_uL

    Returns list of sample dictionaries with component volumes.
    """
    samples = []

    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sample = {
                "sample_id": row["Sample_ID"],
                "components": {},
            }

            # Extract volumes for each component
            for component in COMPONENT_NAMES:
                col_name = f"{component}_uL"
                if col_name in row:
                    volume = float(row[col_name]) if row[col_name] else 0.0
                    sample["components"][component] = volume

            samples.append(sample)

    return samples


def generate_randomized_layout(
    num_samples: int, num_replicates: int = NUM_REPLICATES, seed: int | None = None
) -> dict[int, list[str]]:
    """Generate randomized destination well assignments.

    Creates triplicate layout where each sample gets num_replicates wells
    randomly distributed across the 96-well plate.

    Args:
        num_samples: Number of unique samples
        num_replicates: Number of replicates per sample (default: 3)
        seed: Random seed for reproducibility

    Returns:
        Dictionary mapping sample index to list of destination wells
    """
    if seed is not None:
        random.seed(seed)

    total_wells_needed = num_samples * num_replicates

    # Generate all 96 possible well positions
    rows = "ABCDEFGH"
    cols = range(1, 13)
    all_wells = [f"{r}{c}" for r in rows for c in cols]

    if total_wells_needed > len(all_wells):
        raise ValueError(f"Need {total_wells_needed} wells but only {len(all_wells)} available")

    # Shuffle all wells
    wells_to_assign = all_wells[:total_wells_needed]
    random.shuffle(wells_to_assign)

    # Assign wells to samples
    sample_wells = {}
    for sample_idx in range(num_samples):
        start_idx = sample_idx * num_replicates
        sample_wells[sample_idx] = wells_to_assign[start_idx : start_idx + num_replicates]

    return sample_wells


def get_source_well_order() -> list[str]:
    """Get source wells in column-wise order (A1, B1, C1, D1, A2, B2, ...).

    Returns:
        List of well positions in column-wise order for a 24-well plate.
    """
    rows = "ABCD"
    cols = range(1, 7)  # 24-well plate has 6 columns
    return [f"{r}{c}" for c in cols for r in rows]


def generate_transfer_array(
    samples: list[dict], layout: dict[int, list[str]], reagent_map: dict[str, str]
) -> list[list]:
    """Generate transfer array from samples and layout.

    Transfers are organized by source well in column-wise order (A1, B1, C1, D1,
    then A2, B2, C2, D2, etc.). This minimizes pipette movements by completing
    all transfers from one source well before moving to the next.

    Args:
        samples: List of sample dictionaries with components
        layout: Dictionary mapping sample index to destination wells
        reagent_map: Dictionary mapping component names to reagent plate wells

    Returns:
        List of transfers: [[source_well, dest_well, volume_uL], ...]
    """
    # First, collect all transfers grouped by source well
    transfers_by_source: dict[str, list[list]] = {}

    for sample_idx, sample in enumerate(samples):
        dest_wells = layout[sample_idx]

        # For each replicate
        for dest_well in dest_wells:
            # For each component
            for component, volume in sample["components"].items():
                if volume > 0:
                    source_well = reagent_map[component]
                    if source_well not in transfers_by_source:
                        transfers_by_source[source_well] = []
                    transfers_by_source[source_well].append([source_well, dest_well, volume])

    # Build transfer array in column-wise source well order
    transfer_array = []
    source_well_order = get_source_well_order()

    for source_well in source_well_order:
        if source_well in transfers_by_source:
            transfer_array.extend(transfers_by_source[source_well])

    return transfer_array


def export_transfer_array(
    transfer_array: list[list],
    reagent_map: dict[str, str],
    destination_layout: dict[int, list[str]],
    samples: list[dict],
    seed: int,
    output_path: Path | None = None,
) -> str:
    """Export transfer array to JSON format.

    Args:
        transfer_array: List of transfers
        reagent_map: Reagent plate well mapping
        destination_layout: Destination plate layout
        samples: Original sample data
        seed: Random seed used
        output_path: Optional path to write JSON file

    Returns:
        JSON string representation
    """
    output = {
        "transfer_array": transfer_array,
        "reagent_plate_map": reagent_map,
        "destination_plate_layout": {
            sample["sample_id"]: destination_layout[idx] for idx, sample in enumerate(samples)
        },
        "metadata": {
            "num_samples": len(samples),
            "num_replicates": NUM_REPLICATES,
            "random_seed": seed,
            "total_transfers": len(transfer_array),
        },
    }

    json_str = json.dumps(output, indent=2)

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json_str)
        print(f"✓ Transfer array written to: {output_path}")

    return json_str


def print_summary(
    samples: list[dict],
    transfer_array: list[list],
    reagent_map: dict[str, str],
    destination_layout: dict[int, list[str]],
):
    """Print summary of generated transfer array."""
    print("\n" + "=" * 60)
    print("TRANSFER ARRAY GENERATION SUMMARY")
    print("=" * 60)
    print(f"Number of samples: {len(samples)}")
    print(f"Number of replicates per sample: {NUM_REPLICATES}")
    print(f"Total destination wells: {len(samples) * NUM_REPLICATES}")
    print(f"Total transfers: {len(transfer_array)}")

    # Count transfers per source well
    transfers_per_source: dict[str, int] = {}
    for transfer in transfer_array:
        source = transfer[0]
        transfers_per_source[source] = transfers_per_source.get(source, 0) + 1

    # Create reverse map for reagent names
    well_to_reagent = {v: k for k, v in reagent_map.items()}

    print("\nTransfer Order (by source well, column-wise):")
    source_well_order = get_source_well_order()
    for source_well in source_well_order:
        if source_well in transfers_per_source:
            reagent_name = well_to_reagent.get(source_well, "Unknown")
            count = transfers_per_source[source_well]
            print(f"  {source_well} ({reagent_name}): {count} transfers")

    print("\nSample Layout (first 5 samples):")
    for idx in range(min(5, len(samples))):
        sample_id = samples[idx]["sample_id"]
        wells = destination_layout[idx]
        print(f"  {sample_id}: {', '.join(wells)}")
    if len(samples) > 5:
        print(f"  ... ({len(samples) - 5} more samples)")
    print("=" * 60 + "\n")


# =============================================================================
# MAIN
# =============================================================================


def main():
    parser = argparse.ArgumentParser(
        description="Generate transfer arrays from CSV sample compositions"
    )
    parser.add_argument(
        "input_csv",
        type=Path,
        help="Path to CSV file with sample compositions",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_RANDOM_SEED,
        help=f"Random seed for plate layout (default: {DEFAULT_RANDOM_SEED})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output JSON file path (default: transfer_array_SEED.json)",
    )

    args = parser.parse_args()

    # Validate input file
    if not args.input_csv.exists():
        print(f"Error: Input file not found: {args.input_csv}")
        return 1

    # Generate output filename if not provided
    if args.output is None:
        args.output = args.input_csv.parent / f"transfer_array_seed{args.seed}.json"

    print(f"Processing: {args.input_csv}")
    print(f"Random seed: {args.seed}")
    print(f"Output file: {args.output}")

    # Parse CSV
    try:
        samples = parse_sample_csv(args.input_csv)
        print(f"✓ Parsed {len(samples)} samples")
    except Exception as e:
        print(f"Error parsing CSV: {e}")
        return 1

    # Generate randomized layout
    try:
        layout = generate_randomized_layout(len(samples), NUM_REPLICATES, args.seed)
        print("✓ Generated randomized triplicate layout")
    except Exception as e:
        print(f"Error generating layout: {e}")
        return 1

    # Generate transfer array
    try:
        transfer_array = generate_transfer_array(samples, layout, REAGENT_PLATE_MAP)
        print(f"✓ Generated {len(transfer_array)} transfers")
    except Exception as e:
        print(f"Error generating transfer array: {e}")
        return 1

    # Export to JSON
    try:
        export_transfer_array(
            transfer_array, REAGENT_PLATE_MAP, layout, samples, args.seed, args.output
        )
    except Exception as e:
        print(f"Error exporting JSON: {e}")
        return 1

    # Print summary
    print_summary(samples, transfer_array, REAGENT_PLATE_MAP, layout)

    print("✓ Generation complete!")
    print("\nNext steps:")
    print(f"1. Review the transfer array in: {args.output}")
    print("2. Prepare reagent plate using the well map above")
    print("3. Copy the 'transfer_array' from the JSON into the routine input")
    print("4. Run the ai_scientist_compound_plate_generation routine")

    return 0


if __name__ == "__main__":
    exit(main())
