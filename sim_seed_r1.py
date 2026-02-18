"""Seed Compound Plate with Cultures Protocol.

This protocol uses an 8-channel pipette to:
1. Unlid source and destination plates (gripper)
2. Mix the source plate column (configurable, default 1) using P200 tips (5x, 100 uL at 1mm from bottom)
3. Transfer 20 uL from the source column to all 12 columns of destination plate
4. Optionally mix at destination after dispensing (default: 3x at 50 uL)
5. Relid both plates

Features:
- Unlidding and relidding for source and destination plates (flat plate lid offsets)
- Two dispense modes: wet_dispense (unique tips, dispense at bottom) or reuse_tips (dispense above)
- Optional post-dispense mixing at destination (configurable volume and reps)
- 8-channel column transfers for efficient seeding
- Configurable mixing and transfer parameters

Deck Layout:
- B1: Source plate (96-well, cells to passage, lidded)
- B2: Destination plate (96-well, empty, lidded)
- C1: Source lid storage
- C2: Destination lid storage
- D1: P200 tips (for mixing)
- D2: P50 tips (for transfers)
"""

import json

from opentrons import protocol_api

metadata = {
    "protocolName": "Seed Compound Plate with Cultures",
    "author": "Monomer Bio",
    "description": "Transfer cells from a source plate column to all columns of destination plate",
}

requirements = {"robotType": "Flex", "apiLevel": "2.24"}

### MONOMER_PARAMS_START ###
### Don't edit this cursor ###
params = {
    "source_plate_slot": "B1",
    "dest_plate_slot": "B2",
    "source_lid_slot": "C1",
    "dest_lid_slot": "C2",
    "p200_tiprack_slot": "D1",
    "p50_tiprack_slot": "D2",
    "source_column_index": 1,  # 1-indexed, which column of source plate to aspirate from
    "dispense_mode": "wet_dispense",  # "wet_dispense" or "reuse_tips"
    "transfer_volume": 20,  # uL
    "mix_volume": 100,  # uL
    "mix_reps": 5,
    "mix_height_mm": 1,  # mm from bottom
    "dispense_height_mm": 1,  # mm from bottom for wet_dispense
    "dest_mix_after_dispense": True,  # Mix at destination after dispensing (wet_dispense only)
    "dest_mix_volume": 50,  # uL - volume for post-dispense mixing (full P50 capacity)
    "dest_mix_reps": 3,  # Number of post-dispense mix repetitions
    "p200_tip_column_array_to_process": ["A1"],  # Column headers for 8-channel pickup
    "p50_tip_column_array_to_process": [
        "A1",
        "A2",
        "A3",
        "A4",
        "A5",
        "A6",
        "A7",
        "A8",
        "A9",
        "A10",
        "A11",
        "A12",
    ],  # Column headers for 8-channel pickup
    "test_tips": True,
}
### MONOMER_PARAMS_END ###

# Extract params
source_plate_slot = params["source_plate_slot"]
dest_plate_slot = params["dest_plate_slot"]
source_lid_slot = params.get("source_lid_slot", "C1")
dest_lid_slot = params.get("dest_lid_slot", "C2")
p200_tiprack_slot = params["p200_tiprack_slot"]
p50_tiprack_slot = params["p50_tiprack_slot"]
if isinstance(source_lid_slot, list) and len(source_lid_slot) == 1:
    source_lid_slot = source_lid_slot[0]
if isinstance(dest_lid_slot, list) and len(dest_lid_slot) == 1:
    dest_lid_slot = dest_lid_slot[0]
source_column_index = int(params.get("source_column_index", 1))
dispense_mode = params["dispense_mode"]
transfer_volume = params["transfer_volume"]
mix_volume = params["mix_volume"]
mix_reps = params["mix_reps"]
mix_height_mm = params["mix_height_mm"]
dispense_height_mm = params["dispense_height_mm"]
dest_mix_after_dispense = params.get("dest_mix_after_dispense", True)
dest_mix_volume = params.get("dest_mix_volume", 50)
dest_mix_reps = params.get("dest_mix_reps", 3)
p200_tip_column_array_to_process = params["p200_tip_column_array_to_process"]
p50_tip_column_array_to_process = params["p50_tip_column_array_to_process"]
test_tips = params.get("test_tips", False)

# Parse arrays if passed as strings
if isinstance(p200_tip_column_array_to_process, str):
    p200_tip_column_array_to_process = json.loads(p200_tip_column_array_to_process)
if isinstance(p50_tip_column_array_to_process, str):
    p50_tip_column_array_to_process = json.loads(p50_tip_column_array_to_process)
if isinstance(dest_mix_after_dispense, str):
    dest_mix_after_dispense = dest_mix_after_dispense.lower() in ("true", "1", "yes")


def get_column_index_from_column_array(column_array: list, index: int = 0) -> int:
    """Extract column index (0-based) from a column array like ['A1', 'A2', ...].

    Column arrays contain column header wells (e.g., 'A1' for column 1, 'A2' for column 2).

    :param column_array: List of column header wells
    :param index: Which column in the array to get (default 0 = first column)
    :returns: 0-based column index
    """
    if not column_array:
        raise ValueError("Column array is empty")
    if index >= len(column_array):
        raise ValueError(
            f"Column index {index} out of range (array has {len(column_array)} columns)"
        )
    column_well = column_array[index]
    # Extract column number from well name (e.g., "A1" -> 1, "A12" -> 12)
    col_num = int(column_well[1:])
    return col_num - 1  # Convert to 0-based index


def run(
    protocol: protocol_api.ProtocolContext,
    source_plate_slot: str = source_plate_slot,
    dest_plate_slot: str = dest_plate_slot,
    source_lid_slot: str = source_lid_slot,
    dest_lid_slot: str = dest_lid_slot,
    p200_tiprack_slot: str = p200_tiprack_slot,
    p50_tiprack_slot: str = p50_tiprack_slot,
    source_column_index: int = source_column_index,
    dispense_mode: str = dispense_mode,
    transfer_volume: float = transfer_volume,
    mix_volume: float = mix_volume,
    mix_reps: int = mix_reps,
    mix_height_mm: float = mix_height_mm,
    dispense_height_mm: float = dispense_height_mm,
    dest_mix_after_dispense: bool = dest_mix_after_dispense,
    dest_mix_volume: float = dest_mix_volume,
    dest_mix_reps: int = dest_mix_reps,
    p200_tip_column_array_to_process: list = p200_tip_column_array_to_process,
    p50_tip_column_array_to_process: list = p50_tip_column_array_to_process,
    test_tips: bool = test_tips,
):
    """Execute cell seeding from a source column to all destination columns.

    :param protocol: The protocol context
    :param source_plate_slot: Deck slot for source plate
    :param dest_plate_slot: Deck slot for destination plate
    :param source_lid_slot: Deck slot for source plate lid storage
    :param dest_lid_slot: Deck slot for destination plate lid storage
    :param p200_tiprack_slot: Deck slot for P200 tip rack (mixing)
    :param p50_tiprack_slot: Deck slot for P50 tip rack (transfers)
    :param source_column_index: Source plate column to aspirate from (1-indexed, 1-12, default 1)
    :param dispense_mode: "wet_dispense" (unique tips, bottom dispense) or "reuse_tips" (top dispense)
    :param transfer_volume: Volume to transfer in uL
    :param mix_volume: Volume to use for mixing in uL
    :param mix_reps: Number of mix repetitions
    :param mix_height_mm: Height from bottom for mixing in mm
    :param dispense_height_mm: Height from bottom for wet dispense in mm
    :param dest_mix_after_dispense: If True, mix at destination after dispensing (wet_dispense only)
    :param dest_mix_volume: Volume for post-dispense mixing in uL (default 50)
    :param dest_mix_reps: Number of post-dispense mix repetitions (default 3)
    :param p200_tip_column_array_to_process: Array of column headers for P200 tips (e.g., ['A1'] for column 1)
    :param p50_tip_column_array_to_process: Array of column headers for P50 tips (e.g., ['A1', 'A2', ...] for columns 1, 2, ...)
    :param test_tips: If True, return tips to rack instead of dropping (avoids wasting tips when testing)
    """
    # =========================================================================
    # CONFIGURATION
    # =========================================================================

    SOURCE_PLATE_LABWARE = "corning_96_wellplate_360ul_flat"
    DEST_PLATE_LABWARE = "corning_96_wellplate_360ul_flat"
    P200_TIPRACK_LABWARE = "opentrons_flex_96_filtertiprack_200ul"
    P50_TIPRACK_LABWARE = "opentrons_flex_96_filtertiprack_50ul"

    NUM_DEST_COLUMNS = 12  # Transfer to all 12 columns

    # Convert 1-indexed source column to 0-indexed
    source_col_0 = int(source_column_index) - 1
    if source_col_0 < 0 or source_col_0 > 11:
        raise ValueError(f"source_column_index must be 1-12, got {source_column_index}")

    # Lid configuration for flat plates (source and dest are both flat)
    LID_CONFIG = {
        "plate_height": 14.0,  # Height of flat plate in mm
        "lid_pickup_offset": -13,  # Offset when picking up lid from plate
        "lid_drop_offset": -5,  # Offset when dropping lid to storage
        "lid_storage_pickup_offset": -8,  # Offset when picking up from storage
    }

    # =========================================================================
    # HELPER FUNCTIONS (LID HANDLING)
    # =========================================================================

    def remove_lid(plate, lid_storage_slot, plate_name):
        """Remove lid from plate and store at specified location."""
        protocol.comment(f"Removing lid from {plate_name}...")
        lid_pickup_offset = {
            "x": 0,
            "y": 0,
            "z": LID_CONFIG["plate_height"] + LID_CONFIG["lid_pickup_offset"],
        }
        lid_drop_offset = {
            "x": 0,
            "y": 0,
            "z": LID_CONFIG["lid_drop_offset"],
        }
        try:
            protocol.move_labware(
                labware=plate,
                new_location=lid_storage_slot,
                use_gripper=True,
                pick_up_offset=lid_pickup_offset,
                drop_offset=lid_drop_offset,
            )
            protocol.comment(f"  SUCCESS: Lid moved to {lid_storage_slot}")
            return True
        except Exception as e:
            protocol.comment(f"  ERROR: Failed to remove lid - {e}")
            return False

    def replace_lid(lid_labware, plate_slot, plate_name):
        """Replace lid from storage back onto plate."""
        protocol.comment(f"Replacing lid onto {plate_name}...")
        lid_pickup_offset = {
            "x": 0,
            "y": 0,
            "z": LID_CONFIG["lid_storage_pickup_offset"],
        }
        lid_drop_offset = {
            "x": 0,
            "y": 0,
            "z": LID_CONFIG["plate_height"] + LID_CONFIG["lid_pickup_offset"],
        }
        try:
            protocol.move_labware(
                labware=lid_labware,
                new_location=plate_slot,
                use_gripper=True,
                pick_up_offset=lid_pickup_offset,
                drop_offset=lid_drop_offset,
            )
            protocol.comment(f"  SUCCESS: Lid replaced on {plate_slot}")
            return True
        except Exception as e:
            protocol.comment(f"  ERROR: Failed to replace lid - {e}")
            return False

    # =========================================================================
    # LOAD LABWARE
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("SEED COMPOUND PLATE WITH CULTURES")
    protocol.comment(f"Dispense Mode: {dispense_mode}")
    protocol.comment("=" * 60)

    # Load waste chute
    protocol.load_waste_chute()
    protocol.comment("Loaded waste chute")

    # Load tip racks
    tiprack_p200 = protocol.load_labware(P200_TIPRACK_LABWARE, p200_tiprack_slot)
    tiprack_p50 = protocol.load_labware(P50_TIPRACK_LABWARE, p50_tiprack_slot)
    protocol.comment(f"Loaded P200 tips at {p200_tiprack_slot}")
    protocol.comment(f"Loaded P50 tips at {p50_tiprack_slot}")

    # Load plates
    source_plate = protocol.load_labware(SOURCE_PLATE_LABWARE, source_plate_slot, "Source Plate")
    dest_plate = protocol.load_labware(DEST_PLATE_LABWARE, dest_plate_slot, "Destination Plate")
    protocol.comment(f"Loaded source plate at {source_plate_slot}")
    protocol.comment(f"Loaded destination plate at {dest_plate_slot}")

    # =========================================================================
    # LOAD PIPETTE
    # =========================================================================

    protocol.comment("-" * 40)
    protocol.comment("Loading 8-channel pipette...")
    protocol.comment("-" * 40)

    # Load 8-channel P1000 pipette (can use P50 and P200 tips)
    p1000_8ch = protocol.load_instrument(
        "flex_8channel_1000",
        mount="right",
        tip_racks=[tiprack_p50, tiprack_p200],
    )
    protocol.comment("Loaded 8-channel P1000 on right mount")

    # =========================================================================
    # PHASE 1: REMOVE LIDS
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("PHASE 1: REMOVING LIDS FROM PLATES")
    protocol.comment("=" * 60)

    source_lid_removed = remove_lid(source_plate, source_lid_slot, "Source Plate")
    if source_lid_removed:
        del protocol.deck[source_plate_slot]
        source_plate = protocol.load_labware(
            SOURCE_PLATE_LABWARE, source_plate_slot, "Source Plate"
        )

    dest_lid_removed = remove_lid(dest_plate, dest_lid_slot, "Destination Plate")
    if dest_lid_removed:
        del protocol.deck[dest_plate_slot]
        dest_plate = protocol.load_labware(DEST_PLATE_LABWARE, dest_plate_slot, "Destination Plate")

    protocol.comment(
        f"Lid removal: Source={'OK' if source_lid_removed else 'FAIL'}, Dest={'OK' if dest_lid_removed else 'FAIL'}"
    )
    protocol.comment("-" * 40)

    # =========================================================================
    # PHASE 2: MIX SOURCE PLATE
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment(f"PHASE 2: MIXING SOURCE PLATE COLUMN {source_column_index}")
    protocol.comment(f"Mix reps: {mix_reps}, Volume: {mix_volume} uL, Height: {mix_height_mm} mm")
    protocol.comment("=" * 60)

    # Get column index for P200 tips
    p200_col_index = get_column_index_from_column_array(p200_tip_column_array_to_process)
    protocol.comment(f"Using P200 tips from column {p200_col_index + 1}")

    # Pick up P200 tips (one column for 8-channel)
    p1000_8ch.pick_up_tip(tiprack_p200.columns()[p200_col_index][0])

    # Mix source column
    source_column = source_plate.columns()[source_col_0]
    p1000_8ch.mix(
        repetitions=mix_reps,
        volume=mix_volume,
        location=source_column[0].bottom(z=mix_height_mm),
    )

    protocol.comment(
        "Mixing complete, returning P200 tips"
        if test_tips
        else "Mixing complete, dropping P200 tips"
    )
    if test_tips:
        p1000_8ch.return_tip()
    else:
        p1000_8ch.drop_tip()

    # =========================================================================
    # PHASE 3: TRANSFER TO DESTINATION PLATE
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("PHASE 3: TRANSFERRING TO DESTINATION PLATE")
    protocol.comment(f"Transfer volume: {transfer_volume} uL")
    protocol.comment(f"Dispense mode: {dispense_mode}")
    protocol.comment("=" * 60)

    # Determine tip usage based on mode
    if dispense_mode == "wet_dispense":
        # Wet dispense: use unique tips for each column (12 columns = 12 tip columns)
        protocol.comment("Mode: Wet dispense - using unique tips for each transfer")
        protocol.comment(f"  Dispense height: {dispense_height_mm} mm from bottom")
        if dest_mix_after_dispense:
            protocol.comment(f"  Post-dispense mix: {dest_mix_reps}x at {dest_mix_volume} uL")
        protocol.comment("  Tips ejected after each transfer")

        # Calculate how many tip columns we need (one per dest column)
        # The tip array should have 96 wells (all columns)
        tips_used = 0

        for dest_col_idx in range(NUM_DEST_COLUMNS):
            protocol.comment(
                f"\nTransfer {dest_col_idx + 1}/{NUM_DEST_COLUMNS}: Source Column {source_column_index} -> Dest Column {dest_col_idx + 1}"
            )

            # Get the tip column index from the column array
            # column_array_to_consume returns column headers like ['A1', 'A2', ...]
            tip_col_idx = get_column_index_from_column_array(
                p50_tip_column_array_to_process, dest_col_idx
            )

            # Pick up tips from the calculated column
            p1000_8ch.pick_up_tip(tiprack_p50.columns()[tip_col_idx][0])
            tips_used += 8

            # Aspirate from source column
            p1000_8ch.aspirate(transfer_volume, source_column[0].bottom(z=mix_height_mm))

            # Dispense to destination column at bottom (wet dispense)
            dest_column = dest_plate.columns()[dest_col_idx]
            p1000_8ch.dispense(transfer_volume, dest_column[0].bottom(z=dispense_height_mm))

            # Mix at destination after dispensing (optional, default on)
            if dest_mix_after_dispense:
                p1000_8ch.mix(
                    repetitions=int(dest_mix_reps),
                    volume=float(dest_mix_volume),
                    location=dest_column[0].bottom(z=dispense_height_mm),
                )

            # Blow out to ensure complete transfer
            p1000_8ch.blow_out(dest_column[0].top(z=-2))

            # Return or drop tips after each transfer
            if test_tips:
                p1000_8ch.return_tip()
            else:
                p1000_8ch.drop_tip()

        protocol.comment(f"\nTotal P50 tips used: {tips_used}")

    else:  # reuse_tips mode
        # Reuse tips: pick up once, dispense above the well to avoid contamination
        protocol.comment("Mode: Reuse tips - keeping tips for all transfers")
        protocol.comment("  Dispense height: top of well (z=-2)")
        protocol.comment("  Tips reused across all columns")

        # Get column index for P50 tips (should be a single column header like ['A1'])
        p50_col_index = get_column_index_from_column_array(p50_tip_column_array_to_process)
        protocol.comment(f"Using P50 tips from column {p50_col_index + 1}")

        # Pick up P50 tips once
        p1000_8ch.pick_up_tip(tiprack_p50.columns()[p50_col_index][0])

        for dest_col_idx in range(NUM_DEST_COLUMNS):
            protocol.comment(
                f"\nTransfer {dest_col_idx + 1}/{NUM_DEST_COLUMNS}: Source Column {source_column_index} -> Dest Column {dest_col_idx + 1}"
            )

            # Aspirate from source column
            p1000_8ch.aspirate(transfer_volume, source_column[0].bottom(z=mix_height_mm))

            # Dispense to destination column at top (reuse tips mode)
            dest_column = dest_plate.columns()[dest_col_idx]
            p1000_8ch.dispense(transfer_volume, dest_column[0].top(z=-2))

            # Blow out to ensure complete transfer
            p1000_8ch.blow_out(dest_column[0].top(z=-2))

        # Return or drop tips after all transfers
        protocol.comment(
            "\nAll transfers complete, returning tips"
            if test_tips
            else "\nAll transfers complete, dropping tips"
        )
        if test_tips:
            p1000_8ch.return_tip()
        else:
            p1000_8ch.drop_tip()
        protocol.comment("Total P50 tips used: 8")

    # =========================================================================
    # PHASE 4: REPLACE LIDS
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("PHASE 4: REPLACING LIDS ON PLATES")
    protocol.comment("=" * 60)

    source_lid_replaced = False
    dest_lid_replaced = False

    if source_lid_removed:
        del protocol.deck[source_plate_slot]
        del protocol.deck[source_lid_slot]
        stored_source_lid = protocol.load_labware(
            SOURCE_PLATE_LABWARE, source_lid_slot, "Source Lid"
        )
        source_lid_replaced = replace_lid(stored_source_lid, source_plate_slot, "Source Plate")
    else:
        protocol.comment("Skipping source plate - lid was not removed")

    if dest_lid_removed:
        del protocol.deck[dest_plate_slot]
        del protocol.deck[dest_lid_slot]
        stored_dest_lid = protocol.load_labware(
            DEST_PLATE_LABWARE, dest_lid_slot, "Destination Lid"
        )
        dest_lid_replaced = replace_lid(stored_dest_lid, dest_plate_slot, "Destination Plate")
    else:
        protocol.comment("Skipping destination plate - lid was not removed")

    protocol.comment(
        f"Lid replacement: Source={'OK' if source_lid_replaced else 'FAIL'}, Dest={'OK' if dest_lid_replaced else 'FAIL'}"
    )
    protocol.comment("-" * 40)

    # =========================================================================
    # FINAL SUMMARY
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("SEED COMPOUND PLATE WITH CULTURES COMPLETE")
    protocol.comment("=" * 60)
    protocol.comment(f"Source column: {source_column_index}")
    protocol.comment(f"Dispense mode: {dispense_mode}")
    protocol.comment(f"Transfer volume: {transfer_volume} uL")
    protocol.comment(f"Columns seeded: {NUM_DEST_COLUMNS}")
    if dispense_mode == "wet_dispense" and dest_mix_after_dispense:
        protocol.comment(f"Post-dispense mix: {dest_mix_reps}x at {dest_mix_volume} uL")
    protocol.comment("P200 tips used: 8 (for mixing)")
    if dispense_mode == "wet_dispense":
        protocol.comment("P50 tips used: 96 (unique tips per transfer)")
    else:
        protocol.comment("P50 tips used: 8 (reused)")
    protocol.comment("=" * 60)
