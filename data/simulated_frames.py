# Synthetic example patrol. These are text descriptions, not real video frames.
SIMULATED_FRAMES = [
    {"frame_id":"F001","timestamp":"2026-12-29 00:00:00","description":"Blue Ford F150 enters main gate.","objects":["truck"],"entity_id":"vehicle_blue_f150","activity":"entered","location":"main gate","latitude":12.9716,"longitude":77.5946,"altitude_m":32.0},
    {"frame_id":"F002","timestamp":"2026-12-29 00:01:00","description":"A person is standing near the main gate.","objects":["person"],"entity_id":"person_gate_01","activity":"standing","location":"main gate","latitude":12.9717,"longitude":77.5947,"altitude_m":31.5},
    {"frame_id":"F003","timestamp":"2026-12-29 00:03:00","description":"The same tracked person remains near the main gate.","objects":["person"],"entity_id":"person_gate_01","activity":"standing","location":"main gate","latitude":12.9717,"longitude":77.5947,"altitude_m":31.0},
    {"frame_id":"F004","timestamp":"2026-12-29 00:06:00","description":"The same tracked person is still near the main gate.","objects":["person"],"entity_id":"person_gate_01","activity":"standing","location":"main gate","latitude":12.9718,"longitude":77.5948,"altitude_m":30.5},
    {"frame_id":"F005","timestamp":"2026-12-29 00:08:00","description":"Blue Ford F150 exits through the main gate.","objects":["truck"],"entity_id":"vehicle_blue_f150","activity":"exited","location":"main gate","latitude":12.9716,"longitude":77.5946,"altitude_m":8.0},
    {"frame_id":"F006","timestamp":"2026-12-29 12:00:00","description":"Blue Ford F150 entered and spotted at garage.","objects":["truck"],"entity_id":"vehicle_blue_f150","activity":"entered","location":"garage","latitude":12.9721,"longitude":77.5951,"altitude_m":28.0},
    {"frame_id":"F007","timestamp":"2026-12-29 12:05:00","description":"Blue Ford F150 parked near the garage.","objects":["truck"],"entity_id":"vehicle_blue_f150","activity":"parked","location":"garage","latitude":12.9721,"longitude":77.5951,"altitude_m":28.0},
]
