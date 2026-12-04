# A-TEMP-CAMERA-01B regression thresholds (Sandbox_Gameplay_CameraR1, production HybridCameraV2)

Telemetry: phase2/telemetry/telemetry_P2.csv; pre-fix baseline: telemetry/telemetry_A.csv

**2 FAIL**, 45 checks

| Check | Result | Measured |
|---|---|---|
| open_ground W walk: min Distance >= 0.95 x DesiredDistance | PASS | min ratio 1,0000 over 181 frames |
| open_ground W walk: abs(ExtraPitch) < 1 deg | PASS | max 0,0000 deg |
| open_ground, W_walk: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 1,000 m, occluded 0/181, hidden 0/181 |
| open_ground, W_run: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 1,000 m, occluded 0/121, hidden 0/121 |
| open_ground, W_yawSweep: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 1,000 m, occluded 0/151, hidden 0/151 |
| confined_corner_pocket, W_walk: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,971 m, occluded 0/109, hidden 0/109 |
| confined_corner_pocket, W_run: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,972 m, occluded 0/73, hidden 0/73 |
| confined_corner_pocket, W_yawSweep: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 1,000 m, occluded 0/91, hidden 0/91 |
| doorway, W_walk: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,212 m, occluded 0/181, hidden 0/181 |
| doorway, W_run: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,282 m, occluded 0/121, hidden 0/121 |
| doorway, W_yawSweep: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,360 m, occluded 0/151, hidden 0/151 |
| outside_corner_wallA, W_walk: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,239 m, occluded 0/181, hidden 0/181 |
| outside_corner_wallA, W_run: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,258 m, occluded 0/121, hidden 0/121 |
| outside_corner_wallA, W_yawSweep: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,477 m, occluded 0/151, hidden 0/151 |
| stairs_up, W_walk: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,207 m, occluded 0/181, hidden 0/181 |
| stairs_up, W_run: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,207 m, occluded 0/121, hidden 0/121 |
| stairs_up, W_yawSweep: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 0,209 m, occluded 0/151, hidden 0/151 |
| stairs_down, W_walk: clearance >= 0.20 m, 0% occlusion, 0% body hidden | PASS | min clearance 1,000 m, occluded 0/157, hidden 0/157 |
| confined_corner_pocket, A_left vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0001 m (pivotToCam at segT 0) |
| confined_corner_pocket, D_right vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0001 m (pivotToCam at segT 0) |
| confined_corner_pocket, idle vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0001 m (pivotToCam at segT 0) |
| confined_corner_pocket, idle_yawSweep vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0003 m (pivotToCam at segT 0.0167) |
| confined_corner_pocket, S_back vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0002 m (pivotToCam at segT 0) |
| doorway, A_left vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0001 m (pivotToCam at segT 0) |
| doorway, D_right vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0001 m (pivotToCam at segT 0) |
| doorway, idle vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| doorway, idle_yawSweep vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0070 m (Distance at segT 0) |
| doorway, S_back vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0012 m (pivotToCam at segT 0) |
| open_ground, A_left vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| open_ground, D_right vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| open_ground, idle vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| open_ground, idle_yawSweep vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0001 m (pivotToCam at segT 0) |
| open_ground, S_back vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| outside_corner_wallA, A_left vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| outside_corner_wallA, D_right vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| outside_corner_wallA, idle vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| outside_corner_wallA, idle_yawSweep vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0083 m (pivotToCam at segT 0) |
| outside_corner_wallA, S_back vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| stairs_down, idle vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| stairs_down, S_back vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0001 m (pivotToCam at segT 0.7167) |
| stairs_up, A_left vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| stairs_up, D_right vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| stairs_up, idle vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | PASS | max delta 0,0000 m |
| stairs_up, idle_yawSweep vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | FAIL | max delta 0,1358 m (pivotToCam at segT 0) |
| stairs_up, S_back vs pre-fix baseline, per frame (Distance, pivot-to-camera, Shoulder) within 0.01 m | FAIL | max delta 0,0107 m (pivotToCam at segT 0) |

Informational: the probe's replayed plain Physics.SphereCast still meets the player capsule in 1929 act frames (FitA). The fixed camera skips these hits through CastNoSelf, so its Distance and ExtraPitch are unaffected.
