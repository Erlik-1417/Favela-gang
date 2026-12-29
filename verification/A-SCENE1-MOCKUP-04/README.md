# A-SCENE1-MOCKUP-04 — Scene 1 grey mockup, revision 5 layout

## Implementation Brief (Approved by the Owner, 2026-12-24)

- **Task ID:** `A-SCENE1-MOCKUP-04`
- **Developer role:** Developer A. Terminal Claude Code implements, the Claude desktop session directs and reviews, and the Owner judges the result in Play Mode.
- **Branch and workspace:** new worktree `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-04` on new branch `env/a-scene1-mockup-04`, from the `main` commit named in the kickoff prompt. Run `git status --short --branch` and `git lfs pull` first.
- **Unity copy:** `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-04\FavelaURPTest`. Make it from the new worktree's Unity project. You may seed `Library/` from `%LOCALAPPDATA%\Temp\favela-stageb-terrain-01\FavelaURPTest\Library`.
- **Relevant skills:** `favela-unity-pipeline`

### Goal

Build the grey, walkable mockup of the Scene 1 layout, revision 5. Roadworks replace the large gate beside the home, and three places open up where the father calls the child back. The Owner wants to feel whether the neighborhood stops being a closed box. The mockup is disposable and nothing in it becomes a final asset.

### Owner decisions this depends on

1. Scene 1 is the walk of a son about 3 years old and his father, from home to the market and the empty lot beside it. The player controls the son.
2. The Owner walked the third mockup (`A-SCENE1-MOCKUP-03`, revision 4) and likes it overall. Lanes, houses around the lot, and the bare-earth lot stay as they are.
3. A huge gate is the wrong way to close the side street beside the home. **Roadworks close it instead.** At later ages the work is finished and the street is a short way to the market.
4. With everything closed, the player may feel kept in a box. **Some places stay open.** If the child goes there, the father calls something like "Oğlum, uzaklaşma", and the child comes back.
5. The three places are the street in front of the home, the upper street, and the ground east of the lot. The other gates stay.
6. For the short cut, the small house `S1_N1` is removed and the market moves 0.3 m west with the same size.
7. The gated passage beside the market stays for the return of Scene 1.
8. The father's voice, movement, and real dialogue belong to Developer B and are not part of this task. The mockup uses on-screen text.

Plan image, with labels in Turkish: [S1_option_A_r5_proposal.png](../A-SCENE1-ROUTES-01/maps/S1_option_A_r5_proposal.png). The backdrop houses are not in it. Its pictures of the roadworks are sketches.

### Layout data

[data/mockup_layout.json](data/mockup_layout.json) holds every coordinate, and this brief gives the intent. If they disagree, stop and report it. Changed or new buildings carry `changed_in_revision_5: true`.

- **Frame:** Blender metres. +X is east, +Y is north and uphill, +Z is up. Unity position = `(-X, Z, -Y)`.
- **Azimuths** run counter-clockwise from +X in the Blender XY plane.
- **Age 3 state** is the default. **Later state** shows the finished street.

### Starting point: the third mockup

The scripts of `A-SCENE1-MOCKUP-03` already build the scene, the presets, and the tests. They are in:

`C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-03\verification\A-SCENE1-MOCKUP-03\`

Read its report first, then copy the scripts into this task's `scripts/` and adapt them there. Everything the third mockup built stays the same unless this brief changes it, including the filler `S1_Joint_E3_C01`, which the director accepts. The worktrees and Unity copies of all earlier mockups are read-only: do not edit, clean, or delete them. The Owner may have one open, so do not close Unity or copy its `Library/`.

### Task scope

**1. Scene.** Create `Assets/Scene1Mockup/Scene1_Mockup_R4.unity` in the new Unity copy, as a copy of `FavelaCompositionV2IntegratedR10_TerrainB3.unity`. Keep its lighting, sky, fog, and Stage B1 backdrop. All new assets go under `Assets/Scene1Mockup/`.

**2. Removed.** Closures `c`, `f`, and `k` with its post, the house `S1_N1`, and the joints in `joints_to_remove`.

**3. Market.** Move it 0.3 m west with its shopfront, window, and floor. `S1_C4` is trimmed to match, so the two still touch without overlapping.

**4. Roadworks, age 3 state** (`roadworks`)

- A real trench cut into the ground copy, from the street across the terrace into the lane, with vertical earth walls and an earth floor at z 1.25. Where it crosses the terrace curb, the curb stops.
- Orange mesh fence, 1.1 m high, on thin wooden posts, along `fence_home` and `fence_lot`. The mesh is see-through. One plain collider of the same height per run. It must read as a building-site fence, not as a wall.
- Two earth heaps, a stack of three pipes, one pipe in the trench, a plank across it, and the lower three of five concrete steps at the lot end. Simple shapes in flat colors: earth brown, pipe orange-brown, wood, concrete grey. No textures, no machines, no signs.
- The three `lane_side_walls` in brick, 2.2 m high. They exist in both states.

**5. Later state.** The key `K` switches between the two states. In the later state the trench is filled level with the ground, the fences, heaps, pipes, and plank are gone, all five steps exist, and the curb runs on to x 37. The player can walk `short_cut` from the door to the lot. `R` restarts without changing the state. This is only a preview of an older age: the presets, houses, and light do not change.

**6. Terrace curb** (`terrace_curb`). Same height and line as in the third mockup, with a 2.4 m opening in front of the door. The ground runs through the opening with no step above 0.05 m. Fill the strip where the old parapet stood.

**7. The father's call** (`father_call`). One simple component for all three places:

- The child crosses `first_line` going out: a text appears for 2.5 s, large and centered in the lower third, and the walking speed drops to 60% while the child stays beyond that line.
- The child reaches `turn_line`: the next text appears, and the child turns round and walks back by itself at walking speed until it is 1.5 m inside the turn line, for 3 s at most. Then the player has control again.
- **No teleport, no fade, no collider, and no sudden stop.** The camera follows as usual; the script does not turn it.
- The texts of a place take turns. The first-line text of a place appears again only after the child has been back inside for 4 s.
- Same rule for presets 1 and 2, walking and running. The places work in both states; `later_state_extra` replaces the street lines in the later state.
- The Turkish texts are placeholders for the mockup, not final dialogue.

**8. Backdrop.** Six plain houses with `backdrop_only: true` and the street surface `upper_ground` hide the bare hillside ground behind the upper street and east of the lot. They get flat dark window and door cards on the sides that can be seen. They are not walkable.

**9. No invisible walls.** The safety net stays at least 0.5 m outside every real edge and at least 0.5 m beyond every `turn_line`. The exception for the adult preset at the terrace curb stays.

**10. Player presets, keys, and label.** Unchanged, plus `K` on the label: `1` child (default), `2` adult, `3` eye check, `G` passage gate, `K` roadworks open or finished, `R` restart. **The child values are assumptions for the mockups only. They are not agreed with Developer B and set no standard.** Do not edit the existing player or camera scripts. If the call-back cannot work without editing them, stop and report.

**11. Captures.** JPG, 1280 × 720, under 6 MB in total:

- the five `view_moments_added`, with the child camera and from 1.0 m eye height;
- `roadworks from the door` and `roadworks from the lot` again in the later state, from 1.0 m eye height;
- moments 4 and 5 from 1.0 m eye height;
- one image of each call text on screen;
- two top-down images, one per state, with the route, the trench or short cut, and the call lines.

Look at every final capture yourself before reporting.

### Writable paths

- `verification/A-SCENE1-MOCKUP-04/scripts/**`, `data/**` (new files only), and `captures/**`
- This `README.md`: append the report below the brief. Do not change the brief.
- The new Unity copy named above, which stays outside Git

### Protected inputs

Everything else in the repository, including `unity/**`, `blend/**`, `export/**`, `src/**`, `docs/**`, `data/mockup_layout.json`, and the other `verification/` folders. Also the worktrees and Unity copies of the three earlier mockups. Never open the repository's own Unity project for this task. Hash `unity/FavelaURPTest/Assets`, `ProjectSettings`, and `Packages` before and after.

### Non-goals

- No father character, voice, sound, dialogue system, shopkeeper, football, or discoverables
- No textures, plants, signs, cables, machines, interiors, or final architecture
- No Blender work, no new versioned FBX, and no scene inside the repository
- No camera changes, and no layout changes to improve the design. Report problems instead

### Acceptance criteria

| # | Criterion | Check |
| --- | --- | --- |
| 1 | The scene builds and opens in the Unity copy | Batch build exits 0, with 0 compile errors and 0 Console errors in a scripted Play Mode run. Count the known `UnityEditor.Search` startup exception separately |
| 2 | The route still works in both directions | Scripted walk with real controller movement, presets 1 and 2, age 3 state, gate closed: no jump, no reset, never stuck longer than 2 s, 74 m ± 3 m, and no father text |
| 3 | The gated passage still works | Same walk through it with the gate open. With the gate closed, the player cannot pass |
| 4 | The roadworks close the street | Preset 1 and 2, 9 runs into each fence run at −60° to 60°, walking and running: passed 0 times, nobody falls into the trench |
| 5 | The short cut works in the later state | Presets 1 and 2 walk `short_cut` both ways without a jump. Length 20 m ± 2 m. Steps 0.15–0.17 m. Clear width at least 1.0 m everywhere |
| 6 | The open places are open | Preset 1 reaches every point in `reach_points`, starting from the route |
| 7 | The call-back works | Per place, presets 1 and 2, walking and running, 5 runs each at different angles: first text shown, turn line overshot by at most 0.3 m, child back inside within 3 s, control returned, no frame move above the current speed, no teleport |
| 8 | The call-back cannot be beaten | Per place and preset, 60 s of holding a direction outward and random input: never more than 0.5 m past the turn line, never stuck without control for more than 3 s |
| 9 | No invisible wall, no escape | Outward pushes every 1 m around the reachable area in both states: every stop is a real object or the father's call. The safety net stops preset 1 0 times. 180 s of random running per preset and state: 0 escapes, 0 falls |
| 10 | Lanes and closures did not change | Nine `width_stations` within ± 0.10 m of `wall_to_wall_m`, leaving out the leaf of gate `d`. Every closure and lane side wall within 0.05 m of a wall at both ends |
| 11 | No bare hillside ground behind the open places | From 1.0 m eye height at four points of the upper street and three east of the lot, rays from 25° downward to the horizon hit no `BKD_*` object and never nothing. Azimuths 30° to 150° and −60° to 60° |
| 12 | The hillside still shows from the lot | The rays in `hill_view_checks` hit no neighborhood object within 60 m |
| 13 | The repository's Unity project is untouched | Hashes identical before and after. `git status` shows only the writable paths |
| 14 | The roadworks look believable, the neighborhood no longer feels like a box, and the call-back is not annoying | **Owner only, in Play Mode** |

If a check fails because the plan itself is wrong, keep the plan's values, report the failure with numbers, and do not redesign.

### What the director already measured

On the geometry dump of the third mockup, not in Unity: [check_r5.py](../A-SCENE1-ROUTES-01/scripts/check_r5.py), results in [check_r5_output.txt](../A-SCENE1-ROUTES-01/check_r5_output.txt). In both states a flood fill on a 0.1 m grid finds no way out. The short cut measures about 20 m for child and adult. The narrowest spot is 1.16 m, between the market and `BLD_Residential_004`. These results do not replace the checks above.

### Known unknowns

- The ground outside the curb opening falls from z 2.40 to about 2.2 at the turn line, and steeply after that. Report it if the child slides.
- The terrace floor beside the curb was lowered by 2.5 cm in the third mockup so that the child cannot climb the curb. The opening creates two new curb ends. Test climbing there.
- The child camera comes as close as 0.2 m in corners. Record the camera distance during the call-back; do not change the camera.
- The old yard wall in front of `S1_F1` stays. The Owner has not decided about it.
- `S1_G2` touches the roof edge of `S5B_F02`. Report visible flicker.

### Open questions, not for the implementer to settle

- What the father really says, how he moves, and what happens at each age (with Developer B)
- Child height, speed, and camera, including the downhill view at the door
- Whether the return is walked, whether it uses the passage, and what the discoverables are

### Report and stop condition

Append below this brief: the checkpoint fields from `docs/DEVELOPMENT_WORKFLOW.md`, results for criteria 1–13 with commands and numbers, every check that did not run, every object hidden, cut, or added beyond this brief, and a short **Play Mode checklist in Turkish** for the Owner with the exact folder to add in Unity Hub, the scene to open, and the keys.

**Stop there.** Do not commit, push, open a PR, merge, or delete anything. The Unity copy must stay in place until the Owner has walked it.

---

## Implementation Report (2026-12-24)

### Checkpoint

- **Task ID:** `A-SCENE1-MOCKUP-04`
- **Developer role:** Developer A, implementation session (terminal Claude Code)
- **Branch and workspace:** `env/a-scene1-mockup-04` in `C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-mockup-04`, base commit `6d2c709`. Nothing is committed.
- **Modified files:** this `README.md` (report appended). New files only in `scripts/`, `data/`, and `captures/`.
- **Output assets:** `Assets/Scene1Mockup/Scene1_Mockup_R4.unity` in `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-04\FavelaURPTest`, outside Git
- **Visual evidence paths:** `captures/`, 25 JPG, 1280 × 720, 1.8 MB. The implementer looked at every one.
- **Validation results:** criteria 1–13 pass by script, with the notes below. One extra check fails: the child can get onto the curb ends (finding 1).
- **Unperformed checks:** listed below
- **Known limitations:** listed under findings
- **Approval requirements:** the Owner's Play Mode (criterion 14). Commit, push, PR, merge, and any deletion need the Owner's approval.

### Commands

From `scripts/`, in Git Bash:

```sh
sh run_unity.sh build   # exit 0, 0 compile errors
sh run_unity.sh dump    # exit 0
sh all_checks.sh        # flood fill, offline geometry checks, Play Mode parts, captures; about 4 minutes
```

The Play Mode run ends with exit 1 because of the curb check. All its other verdict lines are PASS. Results are in `data/play_*.txt`, `data/geometry_checks.txt`, and `data/net_report.txt`.

### Results

| # | Result | Numbers |
| --- | --- | --- |
| 1 | PASS | Build exit 0, 0 compile errors, 0 Console errors in Play Mode. The known `UnityEditor.Search` startup exception occurred once and is not counted |
| 2 | PASS | Child 74.0 m out and 73.8 m back, adult 74.1 m and 74.0 m. Longest time without progress 0.22 s, no jump, 0 net corrections, 0 father texts |
| 3 | PASS | Through the open passage 45.1–45.9 m, both presets, both ways. The closed gate stops both presets from both sides |
| 4 | PASS | Three fence runs, 27 runs each (9 angles from 3 start points), per preset and speed: passed 0, fell into the trench 0 |
| 5 | PASS | 20.6–21.5 m, both presets, both ways, walking and running, no jump. Risers 0.156–0.163 m. Narrowest place 1.03 m at (31.41, 24.26), between the home's outer stair and lane wall 3 |
| 6 | PASS | The child reaches all 18 points from the route |
| 7 | PASS, see notes 1 and 2 | 180 runs, 0 bad. Furthest past the turn line 0.29 m, back inside after 0.47 s at most, control back after 2.97 s at most, no frame move above the current speed |
| 8 | PASS | 24 runs of 60 s: at most 0.22 m past the turn line, at most 2.97 s without control, 0 net corrections |
| 9 | PASS | 344 and 395 pushes with the child, 314 and 358 with the adult (roadworks, finished): 0 escapes, 0 falls below the reachable floor, 0 net corrections, no stop without a real object or a call. Four random runs of 180 s: the same |
| 10 | PASS | All nine widths within 0.02 m of the plan, the same in both states. Largest gap or overlap at a closure or lane wall end within 0.05 m, except closure `l`: its end reaches 0.09 m into the home's wall at 1.0 m height, as in the plan, and leaves no gap |
| 11 | PASS | 12,584 rays from the upper street and 9,438 from the east: every one hits a neighborhood object |
| 12 | PASS | 21 rays at moment 4 and 42 at moment 5: 0 neighborhood hits within 60 m |
| 13 | PASS | 685 files, hashes identical (`data/unity_hashes_before.txt`, `data/unity_hashes_after.txt`). `git status` shows only this task folder |
| 14 | Not run | Owner only |

**Notes on tests changed after a failure**

1. **Call angles (criterion 7).** In the first run, 24° on the upper street and −60° behind `S1_F7` never reached the turn line. A house wall stood 0.2–0.3 m ahead of the player (`S5B_C04`, `S5B_F02`), confirmed with rays. Those places now use −24, −12, 0, 9, 18 and −40, −20, 0, 30, 60 degrees. `east of the lot` was changed to the same narrower set as the upper street, although 24° had passed there. The passing 24° runs of that place are no longer in the data files.
2. **Early call for a running adult (criterion 7).** In the finished street, the running adult first overshot the east line at x 32.8 by 0.39 m. The call now starts a little before the turn line when the player moves faster than 2.4 m/s and cannot stop within 0.2 m. This differs from the literal "reaches `turn_line`". It never applies to the child.
3. **Lane wall 3 (criterion 9).** The first test counted the player as passed when sliding along the lane beyond the end of the wall. It now counts only a real crossing of the wall's length: 0 passed.
4. **Trench fill (extra check).** Sample points lying exactly on the trench edge gave false failures. The grid was shifted by about 1 cm: 1,474 points, 0 bad.
5. **Lot fence (criterion 4).** This was a real builder bug. The fence stood 0.8 m too low and the adult stepped over it. It is fixed, and the numbers above are from after the fix.

### Checks that did not run

- Manual keyboard and mouse, including the keys `K`, `G`, `R`, and `1`–`3` pressed by hand. Scripts call the same functions.
- A separate test for sliding on the slope outside the curb opening. The child walked to reach points 14 and 15 there and nothing abnormal showed, but nobody measured it standing still.
- Flicker in motion. Only surfaces closer than 4 mm were searched offline.
- Frame rate
- `survey_walk.py` was copied and not run as a check of its own.

### Findings

1. **The child can get onto the two new curb ends.** 4 of 828 runs with roadworks and the same 4 of 1,008 in the finished street, all from the opening at a −20° angle: from (25.2, 14.5) and (26.0, 15.3), walking and running. It is not an escape, because the street is open there. The plan's values are unchanged.
2. **The camera comes very close during the call-back.** Smallest distance for the child: 2.39 m in the street, 0.21 m on the upper street, 0.15 m east of the lot, 0.17 m behind `S1_F7`. For the adult behind `S1_F7`: 0.08 m, average about 0.8 m. All runs are in `data/call_runs.csv`.
3. **Longest time without control is 2.97 s**, close to the 3 s limit. It happens where a wall slows the way back.
4. **In the finished street the player can drop about 3 m** from the home's outer stair, near (30.5, 19.4), into the lane. The player lands on reachable ground.
5. **From the lot the roadworks read weakly.** The capture shows a mesh in a dark gap; the trench and the earth are hardly visible. From the door the trench and heaps show, but the pipe stack is hard to recognize behind the mesh. The father-sized figure fills the left third of that 1.0 m view.
6. **Close surfaces that may flicker:** `S1_Joint_N2_BLD004` with the old dirt ground (0.5 m²), and three contacts under 0.04 m² in each state. No pair between `S1_G2` and `S5B_F02` was found.
7. The curb top is at 2.705 as in the JSON, 5 mm lower than in the third mockup.

### Hidden, cut, or added beyond the brief

- **Hidden:** `ALLEY_Decals_001`–`002` and `BLD_Residential_001`–`004_Decals`, as in earlier mockups. `PROP_Street_Brick_Red` (three loose bricks) shows only in the finished street, because it would float over the trench.
- **Cut:** the ground under the lot steps in both states; pieces of the retaining-wall rails inside `S1_G1`; the parapet down to z 2.402 instead of 2.45, under the cover strip at z 2.435, against flicker.
- **Added:** low cheeks beside the top lot steps; a flat strip at y 26.02–26.20, z 2.42 in front of the first step in the finished street; an earth slope above the three steps in the roadworks state.
- **Kept:** `S1_Joint_mkt_W2`, trimmed to the moved market.
- **Window and door cards** that would sit inside a neighboring house are left out.
- **Behavior:** `K` restarts the player at the door if they stand where the other state has no floor. Beyond the first line, running also drops to 60%.

### Open questions

1. Should the curb ends be changed so that the child cannot get onto them, or is that harmless?
2. The adult is still held on top of the curb when crossing toward the street, as the brief says. The street beyond it is now open. Is the hold still needed?
3. Is the early call for a running adult acceptable, or should the finished street get a first line in front of x 32.8?
4. Should the roadworks be easier to see from the lot?

### Play Mode kontrol listesi (Owner)

1. Unity Hub'da **Add > Add project from disk** ile şu klasörü ekle: `C:\Users\erlik\Desktop\archer\unity-copies\a-scene1-mockup-04\FavelaURPTest`
2. Unity 6000.3.12f1 ile aç. Project penceresinden `Assets/Scene1Mockup/Scene1_Mockup_R4.unity` sahnesini aç ve Play'e bas.
3. Tuşlar: `WASD` yürü, fare ile bak, `Shift` koş, `1` çocuk, `2` yetişkin, `3` göz kontrolü, `G` pazarın yanındaki geçidin kapısı, `K` yol çalışması / bitmiş sokak, `R` baştan başla, `Esc` fareyi bırak.

- [ ] Kapıdan çıkınca sağa sola bak: yol çalışması inandırıcı mı, yoksa oyuncuyu durduran bir duvar gibi mi?
- [ ] Çite yürü ve koş: geçemiyor musun, takılıyor musun?
- [ ] Evin önünde bordürdeki açıklıktan sokağa çık: babanın yazısı okunuyor mu, geri dönüş doğal mı?
- [ ] Aynısını üst sokakta ve boş arsanın doğusunda dene. Kamera duvara çok yaklaşıp rahatsız ediyor mu?
- [ ] Israrla dışarı yürümeyi dene: çağrı sinir bozucu mu?
- [ ] Bordürün açıklıktaki uçlarına çıkmayı dene: çocuk üstüne çıkınca kötü görünüyor mu?
- [ ] Evden pazara ve boş arsaya yürü: mahalle hâlâ kapalı bir kutu gibi mi?
- [ ] Arsadan yol çalışmasına bak: ne olduğu anlaşılıyor mu?
- [ ] `K` ile bitmiş sokağa geç ve kapıdan arsaya kestirmeden yürü. `R` durumu değiştirmemeli.
- [ ] `G` ile kapıyı aç ve pazarın yanındaki geçitten dön.
- [ ] Yürürken titreyen yüzey görürsen yerini not et.

**Stopped here, as the brief says.** No commit, push, PR, merge, or deletion. The Unity copy stays in place.
