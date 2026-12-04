# A-TEMP-CAMERA-01C real-environment camera checks (FavelaCompositionV2IntegratedR2_CameraR1)

P3 = production HybridCameraV2 (fixed); A0 = pre-fix HybridCameraV2 from 6dd1353, same scene and input. Act phase, 1/60 s, 4 s settle.

**ALL PASS**, 89 checks

| Check | Result | Measured (P3 / pre-fix A0) |
|---|---|---|
| alley_east, W_run: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.756; pitch 0.00 / 4.00 deg; P3 min Distance/Desired 0.912 (start 3.40 m, end 3.70 m of 3.73 m) |
| alley_east, W_walk: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.165; pitch 0.00 / 27.35 deg; P3 min Distance/Desired 1.000 (start 3.40 m, end 3.33 m of 3.33 m) |
| mercadinho_se_corner, W_run: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.756; pitch 0.00 / 5.65 deg; P3 min Distance/Desired 0.912 (start 3.40 m, end 3.75 m of 3.75 m) |
| mercadinho_se_corner, W_walk: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.181; pitch 0.00 / 27.34 deg; P3 min Distance/Desired 1.000 (start 3.40 m, end 3.40 m of 3.40 m) |
| open_street_rua_principal, W_run: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.756; pitch 0.00 / 4.00 deg; P3 min Distance/Desired 0.912 (start 3.40 m, end 3.75 m of 3.75 m) |
| open_street_rua_principal, W_walk: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.182; pitch 0.00 / 27.35 deg; P3 min Distance/Desired 1.000 (start 3.40 m, end 3.40 m of 3.40 m) |
| roof_stair_down, W_walk: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.163; pitch 0.00 / 26.12 deg; P3 min Distance/Desired 1.000 (start 3.40 m, end 3.40 m of 3.40 m) |
| roof_stair_up, W_run: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.412; pitch 0.00 / 11.54 deg; P3 min Distance/Desired 0.912 (start 3.40 m, end 3.75 m of 3.75 m) |
| roof_stair_up, W_walk: no pull-in (Distance >= 0.95 x min(start, Desired)), abs(ExtraPitch) < 1 deg | PASS | pull-in ratio 1.000 / 0.101; pitch 0.00 / 34.39 deg; P3 min Distance/Desired 1.000 (start 3.40 m, end 3.40 m of 3.40 m) |
| alley_east, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.494 m; occluded 0; hidden 0 / 0 of 121; mean D 3.61 / 3.34 m |
| alley_east, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.496 m; occluded 0; hidden 0 / 0 of 181; mean D 3.36 / 2.60 m |
| alley_east, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.221 m; occluded 0; hidden 0 / 0 of 151; mean D 2.24 / 1.89 m |
| doorway_front_inbound, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.242 m; occluded 0; hidden 0 / 0 of 121; mean D 2.33 / 1.88 m |
| doorway_front_inbound, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.256 m; occluded 0; hidden 0 / 0 of 181; mean D 2.56 / 1.21 m |
| doorway_front_inbound, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.270 m; occluded 0; hidden 0 / 0 of 151; mean D 2.52 / 1.92 m |
| doorway_front_outbound, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.227 m; occluded 0; hidden 0 / 0 of 121; mean D 2.63 / 1.39 m |
| doorway_front_outbound, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.207 m; occluded 0; hidden 0 / 0 of 181; mean D 2.64 / 1.06 m |
| doorway_front_outbound, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.348 m; occluded 0; hidden 36 / 39 of 151; mean D 1.55 / 1.35 m |
| interior_ground_room, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.221 m; occluded 0; hidden 0 / 0 of 121; mean D 1.84 / 1.28 m |
| interior_ground_room, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.359 m; occluded 0; hidden 0 / 0 of 181; mean D 2.08 / 1.37 m |
| interior_ground_room, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.359 m; occluded 0; hidden 0 / 0 of 151; mean D 1.99 / 1.42 m |
| interior_stair_down, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.287 m; occluded 0; hidden 18 / 22 of 157; mean D 1.90 / 1.46 m |
| interior_stair_up, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.221 m; occluded 0; hidden 68 / 69 of 97; mean D 0.34 / 0.34 m |
| interior_stair_up, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.205 m; occluded 0; hidden 80 / 106 of 145; mean D 0.74 / 0.33 m |
| interior_stair_up, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.279 m; occluded 0; hidden 90 / 90 of 121; mean D 0.40 / 0.39 m |
| interior_upper_corridor, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.225 m; occluded 0; hidden 50 / 50 of 73; mean D 0.39 / 0.39 m |
| interior_upper_corridor, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.207 m; occluded 0; hidden 49 / 49 of 109; mean D 0.55 / 0.56 m |
| interior_upper_corridor, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.209 m; occluded 0; hidden 22 / 22 of 91; mean D 0.70 / 0.70 m |
| mercadinho_se_corner, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 1.000 m; occluded 0; hidden 0 / 0 of 121; mean D 3.64 / 3.36 m |
| mercadinho_se_corner, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 1.000 m; occluded 0; hidden 0 / 0 of 181; mean D 3.40 / 2.69 m |
| mercadinho_se_corner, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.352 m; occluded 0; hidden 0 / 0 of 151; mean D 2.74 / 2.27 m |
| open_street_rua_principal, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 1.000 m; occluded 0; hidden 0 / 0 of 121; mean D 3.64 / 3.36 m |
| open_street_rua_principal, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 1.000 m; occluded 0; hidden 0 / 0 of 181; mean D 3.40 / 2.69 m |
| open_street_rua_principal, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.783 m; occluded 0; hidden 0 / 0 of 151; mean D 3.40 / 2.62 m |
| roof_stair_down, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.754 m; occluded 0; hidden 0 / 0 of 157; mean D 3.40 / 2.52 m |
| roof_stair_up, W_run: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 1.000 m; occluded 0; hidden 0 / 0 of 121; mean D 3.64 / 2.67 m |
| roof_stair_up, W_walk: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 1.000 m; occluded 0; hidden 0 / 18 of 181; mean D 3.40 / 1.90 m |
| roof_stair_up, W_yawSweep: clearance >= 0.20 m, 0 occluded, body-hidden and mean Distance no worse than pre-fix | PASS | clr 0.729 m; occluded 0; hidden 0 / 15 of 151; mean D 3.40 / 1.86 m |
| alley_east, A_left: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| alley_east, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| alley_east, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| alley_east, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 151 frames |
| alley_east, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| doorway_front_inbound, A_left: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| doorway_front_inbound, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| doorway_front_inbound, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| doorway_front_inbound, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0001 m over 151 frames |
| doorway_front_inbound, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0001 m over 121 frames |
| doorway_front_outbound, A_left: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| doorway_front_outbound, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| doorway_front_outbound, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| doorway_front_outbound, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 151 frames |
| doorway_front_outbound, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| interior_ground_room, A_left: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| interior_ground_room, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| interior_ground_room, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| interior_ground_room, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 151 frames |
| interior_ground_room, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| interior_stair_down, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| interior_stair_down, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0001 m over 151 frames |
| interior_stair_down, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 91 frames |
| interior_stair_up, A_left: differs from pre-fix only through a removed Player self hit, never closer or narrower | PASS | max delta 0.1982 m (Shoulder at segT 0.2667); first divergence segT 0.0667; pre-fix self hit ShA_self=Player at segT 0.0667; P3 worse than pre-fix by at most 0.0000 m |
| interior_stair_up, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 87 frames |
| interior_stair_up, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| interior_stair_up, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 151 frames |
| interior_stair_up, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 97 frames |
| interior_upper_corridor, A_left: differs from pre-fix only through a removed Player self hit, never closer or narrower | PASS | max delta 0.0674 m (Shoulder at segT 0.25); first divergence segT 0.0833; pre-fix self hit ShA_self=Player at segT 0.0667; P3 worse than pre-fix by at most 0.0000 m |
| interior_upper_corridor, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 65 frames |
| interior_upper_corridor, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| interior_upper_corridor, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 151 frames |
| interior_upper_corridor, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 73 frames |
| mercadinho_se_corner, A_left: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| mercadinho_se_corner, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| mercadinho_se_corner, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| mercadinho_se_corner, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0001 m over 151 frames |
| mercadinho_se_corner, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| open_street_rua_principal, A_left: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| open_street_rua_principal, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| open_street_rua_principal, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| open_street_rua_principal, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 151 frames |
| open_street_rua_principal, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| roof_stair_down, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| roof_stair_down, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 151 frames |
| roof_stair_down, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 91 frames |
| roof_stair_up, A_left: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| roof_stair_up, D_right: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 109 frames |
| roof_stair_up, idle: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |
| roof_stair_up, idle_yawSweep: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0001 m over 151 frames |
| roof_stair_up, S_back: per frame within 0.01 m of pre-fix (Distance, pivot-to-camera, Shoulder) | PASS | max delta 0.0000 m over 121 frames |

## Tight geometry (informational; same constraint exists before the fix)

| Segment | min Distance P3 / A0 | min clearance P3 / A0 | body hidden P3 / A0 | nearest blocker (P3 FitA) |
|---|---|---|---|---|
| doorway_front_inbound, S_back | 0.02 / 0.02 m | 0.16 / 0.16 m | 75% / 75% | TERRAIN_Stage1_Concrete_Gray |
| doorway_front_outbound, W_yawSweep | 0.38 / 0.35 m | 0.35 / 0.35 m | 24% / 26% | BLD_Residential_001_Brick_Red |
| interior_ground_room, S_back | 0.18 / 0.18 m | 0.31 / 0.31 m | 86% / 86% | BLD_Residential_001_Rust_Metal |
| interior_stair_down, idle_yawSweep | 0.00 / 0.00 m | 0.29 / 0.29 m | 52% / 52% | BLD_Residential_001_Int_Walls |
| interior_stair_down, S_back | 0.29 / 0.29 m | 0.29 / 0.29 m | 25% / 25% | BLD_Residential_001_Paint_Turquoise |
| interior_stair_down, W_walk | 0.28 / 0.20 m | 0.29 / 0.29 m | 11% / 14% | BLD_Residential_001_Int_Walls |
| interior_stair_up, A_left | 0.12 / 0.12 m | 0.34 / 0.34 m | 100% / 100% | BLD_Residential_001_Concrete_Gray |
| interior_stair_up, D_right | 0.12 / 0.12 m | 0.33 / 0.33 m | 100% / 100% | BLD_Residential_001_Concrete_Gray |
| interior_stair_up, idle | 0.12 / 0.12 m | 0.33 / 0.33 m | 100% / 100% | BLD_Residential_001_Concrete_Gray |
| interior_stair_up, idle_yawSweep | 0.12 / 0.12 m | 0.25 / 0.25 m | 66% / 66% | BLD_Residential_001_Concrete_Gray |
| interior_stair_up, S_back | 0.10 / 0.10 m | 0.12 / 0.12 m | 100% / 100% | BLD_Residential_003_Corrugated_Metal |
| interior_stair_up, W_run | 0.12 / 0.12 m | 0.22 / 0.22 m | 70% / 71% | BLD_Residential_001_Concrete_Gray |
| interior_stair_up, W_walk | 0.08 / 0.08 m | 0.21 / 0.20 m | 55% / 73% | BLD_Residential_001_Concrete_Gray |
| interior_stair_up, W_yawSweep | 0.12 / 0.12 m | 0.28 / 0.28 m | 74% / 74% | BLD_Residential_001_Concrete_Gray |
| interior_upper_corridor, A_left | 0.37 / 0.37 m | 0.33 / 0.33 m | 100% / 100% | BLD_Residential_001_Paint_Turquoise |
| interior_upper_corridor, D_right | 0.37 / 0.37 m | 0.33 / 0.33 m | 100% / 100% | BLD_Residential_001_Paint_Turquoise |
| interior_upper_corridor, idle | 0.37 / 0.37 m | 0.33 / 0.33 m | 100% / 100% | BLD_Residential_001_Paint_Turquoise |
| interior_upper_corridor, idle_yawSweep | 0.37 / 0.37 m | 0.23 / 0.23 m | 32% / 32% | BLD_Residential_001_Paint_Turquoise |
| interior_upper_corridor, S_back | 0.00 / 0.00 m | 0.23 / 0.23 m | 100% / 100% | BLD_Residential_001_Int_Walls |
| interior_upper_corridor, W_run | 0.28 / 0.28 m | 0.22 / 0.22 m | 68% / 68% | BLD_Residential_001_Concrete_Gray |
| interior_upper_corridor, W_walk | 0.11 / 0.14 m | 0.21 / 0.21 m | 45% / 45% | BLD_Residential_001_Concrete_Gray |
| interior_upper_corridor, W_yawSweep | 0.35 / 0.35 m | 0.21 / 0.21 m | 24% / 24% | BLD_Residential_001_Concrete_Gray |
