"""AI Scientist Compound Plate Generation Protocol.

This protocol performs compound plate generation by transferring volumes from a
24 deep well reagent plate to a 96 well flat destination plate.

Features:
- Accepts a nested array of [[source_well, dest_well, volume], ...] transfers
- Auto-selects pipette (P50/P200/P1000) based on transfer volume
- Implements lid handling with different offsets for deep well vs flat plates
- Uses anti-contamination techniques (blow out, delay, jiggle, air gap)

Deck Layout:
- A1: P1000 tips
- A2: P200 tips
- A3: P50 tips
- B1: Reagent plate (24 deep well, lidded)
- B2: Destination plate (96 well flat, lidded)
- C1: Reagent lid storage
- C2: Destination lid storage
- Waste chute for tip disposal
"""

import json

from opentrons import protocol_api, types

metadata = {
    "protocolName": "AI Scientist Compound Plate Generation",
    "author": "Monomer Bio",
    "description": "Transfer compounds from reagent plate to destination plate with lid handling",
}

requirements = {"robotType": "Flex", "apiLevel": "2.24"}

### MONOMER_PARAMS_START ###
### Don't edit this cursor ###
params = {
    "reagent_plate_slot": "B1",
    "dest_plate_slot": "B2",
    "reagent_lid_slot": "C1",
    "dest_lid_slot": "C2",
    "tiprack_p1000_slot": "A1",
    "tiprack_p200_slot": "A2",
    "tiprack_p50_slot": "A3",
    "transfer_array": [["A1", "C5", 180.0], ["A1", "C8", 180.0], ["A1", "C12", 180.0], ["A1", "A4", 180.0], ["A1", "B3", 180.0], ["A1", "G10", 180.0], ["B1", "H1", 14.0], ["B1", "E12", 14.0], ["B1", "F3", 14.0], ["B1", "A10", 13.0], ["B1", "C10", 13.0], ["B1", "C3", 13.0], ["B1", "A2", 15.0], ["B1", "F9", 15.0], ["B1", "B4", 15.0], ["B1", "F1", 10.0], ["B1", "F4", 10.0], ["B1", "A11", 10.0], ["B1", "E5", 16.0], ["B1", "G3", 16.0], ["B1", "E4", 16.0], ["B1", "H6", 14.0], ["B1", "E2", 14.0], ["B1", "D6", 14.0], ["B1", "F6", 15.0], ["B1", "C7", 15.0], ["B1", "E8", 15.0], ["B1", "G1", 10.0], ["B1", "D10", 10.0], ["B1", "C9", 10.0], ["B1", "G9", 10.0], ["B1", "F8", 10.0], ["B1", "H8", 10.0], ["B1", "A9", 15.0], ["B1", "D2", 15.0], ["B1", "G5", 15.0], ["B1", "G8", 10.0], ["B1", "D12", 10.0], ["B1", "D9", 10.0], ["B1", "D7", 10.0], ["B1", "H11", 10.0], ["B1", "E3", 10.0], ["B1", "G11", 10.0], ["B1", "B1", 10.0], ["B1", "D1", 10.0], ["B1", "B12", 10.0], ["B1", "D4", 10.0], ["B1", "D5", 10.0], ["B1", "B7", 10.0], ["B1", "G6", 10.0], ["B1", "F11", 10.0], ["B1", "G7", 35.0], ["B1", "D11", 35.0], ["B1", "A3", 35.0], ["B1", "A6", 26.0], ["B1", "A7", 26.0], ["B1", "B10", 26.0], ["B1", "B8", 34.0], ["B1", "G2", 34.0], ["B1", "D8", 34.0], ["B1", "G12", 39.0], ["B1", "B9", 39.0], ["B1", "A1", 39.0], ["B1", "H9", 24.0], ["B1", "E10", 24.0], ["B1", "H7", 24.0], ["B1", "E6", 22.0], ["B1", "H4", 22.0], ["B1", "C2", 22.0], ["B1", "F12", 17.0], ["B1", "H12", 17.0], ["B1", "F5", 17.0], ["B1", "C6", 17.0], ["B1", "C4", 17.0], ["B1", "H2", 17.0], ["B1", "H10", 27.0], ["B1", "A5", 27.0], ["B1", "E7", 27.0], ["B1", "G4", 32.0], ["B1", "A12", 32.0], ["B1", "F10", 32.0], ["B1", "H3", 32.0], ["B1", "B2", 32.0], ["B1", "B6", 32.0], ["C1", "H1", 11.0], ["C1", "E12", 11.0], ["C1", "F3", 11.0], ["C1", "A10", 10.0], ["C1", "C10", 10.0], ["C1", "C3", 10.0], ["C1", "A2", 10.0], ["C1", "F9", 10.0], ["C1", "B4", 10.0], ["C1", "F1", 10.0], ["C1", "F4", 10.0], ["C1", "A11", 10.0], ["C1", "E5", 10.0], ["C1", "G3", 10.0], ["C1", "E4", 10.0], ["C1", "H6", 13.0], ["C1", "E2", 13.0], ["C1", "D6", 13.0], ["C1", "F6", 13.0], ["C1", "C7", 13.0], ["C1", "E8", 13.0], ["C1", "G1", 10.0], ["C1", "D10", 10.0], ["C1", "C9", 10.0], ["C1", "G9", 10.0], ["C1", "F8", 10.0], ["C1", "H8", 10.0], ["C1", "A9", 10.0], ["C1", "D2", 10.0], ["C1", "G5", 10.0], ["C1", "G8", 10.0], ["C1", "D12", 10.0], ["C1", "D9", 10.0], ["C1", "D7", 11.0], ["C1", "H11", 11.0], ["C1", "E3", 11.0], ["C1", "G11", 18.0], ["C1", "B1", 18.0], ["C1", "D1", 18.0], ["C1", "B12", 17.0], ["C1", "D4", 17.0], ["C1", "D5", 17.0], ["C1", "B7", 17.0], ["C1", "G6", 17.0], ["C1", "F11", 17.0], ["C1", "B8", 13.0], ["C1", "G2", 13.0], ["C1", "D8", 13.0], ["C1", "F12", 12.0], ["C1", "H12", 12.0], ["C1", "F5", 12.0], ["D1", "H1", 19.0], ["D1", "E12", 19.0], ["D1", "F3", 19.0], ["D1", "A10", 15.0], ["D1", "C10", 15.0], ["D1", "C3", 15.0], ["D1", "A2", 19.0], ["D1", "F9", 19.0], ["D1", "B4", 19.0], ["D1", "F1", 13.0], ["D1", "F4", 13.0], ["D1", "A11", 13.0], ["D1", "E5", 20.0], ["D1", "G3", 20.0], ["D1", "E4", 20.0], ["D1", "H6", 15.0], ["D1", "E2", 15.0], ["D1", "D6", 15.0], ["D1", "F6", 15.0], ["D1", "C7", 15.0], ["D1", "E8", 15.0], ["D1", "G1", 17.0], ["D1", "D10", 17.0], ["D1", "C9", 17.0], ["D1", "G9", 15.0], ["D1", "F8", 15.0], ["D1", "H8", 15.0], ["D1", "A9", 19.0], ["D1", "D2", 19.0], ["D1", "G5", 19.0], ["D1", "G8", 16.0], ["D1", "D12", 16.0], ["D1", "D9", 16.0], ["D1", "D7", 16.0], ["D1", "H11", 16.0], ["D1", "E3", 16.0], ["D1", "G11", 19.0], ["D1", "B1", 19.0], ["D1", "D1", 19.0], ["D1", "B12", 18.0], ["D1", "D4", 18.0], ["D1", "D5", 18.0], ["D1", "B7", 17.0], ["D1", "G6", 17.0], ["D1", "F11", 17.0], ["D1", "B11", 26.0], ["D1", "E11", 26.0], ["D1", "C1", 26.0], ["D1", "A6", 12.0], ["D1", "A7", 12.0], ["D1", "B10", 12.0], ["D1", "E1", 18.0], ["D1", "F2", 18.0], ["D1", "H5", 18.0], ["D1", "G4", 23.0], ["D1", "A12", 23.0], ["D1", "F10", 23.0], ["D1", "H3", 14.0], ["D1", "B2", 14.0], ["D1", "B6", 14.0], ["A2", "H1", 12.0], ["A2", "E12", 12.0], ["A2", "F3", 12.0], ["A2", "A10", 10.0], ["A2", "C10", 10.0], ["A2", "C3", 10.0], ["A2", "A2", 12.0], ["A2", "F9", 12.0], ["A2", "B4", 12.0], ["A2", "F1", 11.0], ["A2", "F4", 11.0], ["A2", "A11", 11.0], ["A2", "E5", 13.0], ["A2", "G3", 13.0], ["A2", "E4", 13.0], ["A2", "H6", 13.0], ["A2", "E2", 13.0], ["A2", "D6", 13.0], ["A2", "F6", 13.0], ["A2", "C7", 13.0], ["A2", "E8", 13.0], ["A2", "G1", 13.0], ["A2", "D10", 13.0], ["A2", "C9", 13.0], ["A2", "G9", 12.0], ["A2", "F8", 12.0], ["A2", "H8", 12.0], ["A2", "A9", 12.0], ["A2", "D2", 12.0], ["A2", "G5", 12.0], ["A2", "G8", 10.0], ["A2", "D12", 10.0], ["A2", "D9", 10.0], ["A2", "D7", 14.0], ["A2", "H11", 14.0], ["A2", "E3", 14.0], ["A2", "G11", 10.0], ["A2", "B1", 10.0], ["A2", "D1", 10.0], ["A2", "B12", 16.0], ["A2", "D4", 16.0], ["A2", "D5", 16.0], ["A2", "B7", 12.0], ["A2", "G6", 12.0], ["A2", "F11", 12.0], ["A2", "E9", 16.0], ["A2", "A8", 16.0], ["A2", "C11", 16.0], ["A2", "B5", 29.0], ["A2", "D3", 29.0], ["A2", "F7", 29.0], ["A2", "B8", 15.0], ["A2", "G2", 15.0], ["A2", "D8", 15.0], ["A2", "G12", 13.0], ["A2", "B9", 13.0], ["A2", "A1", 13.0], ["A2", "H10", 18.0], ["A2", "A5", 18.0], ["A2", "E7", 18.0], ["B2", "H1", 19.0], ["B2", "E12", 19.0], ["B2", "F3", 19.0], ["B2", "A10", 22.0], ["B2", "C10", 22.0], ["B2", "C3", 22.0], ["B2", "A2", 18.0], ["B2", "F9", 18.0], ["B2", "B4", 18.0], ["B2", "F1", 17.0], ["B2", "F4", 17.0], ["B2", "A11", 17.0], ["B2", "E5", 22.0], ["B2", "G3", 22.0], ["B2", "E4", 22.0], ["B2", "H6", 19.0], ["B2", "E2", 19.0], ["B2", "D6", 19.0], ["B2", "F6", 16.0], ["B2", "C7", 16.0], ["B2", "E8", 16.0], ["B2", "G1", 18.0], ["B2", "D10", 18.0], ["B2", "C9", 18.0], ["B2", "G9", 16.0], ["B2", "F8", 16.0], ["B2", "H8", 16.0], ["B2", "A9", 19.0], ["B2", "D2", 19.0], ["B2", "G5", 19.0], ["B2", "G8", 16.0], ["B2", "D12", 16.0], ["B2", "D9", 16.0], ["B2", "D7", 19.0], ["B2", "H11", 19.0], ["B2", "E3", 19.0], ["B2", "G11", 19.0], ["B2", "B1", 19.0], ["B2", "D1", 19.0], ["B2", "B12", 16.0], ["B2", "D4", 16.0], ["B2", "D5", 16.0], ["B2", "B7", 16.0], ["B2", "G6", 16.0], ["B2", "F11", 16.0], ["B2", "E9", 22.0], ["B2", "A8", 22.0], ["B2", "C11", 22.0], ["B2", "B11", 18.0], ["B2", "E11", 18.0], ["B2", "C1", 18.0], ["B2", "A6", 29.0], ["B2", "A7", 29.0], ["B2", "B10", 29.0], ["B2", "E1", 18.0], ["B2", "F2", 18.0], ["B2", "H5", 18.0], ["B2", "G12", 19.0], ["B2", "B9", 19.0], ["B2", "A1", 19.0], ["B2", "H9", 25.0], ["B2", "E10", 25.0], ["B2", "H7", 25.0], ["B2", "E6", 24.0], ["B2", "H4", 24.0], ["B2", "C2", 24.0], ["B2", "F12", 19.0], ["B2", "H12", 19.0], ["B2", "F5", 19.0], ["B2", "C6", 16.0], ["B2", "C4", 16.0], ["B2", "H2", 16.0], ["B2", "H10", 27.0], ["B2", "A5", 27.0], ["B2", "E7", 27.0], ["C2", "H1", 18.0], ["C2", "E12", 18.0], ["C2", "F3", 18.0], ["C2", "A10", 10.0], ["C2", "C10", 10.0], ["C2", "C3", 10.0], ["C2", "A2", 19.0], ["C2", "F9", 19.0], ["C2", "B4", 19.0], ["C2", "F1", 18.0], ["C2", "F4", 18.0], ["C2", "A11", 18.0], ["C2", "E5", 20.0], ["C2", "G3", 20.0], ["C2", "E4", 20.0], ["C2", "H6", 19.0], ["C2", "E2", 19.0], ["C2", "D6", 19.0], ["C2", "F6", 16.0], ["C2", "C7", 16.0], ["C2", "E8", 16.0], ["C2", "G1", 16.0], ["C2", "D10", 16.0], ["C2", "C9", 16.0], ["C2", "G9", 16.0], ["C2", "F8", 16.0], ["C2", "H8", 16.0], ["C2", "A9", 18.0], ["C2", "D2", 18.0], ["C2", "G5", 18.0], ["C2", "G8", 13.0], ["C2", "D12", 13.0], ["C2", "D9", 13.0], ["C2", "D7", 17.0], ["C2", "H11", 17.0], ["C2", "E3", 17.0], ["C2", "G11", 18.0], ["C2", "B1", 18.0], ["C2", "D1", 18.0], ["C2", "B12", 15.0], ["C2", "D4", 15.0], ["C2", "D5", 15.0], ["C2", "B7", 18.0], ["C2", "G6", 18.0], ["C2", "F11", 18.0], ["C2", "G7", 21.0], ["C2", "D11", 21.0], ["C2", "A3", 21.0], ["C2", "B5", 24.0], ["C2", "D3", 24.0], ["C2", "F7", 24.0], ["C2", "A6", 21.0], ["C2", "A7", 21.0], ["C2", "B10", 21.0], ["C2", "E1", 12.0], ["C2", "F2", 12.0], ["C2", "H5", 12.0], ["C2", "B8", 23.0], ["C2", "G2", 23.0], ["C2", "D8", 23.0], ["C2", "G12", 16.0], ["C2", "B9", 16.0], ["C2", "A1", 16.0], ["C2", "C6", 32.0], ["C2", "C4", 32.0], ["C2", "H2", 32.0], ["C2", "H10", 17.0], ["C2", "A5", 17.0], ["C2", "E7", 17.0], ["D2", "H1", 13.0], ["D2", "E12", 13.0], ["D2", "F3", 13.0], ["D2", "A10", 15.0], ["D2", "C10", 15.0], ["D2", "C3", 15.0], ["D2", "A2", 12.0], ["D2", "F9", 12.0], ["D2", "B4", 12.0], ["D2", "F1", 17.0], ["D2", "F4", 17.0], ["D2", "A11", 17.0], ["D2", "E5", 10.0], ["D2", "G3", 10.0], ["D2", "E4", 10.0], ["D2", "H6", 13.0], ["D2", "E2", 13.0], ["D2", "D6", 13.0], ["D2", "F6", 16.0], ["D2", "C7", 16.0], ["D2", "E8", 16.0], ["D2", "G1", 13.0], ["D2", "D10", 13.0], ["D2", "C9", 13.0], ["D2", "G9", 15.0], ["D2", "F8", 15.0], ["D2", "H8", 15.0], ["D2", "A9", 12.0], ["D2", "D2", 12.0], ["D2", "G5", 12.0], ["D2", "G8", 17.0], ["D2", "D12", 17.0], ["D2", "D9", 17.0], ["D2", "D7", 11.0], ["D2", "H11", 11.0], ["D2", "E3", 11.0], ["D2", "G11", 14.0], ["D2", "B1", 14.0], ["D2", "D1", 14.0], ["D2", "B12", 13.0], ["D2", "D4", 13.0], ["D2", "D5", 13.0], ["D2", "B7", 14.0], ["D2", "G6", 14.0], ["D2", "F11", 14.0], ["D2", "G7", 35.0], ["D2", "D11", 35.0], ["D2", "A3", 35.0], ["D2", "B5", 26.0], ["D2", "D3", 26.0], ["D2", "F7", 26.0], ["D2", "E1", 12.0], ["D2", "F2", 12.0], ["D2", "H5", 12.0], ["D2", "E6", 22.0], ["D2", "H4", 22.0], ["D2", "C2", 22.0], ["D2", "H3", 17.0], ["D2", "B2", 17.0], ["D2", "B6", 17.0], ["A3", "H1", 16.0], ["A3", "E12", 16.0], ["A3", "F3", 16.0], ["A3", "A10", 18.0], ["A3", "C10", 18.0], ["A3", "C3", 18.0], ["A3", "A2", 14.0], ["A3", "F9", 14.0], ["A3", "B4", 14.0], ["A3", "F1", 21.0], ["A3", "F4", 21.0], ["A3", "A11", 21.0], ["A3", "E5", 10.0], ["A3", "G3", 10.0], ["A3", "E4", 10.0], ["A3", "H6", 17.0], ["A3", "E2", 17.0], ["A3", "D6", 17.0], ["A3", "F6", 17.0], ["A3", "C7", 17.0], ["A3", "E8", 17.0], ["A3", "G1", 19.0], ["A3", "D10", 19.0], ["A3", "C9", 19.0], ["A3", "G9", 19.0], ["A3", "F8", 19.0], ["A3", "H8", 19.0], ["A3", "A9", 14.0], ["A3", "D2", 14.0], ["A3", "G5", 14.0], ["A3", "G8", 19.0], ["A3", "D12", 19.0], ["A3", "D9", 19.0], ["A3", "D7", 18.0], ["A3", "H11", 18.0], ["A3", "E3", 18.0], ["A3", "G11", 12.0], ["A3", "B1", 12.0], ["A3", "D1", 12.0], ["A3", "B12", 11.0], ["A3", "D4", 11.0], ["A3", "D5", 11.0], ["A3", "B7", 12.0], ["A3", "G6", 12.0], ["A3", "F11", 12.0], ["A3", "E9", 26.0], ["A3", "A8", 26.0], ["A3", "C11", 26.0], ["A3", "G7", 30.0], ["A3", "D11", 30.0], ["A3", "A3", 30.0], ["A3", "B5", 31.0], ["A3", "D3", 31.0], ["A3", "F7", 31.0], ["A3", "B11", 29.0], ["A3", "E11", 29.0], ["A3", "C1", 29.0], ["A3", "E1", 26.0], ["A3", "F2", 26.0], ["A3", "H5", 26.0], ["A3", "B8", 27.0], ["A3", "G2", 27.0], ["A3", "D8", 27.0], ["A3", "G12", 20.0], ["A3", "B9", 20.0], ["A3", "A1", 20.0], ["A3", "H9", 33.0], ["A3", "E10", 33.0], ["A3", "H7", 33.0], ["A3", "E6", 15.0], ["A3", "H4", 15.0], ["A3", "C2", 15.0], ["A3", "F12", 30.0], ["A3", "H12", 30.0], ["A3", "F5", 30.0], ["A3", "C6", 48.0], ["A3", "C4", 48.0], ["A3", "H2", 48.0], ["A3", "H10", 21.0], ["A3", "A5", 21.0], ["A3", "E7", 21.0], ["B3", "H1", 18.0], ["B3", "E12", 18.0], ["B3", "F3", 18.0], ["B3", "A10", 16.0], ["B3", "C10", 16.0], ["B3", "C3", 16.0], ["B3", "A2", 19.0], ["B3", "F9", 19.0], ["B3", "B4", 19.0], ["B3", "F1", 11.0], ["B3", "F4", 11.0], ["B3", "A11", 11.0], ["B3", "E5", 19.0], ["B3", "G3", 19.0], ["B3", "E4", 19.0], ["B3", "H6", 17.0], ["B3", "E2", 17.0], ["B3", "D6", 17.0], ["B3", "F6", 18.0], ["B3", "C7", 18.0], ["B3", "E8", 18.0], ["B3", "G1", 22.0], ["B3", "D10", 22.0], ["B3", "C9", 22.0], ["B3", "G9", 24.0], ["B3", "F8", 24.0], ["B3", "H8", 24.0], ["B3", "A9", 19.0], ["B3", "D2", 19.0], ["B3", "G5", 19.0], ["B3", "G8", 23.0], ["B3", "D12", 23.0], ["B3", "D9", 23.0], ["B3", "D7", 22.0], ["B3", "H11", 22.0], ["B3", "E3", 22.0], ["B3", "G11", 16.0], ["B3", "B1", 16.0], ["B3", "D1", 16.0], ["B3", "B12", 16.0], ["B3", "D4", 16.0], ["B3", "D5", 16.0], ["B3", "B7", 17.0], ["B3", "G6", 17.0], ["B3", "F11", 17.0], ["B3", "E9", 29.0], ["B3", "A8", 29.0], ["B3", "C11", 29.0], ["B3", "B5", 40.0], ["B3", "D3", 40.0], ["B3", "F7", 40.0], ["B3", "B11", 32.0], ["B3", "E11", 32.0], ["B3", "C1", 32.0], ["B3", "A6", 30.0], ["B3", "A7", 30.0], ["B3", "B10", 30.0], ["B3", "E1", 15.0], ["B3", "F2", 15.0], ["B3", "H5", 15.0], ["B3", "B8", 22.0], ["B3", "G2", 22.0], ["B3", "D8", 22.0], ["B3", "G12", 12.0], ["B3", "B9", 12.0], ["B3", "A1", 12.0], ["B3", "H9", 19.0], ["B3", "E10", 19.0], ["B3", "H7", 19.0], ["B3", "E6", 29.0], ["B3", "H4", 29.0], ["B3", "C2", 29.0], ["B3", "F12", 34.0], ["B3", "H12", 34.0], ["B3", "F5", 34.0], ["B3", "C6", 14.0], ["B3", "C4", 14.0], ["B3", "H2", 14.0], ["B3", "H10", 28.0], ["B3", "A5", 28.0], ["B3", "E7", 28.0], ["B3", "G4", 20.0], ["B3", "A12", 20.0], ["B3", "F10", 20.0], ["B3", "H3", 16.0], ["B3", "B2", 16.0], ["B3", "B6", 16.0], ["C3", "H1", 10.0], ["C3", "E12", 10.0], ["C3", "F3", 10.0], ["C3", "A10", 21.0], ["C3", "C10", 21.0], ["C3", "C3", 21.0], ["C3", "A2", 12.0], ["C3", "F9", 12.0], ["C3", "B4", 12.0], ["C3", "F1", 10.0], ["C3", "F4", 10.0], ["C3", "A11", 10.0], ["C3", "E5", 10.0], ["C3", "G3", 10.0], ["C3", "E4", 10.0], ["C3", "H6", 10.0], ["C3", "E2", 10.0], ["C3", "D6", 10.0], ["C3", "F6", 11.0], ["C3", "C7", 11.0], ["C3", "E8", 11.0], ["C3", "G1", 10.0], ["C3", "D10", 10.0], ["C3", "C9", 10.0], ["C3", "G9", 10.0], ["C3", "F8", 10.0], ["C3", "H8", 10.0], ["C3", "A9", 12.0], ["C3", "D2", 12.0], ["C3", "G5", 12.0], ["C3", "G8", 13.0], ["C3", "D12", 13.0], ["C3", "D9", 13.0], ["C3", "D7", 10.0], ["C3", "H11", 10.0], ["C3", "E3", 10.0], ["C3", "G11", 10.0], ["C3", "B1", 10.0], ["C3", "D1", 10.0], ["C3", "B12", 17.0], ["C3", "D4", 17.0], ["C3", "D5", 17.0], ["C3", "B7", 10.0], ["C3", "G6", 10.0], ["C3", "F11", 10.0], ["C3", "E9", 22.0], ["C3", "A8", 22.0], ["C3", "C11", 22.0], ["C3", "G7", 26.0], ["C3", "D11", 26.0], ["C3", "A3", 26.0], ["C3", "B5", 17.0], ["C3", "D3", 17.0], ["C3", "F7", 17.0], ["C3", "B11", 24.0], ["C3", "E11", 24.0], ["C3", "C1", 24.0], ["C3", "A6", 20.0], ["C3", "A7", 20.0], ["C3", "B10", 20.0], ["C3", "E1", 32.0], ["C3", "F2", 32.0], ["C3", "H5", 32.0], ["C3", "B8", 18.0], ["C3", "G2", 18.0], ["C3", "D8", 18.0], ["C3", "G12", 16.0], ["C3", "B9", 16.0], ["C3", "A1", 16.0], ["C3", "H9", 31.0], ["C3", "E10", 31.0], ["C3", "H7", 31.0], ["C3", "E6", 34.0], ["C3", "H4", 34.0], ["C3", "C2", 34.0], ["C3", "F12", 15.0], ["C3", "H12", 15.0], ["C3", "F5", 15.0], ["C3", "C6", 26.0], ["C3", "C4", 26.0], ["C3", "H2", 26.0], ["C3", "H10", 23.0], ["C3", "A5", 23.0], ["C3", "E7", 23.0], ["C3", "G4", 26.0], ["C3", "A12", 26.0], ["C3", "F10", 26.0], ["C3", "H3", 32.0], ["C3", "B2", 32.0], ["C3", "B6", 32.0], ["D3", "H1", 10.0], ["D3", "E12", 10.0], ["D3", "F3", 10.0], ["D3", "A10", 10.0], ["D3", "C10", 10.0], ["D3", "C3", 10.0], ["D3", "A2", 10.0], ["D3", "F9", 10.0], ["D3", "B4", 10.0], ["D3", "F1", 10.0], ["D3", "F4", 10.0], ["D3", "A11", 10.0], ["D3", "E5", 10.0], ["D3", "G3", 10.0], ["D3", "E4", 10.0], ["D3", "H6", 10.0], ["D3", "E2", 10.0], ["D3", "D6", 10.0], ["D3", "F6", 10.0], ["D3", "C7", 10.0], ["D3", "E8", 10.0], ["D3", "G1", 10.0], ["D3", "D10", 10.0], ["D3", "C9", 10.0], ["D3", "G9", 10.0], ["D3", "F8", 10.0], ["D3", "H8", 10.0], ["D3", "A9", 10.0], ["D3", "D2", 10.0], ["D3", "G5", 10.0], ["D3", "G8", 10.0], ["D3", "D12", 10.0], ["D3", "D9", 10.0], ["D3", "D7", 10.0], ["D3", "H11", 10.0], ["D3", "E3", 10.0], ["D3", "G11", 14.0], ["D3", "B1", 14.0], ["D3", "D1", 14.0], ["D3", "B12", 11.0], ["D3", "D4", 11.0], ["D3", "D5", 11.0], ["D3", "B7", 17.0], ["D3", "G6", 17.0], ["D3", "F11", 17.0], ["D3", "E9", 31.0], ["D3", "A8", 31.0], ["D3", "C11", 31.0], ["D3", "G7", 33.0], ["D3", "D11", 33.0], ["D3", "A3", 33.0], ["D3", "B5", 13.0], ["D3", "D3", 13.0], ["D3", "F7", 13.0], ["D3", "B11", 31.0], ["D3", "E11", 31.0], ["D3", "C1", 31.0], ["D3", "A6", 18.0], ["D3", "A7", 18.0], ["D3", "B10", 18.0], ["D3", "E1", 27.0], ["D3", "F2", 27.0], ["D3", "H5", 27.0], ["D3", "B8", 28.0], ["D3", "G2", 28.0], ["D3", "D8", 28.0], ["D3", "G12", 18.0], ["D3", "B9", 18.0], ["D3", "A1", 18.0], ["D3", "H9", 33.0], ["D3", "E10", 33.0], ["D3", "H7", 33.0], ["D3", "E6", 19.0], ["D3", "H4", 19.0], ["D3", "C2", 19.0], ["D3", "F12", 19.0], ["D3", "H12", 19.0], ["D3", "F5", 19.0], ["D3", "C6", 27.0], ["D3", "C4", 27.0], ["D3", "H2", 27.0], ["D3", "H10", 19.0], ["D3", "A5", 19.0], ["D3", "E7", 19.0], ["D3", "G4", 29.0], ["D3", "A12", 29.0], ["D3", "F10", 29.0], ["D3", "H3", 20.0], ["D3", "B2", 20.0], ["D3", "B6", 20.0], ["A4", "H1", 10.0], ["A4", "E12", 10.0], ["A4", "F3", 10.0], ["A4", "A10", 10.0], ["A4", "C10", 10.0], ["A4", "C3", 10.0], ["A4", "A2", 10.0], ["A4", "F9", 10.0], ["A4", "B4", 10.0], ["A4", "F1", 22.0], ["A4", "F4", 22.0], ["A4", "A11", 22.0], ["A4", "E5", 10.0], ["A4", "G3", 10.0], ["A4", "E4", 10.0], ["A4", "H6", 10.0], ["A4", "E2", 10.0], ["A4", "D6", 10.0], ["A4", "F6", 10.0], ["A4", "C7", 10.0], ["A4", "E8", 10.0], ["A4", "G1", 12.0], ["A4", "D10", 12.0], ["A4", "C9", 12.0], ["A4", "G9", 13.0], ["A4", "F8", 13.0], ["A4", "H8", 13.0], ["A4", "A9", 10.0], ["A4", "D2", 10.0], ["A4", "G5", 10.0], ["A4", "G8", 13.0], ["A4", "D12", 13.0], ["A4", "D9", 13.0], ["A4", "D7", 12.0], ["A4", "H11", 12.0], ["A4", "E3", 12.0], ["A4", "G11", 10.0], ["A4", "B1", 10.0], ["A4", "D1", 10.0], ["A4", "B12", 10.0], ["A4", "D4", 10.0], ["A4", "D5", 10.0], ["A4", "B7", 10.0], ["A4", "G6", 10.0], ["A4", "F11", 10.0], ["A4", "E9", 18.0], ["A4", "A8", 18.0], ["A4", "C11", 18.0], ["A4", "E1", 20.0], ["A4", "F2", 20.0], ["A4", "H5", 20.0], ["A4", "H9", 15.0], ["A4", "E10", 15.0], ["A4", "H7", 15.0], ["A4", "G4", 20.0], ["A4", "A12", 20.0], ["A4", "F10", 20.0], ["A4", "H3", 19.0], ["A4", "B2", 19.0], ["A4", "B6", 19.0], ["B4", "H1", 10.0], ["B4", "E12", 10.0], ["B4", "F3", 10.0], ["B4", "A10", 10.0], ["B4", "C10", 10.0], ["B4", "C3", 10.0], ["B4", "A2", 10.0], ["B4", "F9", 10.0], ["B4", "B4", 10.0], ["B4", "F1", 10.0], ["B4", "F4", 10.0], ["B4", "A11", 10.0], ["B4", "E5", 10.0], ["B4", "G3", 10.0], ["B4", "E4", 10.0], ["B4", "H6", 10.0], ["B4", "E2", 10.0], ["B4", "D6", 10.0], ["B4", "F6", 10.0], ["B4", "C7", 10.0], ["B4", "E8", 10.0], ["B4", "G1", 10.0], ["B4", "D10", 10.0], ["B4", "C9", 10.0], ["B4", "G9", 10.0], ["B4", "F8", 10.0], ["B4", "H8", 10.0], ["B4", "A9", 10.0], ["B4", "D2", 10.0], ["B4", "G5", 10.0], ["B4", "G8", 10.0], ["B4", "D12", 10.0], ["B4", "D9", 10.0], ["B4", "D7", 10.0], ["B4", "H11", 10.0], ["B4", "E3", 10.0], ["B4", "G11", 10.0], ["B4", "B1", 10.0], ["B4", "D1", 10.0], ["B4", "B12", 10.0], ["B4", "D4", 10.0], ["B4", "D5", 10.0], ["B4", "B7", 10.0], ["B4", "G6", 10.0], ["B4", "F11", 10.0], ["B4", "E9", 16.0], ["B4", "A8", 16.0], ["B4", "C11", 16.0], ["B4", "B11", 20.0], ["B4", "E11", 20.0], ["B4", "C1", 20.0], ["B4", "A6", 24.0], ["B4", "A7", 24.0], ["B4", "B10", 24.0], ["B4", "G12", 27.0], ["B4", "B9", 27.0], ["B4", "A1", 27.0], ["B4", "E6", 15.0], ["B4", "H4", 15.0], ["B4", "C2", 15.0], ["B4", "F12", 34.0], ["B4", "H12", 34.0], ["B4", "F5", 34.0], ["B4", "G4", 30.0], ["B4", "A12", 30.0], ["B4", "F10", 30.0], ["B4", "H3", 30.0], ["B4", "B2", 30.0], ["B4", "B6", 30.0]],
    "reuse_tips_for_same_source": True,
    "p1000_tip_array_to_process": [],
    "p200_tip_array_to_process": ["A1"],
    "p50_tip_array_to_process": ["A1", "B1", "C1", "D1", "E1", "F1", "G1", "H1", "A2", "B2", "C2", "D2", "E2"],
}
### MONOMER_PARAMS_END ###

reagent_plate_slot = params["reagent_plate_slot"]
dest_plate_slot = params["dest_plate_slot"]
reagent_lid_slot = params.get("reagent_lid_slot", "C1")
dest_lid_slot = params.get("dest_lid_slot", "C2")
# Ensure lid slots are strings (OT API expects str/int, not list)
if isinstance(reagent_lid_slot, list) and len(reagent_lid_slot) == 1:
    reagent_lid_slot = reagent_lid_slot[0]
if isinstance(dest_lid_slot, list) and len(dest_lid_slot) == 1:
    dest_lid_slot = dest_lid_slot[0]
tiprack_p1000_slot = params["tiprack_p1000_slot"]
tiprack_p200_slot = params["tiprack_p200_slot"]
tiprack_p50_slot = params["tiprack_p50_slot"]
transfer_array = params["transfer_array"]
if isinstance(transfer_array, str):
    transfer_array = json.loads(transfer_array)
reuse_tips_for_same_source = params.get("reuse_tips_for_same_source", True)
p1000_tip_array_to_process = params.get("p1000_tip_array_to_process", [])
p200_tip_array_to_process = params.get("p200_tip_array_to_process", [])
p50_tip_array_to_process = params.get("p50_tip_array_to_process", [])
# Parse tip arrays if passed as strings
if isinstance(p1000_tip_array_to_process, str):
    p1000_tip_array_to_process = json.loads(p1000_tip_array_to_process)
if isinstance(p200_tip_array_to_process, str):
    p200_tip_array_to_process = json.loads(p200_tip_array_to_process)
if isinstance(p50_tip_array_to_process, str):
    p50_tip_array_to_process = json.loads(p50_tip_array_to_process)


def run(
    protocol: protocol_api.ProtocolContext,
    reagent_plate_slot: str = reagent_plate_slot,
    dest_plate_slot: str = dest_plate_slot,
    reagent_lid_slot: str = reagent_lid_slot,
    dest_lid_slot: str = dest_lid_slot,
    tiprack_p1000_slot: str = tiprack_p1000_slot,
    tiprack_p200_slot: str = tiprack_p200_slot,
    tiprack_p50_slot: str = tiprack_p50_slot,
    transfer_array: list = transfer_array,
    reuse_tips_for_same_source: bool = reuse_tips_for_same_source,
    p1000_tip_array_to_process: list = p1000_tip_array_to_process,
    p200_tip_array_to_process: list = p200_tip_array_to_process,
    p50_tip_array_to_process: list = p50_tip_array_to_process,
):
    """Execute compound plate generation with lid handling.

    :param protocol: The protocol context
    :param reagent_plate_slot: Deck slot for reagent plate (24 deep well)
    :param dest_plate_slot: Deck slot for destination plate (96 well flat)
    :param reagent_lid_slot: Deck slot for reagent plate lid storage
    :param dest_lid_slot: Deck slot for destination plate lid storage
    :param tiprack_p1000_slot: Deck slot for P1000 tip rack
    :param tiprack_p200_slot: Deck slot for P200 tip rack
    :param tiprack_p50_slot: Deck slot for P50 tip rack
    :param transfer_array: Nested array of [[source_well, dest_well, volume_uL], ...]
    :param reuse_tips_for_same_source: If True, reuse tip for same source well
    :param p1000_tip_array_to_process: Array of tip wells to use for P1000 tips
    :param p200_tip_array_to_process: Array of tip wells to use for P200 tips
    :param p50_tip_array_to_process: Array of tip wells to use for P50 tips
    """
    # =========================================================================
    # CONFIGURATION
    # =========================================================================

    # Lid configuration for different plate types
    # Deep well plates are taller than flat plates
    LID_CONFIG = {
        "deep_well": {
            "plate_height": 42.0,  # Height of deep well plate in mm
            "lid_pickup_offset": -21,  # Offset when picking up lid from plate
            "lid_drop_offset": -15,  # Offset when dropping lid to storage
            "lid_storage_pickup_offset": -17,  # Offset when picking up from storage
        },
        "flat_plate": {
            "plate_height": 14.0,  # Height of flat plate in mm
            "lid_pickup_offset": -13,  # Offset when picking up lid from plate
            "lid_drop_offset": -5,  # Offset when dropping lid to storage
            "lid_storage_pickup_offset": -8,  # Offset when picking up from storage
        },
    }

    # Labware definitions
    REAGENT_PLATE_LABWARE = "nest_24_wellplate_10.4ml"
    DEST_PLATE_LABWARE = "corning_96_wellplate_360ul_flat"
    TIPRACK_P1000_LABWARE = "opentrons_flex_96_filtertiprack_1000ul"
    TIPRACK_P200_LABWARE = "opentrons_flex_96_filtertiprack_200ul"
    TIPRACK_P50_LABWARE = "opentrons_flex_96_filtertiprack_50ul"

    # Pipette volume ranges for optimal accuracy with different tip sizes
    # P1000 pipette can use any tip size - select based on transfer volume
    P50_MAX = 50  # µL - use P50 tips for volumes <= 50
    P200_MAX = 200  # µL - use P200 tips for volumes > 50 and <= 200

    # =========================================================================
    # HELPER FUNCTIONS
    # =========================================================================

    def remove_lid(plate, lid_storage_slot, plate_name, lid_config):
        """Remove lid from plate and store at specified location."""
        protocol.comment(f"Removing lid from {plate_name}...")

        lid_pickup_offset = {
            "x": 0,
            "y": 0,
            "z": lid_config["plate_height"] + lid_config["lid_pickup_offset"],
        }

        lid_drop_offset = {
            "x": 0,
            "y": 0,
            "z": lid_config["lid_drop_offset"],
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

    def replace_lid(lid_labware, plate_slot, plate_name, lid_config):
        """Replace lid from storage back onto plate."""
        protocol.comment(f"Replacing lid onto {plate_name}...")

        lid_pickup_offset = {
            "x": 0,
            "y": 0,
            "z": lid_config["lid_storage_pickup_offset"],
        }

        lid_drop_offset = {
            "x": 0,
            "y": 0,
            "z": lid_config["plate_height"] + lid_config["lid_pickup_offset"],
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

    def select_tip_rack(volume: float):
        """Select the most appropriate tip rack for a given volume.

        Uses P1000 pipette with different tip sizes:
        - P50 tips for volumes <= 50 µL
        - P200 tips for volumes > 50 and <= 200 µL
        - P1000 tips for volumes > 200 µL

        Returns (tiprack, tip_name) tuple.
        """
        if volume <= 0:
            return None, None
        elif volume <= P50_MAX:
            return tiprack_p50, "P50"
        elif volume <= P200_MAX:
            return tiprack_p200, "P200"
        else:
            return tiprack_p1000, "P1000"

    def transfer_with_anti_contamination(
        pipette,
        volume: float,
        source,
        dest,
        pipette_name: str = "P1000",
        is_first_source: bool = False,
        do_blow_out: bool = True,
        do_delay: bool = True,
        do_jiggle: bool = True,
        do_air_gap: bool = True,
    ):
        """Transfer volume with anti-contamination measures.

        Dispense behaviour:
        - First source well: dispense at bottom of dest well + 1 mm (normal speed)
        - All other source wells: dispense at top of dest well - 4 mm at 0.7x speed

        Also includes blow out, delay, jiggle, and air gap.
        """
        # Aspirate from source
        pipette.aspirate(volume, source.bottom(z=2))

        # Dispense to destination
        if is_first_source:
            # First source well: bottom + 1 mm, normal speed
            pipette.dispense(volume, dest.bottom(z=1))
        else:
            # All other source wells: top - 4 mm, 0.7x speed
            pipette.dispense(volume, dest.top(z=-4), rate=0.7)

        if do_blow_out:
            pipette.blow_out(dest.top(z=-2))

        if do_delay:
            protocol.delay(seconds=0.3)

        if do_jiggle:
            # Jiggle to remove hanging droplets
            pipette.move_to(dest.top().move(types.Point(x=1, y=0, z=0)))
            pipette.move_to(dest.top().move(types.Point(x=-1, y=0, z=0)))
            pipette.move_to(dest.top())

        if do_air_gap:
            # Air gap size depends on pipette - smaller for P50 to avoid overflow
            # Skip air gap if volume is at tip capacity
            if pipette_name == "P50" and volume >= 45:
                # Skip air gap for P50 at near-max volume
                pass
            elif pipette_name == "P50":
                pipette.aspirate(2, dest.top(z=5))  # Smaller air gap for P50
            else:
                pipette.aspirate(5, dest.top(z=5))  # Standard air gap

    # =========================================================================
    # LOAD LABWARE
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("AI SCIENTIST COMPOUND PLATE GENERATION")
    protocol.comment("=" * 60)

    # Load waste chute
    protocol.load_waste_chute()
    protocol.comment("Loaded waste chute")

    # Load tip racks
    tiprack_p1000 = protocol.load_labware(TIPRACK_P1000_LABWARE, tiprack_p1000_slot)
    tiprack_p200 = protocol.load_labware(TIPRACK_P200_LABWARE, tiprack_p200_slot)
    tiprack_p50 = protocol.load_labware(TIPRACK_P50_LABWARE, tiprack_p50_slot)
    protocol.comment(f"Loaded P1000 tips at {tiprack_p1000_slot}")
    protocol.comment(f"Loaded P200 tips at {tiprack_p200_slot}")
    protocol.comment(f"Loaded P50 tips at {tiprack_p50_slot}")

    # Load plates
    reagent_plate = protocol.load_labware(
        REAGENT_PLATE_LABWARE, reagent_plate_slot, "Reagent Plate"
    )
    dest_plate = protocol.load_labware(DEST_PLATE_LABWARE, dest_plate_slot, "Destination Plate")
    protocol.comment(f"Loaded reagent plate (deep well) at {reagent_plate_slot}")
    protocol.comment(f"Loaded destination plate (flat) at {dest_plate_slot}")

    # =========================================================================
    # LOAD PIPETTE
    # =========================================================================

    protocol.comment("-" * 40)
    protocol.comment("Loading pipette...")
    protocol.comment("-" * 40)

    # Load single-channel P1000 on left mount
    # This pipette can use P50, P200, or P1000 tips depending on volume
    p1000 = protocol.load_instrument(
        "flex_1channel_1000",
        mount="left",
        tip_racks=[tiprack_p50, tiprack_p200, tiprack_p1000],
    )
    protocol.comment("Loaded P1000 single-channel on left mount")
    protocol.comment("  - Uses P50 tips for volumes <= 50 µL")
    protocol.comment("  - Uses P200 tips for volumes 50-200 µL")
    protocol.comment("  - Uses P1000 tips for volumes > 200 µL")

    # =========================================================================
    # PHASE 1: REMOVE LIDS
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("PHASE 1: REMOVING LIDS FROM PLATES")
    protocol.comment("=" * 60)

    # Remove lid from reagent plate (deep well)
    reagent_lid_removed = remove_lid(
        reagent_plate,
        reagent_lid_slot,
        "Reagent Plate",
        LID_CONFIG["deep_well"],
    )

    if reagent_lid_removed:
        # Reload reagent plate at original location
        del protocol.deck[reagent_plate_slot]
        reagent_plate = protocol.load_labware(
            REAGENT_PLATE_LABWARE, reagent_plate_slot, "Reagent Plate"
        )

    # Remove lid from destination plate (flat)
    dest_lid_removed = remove_lid(
        dest_plate,
        dest_lid_slot,
        "Destination Plate",
        LID_CONFIG["flat_plate"],
    )

    if dest_lid_removed:
        # Reload destination plate at original location
        del protocol.deck[dest_plate_slot]
        dest_plate = protocol.load_labware(DEST_PLATE_LABWARE, dest_plate_slot, "Destination Plate")

    protocol.comment("-" * 40)
    protocol.comment(
        f"Lid removal: Reagent={'OK' if reagent_lid_removed else 'FAIL'}, Dest={'OK' if dest_lid_removed else 'FAIL'}"
    )
    protocol.comment("-" * 40)

    # =========================================================================
    # PHASE 2: EXECUTE TRANSFERS
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("PHASE 2: EXECUTING TRANSFERS")
    protocol.comment(f"Total transfers: {len(transfer_array)}")
    protocol.comment(f"Reuse tips for same source: {reuse_tips_for_same_source}")
    protocol.comment(
        "Dispense: first source well -> bottom + 1 mm; others -> top - 4 mm @ 0.7x speed"
    )
    protocol.comment("=" * 60)

    # Track tip array indices for each tip type
    tip_indices = {"P50": 0, "P200": 0, "P1000": 0}
    tip_arrays = {
        "P50": p50_tip_array_to_process,
        "P200": p200_tip_array_to_process,
        "P1000": p1000_tip_array_to_process,
    }
    tipracks = {"P50": tiprack_p50, "P200": tiprack_p200, "P1000": tiprack_p1000}

    def get_next_tip(tip_name: str):
        """Get the next tip from the provided tip array for a given tip type."""
        tip_array = tip_arrays[tip_name]
        idx = tip_indices[tip_name]
        if idx >= len(tip_array):
            raise RuntimeError(
                f"Ran out of {tip_name} tips! Requested tip {idx + 1} but only {len(tip_array)} provided."
            )
        tip_well = tip_array[idx]
        tip_indices[tip_name] += 1
        return tipracks[tip_name][tip_well]

    # Track tip usage
    tips_used = {"P50": 0, "P200": 0, "P1000": 0}

    # Validate transfer array
    if not transfer_array or len(transfer_array) == 0:
        protocol.comment("WARNING: No transfers specified!")
    else:
        # Determine which mode to use:
        # 1. reuse_tip_source_wells is non-empty: hybrid mode
        #    - Wells in list: reuse tip, dispense at bottom
        #    - Wells not in list: new tip per transfer, dispense at top
        # 2. reuse_tips_for_same_source=True: reuse all (original behavior)
        # 3. reuse_tips_for_same_source=False: new tip per transfer (original behavior)

        if reuse_tips_for_same_source:
            # Group transfers by (source_well, tip_type) to reuse tips per source well
            # This minimizes tip usage while maintaining accuracy
            transfers_by_source_tip = {}  # {(source_well, tip_name): [(dest_well, volume), ...]}

            for i, transfer in enumerate(transfer_array):
                if len(transfer) != 3:
                    protocol.comment(f"WARNING: Invalid transfer format at index {i}: {transfer}")
                    continue

                source_well, dest_well, volume = transfer
                source_well = str(source_well).strip()
                dest_well = str(dest_well).strip()
                volume = float(volume)

                if volume <= 0:
                    protocol.comment(f"WARNING: Skipping zero/negative volume at index {i}")
                    continue

                _, tip_name = select_tip_rack(volume)
                if tip_name:
                    key = (source_well, tip_name)
                    if key not in transfers_by_source_tip:
                        transfers_by_source_tip[key] = []
                    transfers_by_source_tip[key].append((dest_well, volume))

            # Execute transfers grouped by source well and tip type
            # Reuse tip for all transfers from the same source well
            # First source well: dispense at bottom + 1 mm; others: top - 4 mm @ 0.7x
            first_source_well = None
            for (source_well, tip_name), transfers in transfers_by_source_tip.items():
                if not transfers:
                    continue

                if first_source_well is None:
                    first_source_well = source_well
                is_first = source_well == first_source_well

                dispense_desc = "bottom + 1 mm" if is_first else "top - 4 mm @ 0.7x"
                protocol.comment("")
                protocol.comment(
                    f"Processing {len(transfers)} transfers from {source_well} with {tip_name} tip ({dispense_desc})"
                )

                # Pick up tip from the provided tip array
                tip = get_next_tip(tip_name)
                protocol.comment(f"  Picking up tip from {tip}")
                p1000.pick_up_tip(tip)
                tips_used[tip_name] += 1

                # Process all transfers from this source well with the same tip
                source = reagent_plate[source_well]

                for transfer_idx, (dest_well, volume) in enumerate(transfers):
                    dest = dest_plate[dest_well]

                    protocol.comment(
                        f"  Transfer {transfer_idx + 1}: {source_well} -> {dest_well}: {volume} µL"
                    )

                    transfer_with_anti_contamination(
                        p1000,
                        volume,
                        source,
                        dest,
                        pipette_name=tip_name,
                        is_first_source=is_first,
                    )

                # Drop tip after all transfers from this source well are complete
                p1000.drop_tip()

        else:
            # No tip reuse - use a new tip for each transfer
            # First source well: dispense at bottom + 1 mm; others: top - 4 mm @ 0.7x
            first_source_well = None
            for i, transfer in enumerate(transfer_array):
                if len(transfer) != 3:
                    protocol.comment(f"WARNING: Invalid transfer format at index {i}: {transfer}")
                    continue

                source_well, dest_well, volume = transfer
                source_well = str(source_well).strip()
                dest_well = str(dest_well).strip()
                volume = float(volume)

                if volume <= 0:
                    protocol.comment(f"WARNING: Skipping zero/negative volume at index {i}")
                    continue

                if first_source_well is None:
                    first_source_well = source_well
                is_first = source_well == first_source_well

                _, tip_name = select_tip_rack(volume)
                if not tip_name:
                    continue

                dispense_desc = "bottom + 1 mm" if is_first else "top - 4 mm @ 0.7x"
                protocol.comment("")
                protocol.comment(
                    f"Transfer {i + 1}: {source_well} -> {dest_well}: {volume} µL ({dispense_desc})"
                )

                # Pick up tip from the provided tip array
                tip = get_next_tip(tip_name)
                protocol.comment(f"  Picking up {tip_name} tip from {tip}")
                p1000.pick_up_tip(tip)
                tips_used[tip_name] += 1

                source = reagent_plate[source_well]
                dest = dest_plate[dest_well]

                transfer_with_anti_contamination(
                    p1000,
                    volume,
                    source,
                    dest,
                    pipette_name=tip_name,
                    is_first_source=is_first,
                )

                # Drop tip after each transfer
                p1000.drop_tip()

        protocol.comment("-" * 40)
        protocol.comment(
            f"Tips used: P50={tips_used['P50']}, P200={tips_used['P200']}, P1000={tips_used['P1000']}"
        )
        protocol.comment(f"Total tips: {sum(tips_used.values())}")
        protocol.comment("-" * 40)

    # =========================================================================
    # PHASE 3: REPLACE LIDS
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("PHASE 3: REPLACING LIDS ON PLATES")
    protocol.comment("=" * 60)

    reagent_lid_replaced = False
    dest_lid_replaced = False

    # Replace lid on reagent plate
    if reagent_lid_removed:
        # Clear slots for lid movement
        del protocol.deck[reagent_plate_slot]
        del protocol.deck[reagent_lid_slot]

        # Load lid from storage location
        stored_reagent_lid = protocol.load_labware(
            REAGENT_PLATE_LABWARE, reagent_lid_slot, "Reagent Lid"
        )

        reagent_lid_replaced = replace_lid(
            stored_reagent_lid,
            reagent_plate_slot,
            "Reagent Plate",
            LID_CONFIG["deep_well"],
        )
    else:
        protocol.comment("Skipping reagent plate - lid was not removed")

    # Replace lid on destination plate
    if dest_lid_removed:
        # Clear slots for lid movement
        del protocol.deck[dest_plate_slot]
        del protocol.deck[dest_lid_slot]

        # Load lid from storage location
        stored_dest_lid = protocol.load_labware(
            DEST_PLATE_LABWARE, dest_lid_slot, "Destination Lid"
        )

        dest_lid_replaced = replace_lid(
            stored_dest_lid,
            dest_plate_slot,
            "Destination Plate",
            LID_CONFIG["flat_plate"],
        )
    else:
        protocol.comment("Skipping destination plate - lid was not removed")

    protocol.comment("-" * 40)
    protocol.comment(
        f"Lid replacement: Reagent={'OK' if reagent_lid_replaced else 'FAIL'}, Dest={'OK' if dest_lid_replaced else 'FAIL'}"
    )
    protocol.comment("-" * 40)

    # =========================================================================
    # FINAL SUMMARY
    # =========================================================================

    protocol.comment("=" * 60)
    protocol.comment("AI SCIENTIST COMPOUND PLATE GENERATION COMPLETE")
    protocol.comment("=" * 60)
    protocol.comment("Results:")
    protocol.comment(
        f"  Reagent Plate: Unlid {'OK' if reagent_lid_removed else 'FAIL'} | Relid {'OK' if reagent_lid_replaced else 'FAIL'}"
    )
    protocol.comment(
        f"  Dest Plate: Unlid {'OK' if dest_lid_removed else 'FAIL'} | Relid {'OK' if dest_lid_replaced else 'FAIL'}"
    )
    protocol.comment(f"  Transfers executed: {len(transfer_array)}")
    protocol.comment("=" * 60)
