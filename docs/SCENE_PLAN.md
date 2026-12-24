# Favela — Scene plan

Story scenes come first; the neighborhood is designed to serve them (Owner, 2026-12-23). Each scene gets a sheet here before any layout or modeling work. **Decided** is what the Owner stated. **Proposed** is the director's suggestion. **Open** is not decided, and nobody fills it in silently.

## How scenes share the neighborhood

**Decided (Owner, 2026-12-23):** one shared neighborhood, produced scene by scene.

- A light one-page master map holds the main streets, heights, landmarks, and spots reserved for later scenes. It has no detail and may change as the story grows.
- The same place may change between ages, like the side street that is under construction at age 3 and finished later (Owner, 2026-12-24).
- Production covers only what a scene needs: walkable places get full detail and collision, places visible from the route get facades and rooftops, and places nobody sees are not built.
- Distant places, such as a school, can be separate sets.

**Approved (Owner, 2026-12-23): the hillside is built in three layers.** Only the directions visible from the route get detail.

| Distance from the route | What it is |
| --- | --- |
| 0–40 m | Real houses. |
| 40–120 m | Simplified houses that touch each other, with no bare ground visible. |
| 120 m and beyond | A simple house texture with forest, rock and haze. |

The look to reach is a dense hillside favela: continuous small irregular roofs, blue water tanks, forest above. The current Stage B1 backdrop is high enough but reads as scattered boxes on bare ground.

## Scene 1 — Walk with father

**Scope now (Owner, 2026-12-23):** only the route from home to the market, the market, and the empty lot. The dialogue and the first choice are deferred.

**Decided**

- The son is about 3 years old, and the player controls him. He follows wherever the father goes.
- The player may look around without straying far from the father, and finds small discoverables along the way.
- The walk winds a little; the short Home→Plaza alley is closed.
- The route is approved (Owner, 2026-12-23): west from home and over the upper terrace, about 74 m. See option A, now revision 10, in [A-SCENE1-ROUTES-01](../verification/A-SCENE1-ROUTES-01/README.md). The wall in front of the home is removed.
- The open ground west of the market is closed with a house, leaving a narrow gated passage as a possible short way back (Owner, 2026-12-23).
- After walking the first grey mockup, the Owner approved tighter lanes with attached houses, houses and low terraces on the lot's uphill side, and gates or walls that close every side opening from wall to wall (2026-12-23).
- After walking the second grey mockup (2026-12-23), the Owner accepted the tight lanes and the real closures. Around the lot, the Owner wants the first house (`S1_F1`) up to three storeys, `S1_F2` and `S1_F3` as one two-storey block, and a smaller lot. **The lot is bare earth, not grass. The Owner marked this as an important detail.**
- Layout revision 4 is approved (Owner, 2026-12-24): the green terraces are removed, and the player may walk on all the open ground between the lot and the houses. No invisible wall stands on open ground; houses, walls, gates, or curbs stop the player.
- After walking the third grey mockup, the Owner approved layout revision 5 (2026-12-24). **Roadworks**, not a gate, close the side street beside the home. At later ages the street is finished and becomes a short way to the market, about 20 m instead of 74 m.
- **The neighborhood must not feel like a closed box** (Owner, 2026-12-24). Three places stay open: the street in front of the home, the upper street, and the ground east of the lot. If the child goes too far there, the father calls ("Oğlum, uzaklaşma") and the child comes back.
- After walking the fourth grey mockup, the Owner approved layout revision 6 (2026-12-24). **The main street has no bulge.** The home stands on a terrace with a retaining wall, a stair down to the street, and a railing that keeps the downhill view.
- **The home front must not look tidy**, because that would damage the favela mood (Owner, 2026-12-24). It is made of pieces built at different times.
- On the lot side the roadworks are closed with striped tape and an orange diamond-shaped roadworks sign, without text, pipes, or earth (Owner, 2026-12-24).
- The Owner is happy with the upper street and wants no change there (2026-12-24).
- After walking the fifth grey mockup, the Owner accepted it and approved layout revision 7 (2026-12-24). **The main street carries two-way traffic and has old, worn sidewalks on both sides.** They are narrow and uneven, as in a real favela: road 5.5 m, home sidewalk about 1.2 m, sidewalk across 0.6 to 1.0 m.
- After walking the sixth grey mockup, the Owner approved layout revision 8 (2026-12-24), which **replaces the two-way road and the slabs**. The main street is 3.3 m wide, for one car, and the home sidewalk is 0.72 m. **The sidewalks are rough concrete, poured piece by piece, with crumbled edges**, never slabs that look like marble, and without drawn crack lines.
- Revision 9 (Owner, 2026-12-24): the start of the lane and the climbing stair above the lot are closed by **iron bars with a locked iron door**, not by a solid sheet or a plain row of bars.
- Revision 10 (Owner, 2026-12-25): the front door of the slanted house `S5B_C02`, beside the second yellow spot, moves out of the narrow wedge beside `S1_E3`. **A house door needs free space in front of it** and is not squeezed into a corner.
- The grey mockup stage is closed (Owner, 2026-12-25). The houses are modeled and textured next; the fine tuning of shading and flicker comes after that.
- The father turns the child back sooner (Owner, 2026-12-24): on the main street the child stays on the sidewalk, and east of the lot he stays between the two houses.
- The route is finished first. Then 2–3 discoverables are added (Owner, 2026-12-23).
- This route is the first and only part of the neighborhood made playable now. Everything else is unreachable but must look convincing from the route.

| Beat | What happens (Owner, 2026-12-23) |
| --- | --- |
| 1. Leaving | Father and son leave home and walk toward the market area. |
| 2. Football | They play football in the empty lot beside the market, with small mini-games. |
| 3. The ball | Near the end the ball hits the market. Whether it hits the window or a shelf does not matter. |
| 4. The shopkeeper | The shopkeeper comes out to the street and talks with the father. The theme is the father's debts to the market and that he has to pay them. The player makes the first choice of the game. |
| 5. Return | When the dialogue and interactions end, father and son go back home. The dinner table scene begins there (Scene 2). |

**View plan (approved by the Owner, 2026-12-23): squeeze, then open**

1. **Downhill glimpse:** a gap between two houses, seen from the front door.
2. **Leaving home:** narrow walls.
3. **Climb:** a short stair or bend with stacked houses above.
4. **The lot:** the big hillside reveal.

Moments 1 and 2 swapped places when the wall in front of the home was removed.

**What the layout must provide**

- The empty lot directly beside the market. The market has a window or an open corner that faces the lot, in reach of the ball. (The earlier plan faced its shopfront to the street.)
- Hillside visible from the lot, mainly to the northeast. The earlier rule of one storey on the uphill side gave way to taller houses in the northwest corner (Owner, 2026-12-24). They hide about 45% of the visible hillside houses on reaching the lot and 21% from its south side. `S1_F4` to `S1_F7` in the northeast stay one storey.
- Short stairs along the route. The earlier route climbed only about 2 m.
- Space in front of the market where three people can stand and talk, clearly visible from the lot.
- A route from home to the lot that also works in the other direction.

**Open now**

| Question | Why it matters | Proposed |
| --- | --- | --- |
| Do `Rua Principal` and the home block (H1–H4) stay fixed? | Decides what the redesign may touch. | Yes, except the terrace in front of the home (revision 6), and the street itself and the houses across from the home (revisions 7 and 8). |
| Child height, speed, and camera | Needed before street widths are fixed. Agree with Developer B. | None yet. Planning uses a 1.0 m camera as an assumption. |

**Open later**

| Question | Why it matters | Proposed |
| --- | --- | --- |
| What is the first choice, and what does it change? (Deferred by the Owner) | Sets the dialogue, the animation, and a later consequence. | Something a 3-year-old can do, with its effect visible in Scene 2. |
| Whose kick sends the ball into the market? | Decides how responsible the player feels. | The player's own kick; the result is always the same. |
| What are the mini-games? | Sets lot size and Developer B work. | Two or three short ones that teach movement and kicking. |
| Is the return walked, and does it take the same route? | Doubles the use of the route or adds a second one. | Same route, shorter, playable, with a changed mood. |
| Does the player enter the Mercadinho? | Decides whether the interior is part of this scene. | No; the interior is only seen from outside. |
| What are the discoverables, and does any return at a later age? | They need places on the route. | — |
| What happens if the child stops? (Wandering off is decided: the father calls him back.) | Sets the father's behavior. | — |
| Does the area the father allows grow with the child's age? | Ties the open places and the finished street to the story. | Yes: home front and lot at 3, upper street around 9, main street around 15. |
| How long should the walk last? | Sets route length together with the child's speed. | — |

**Developer B dependencies:** father NPC that leads and waits, ball and mini-games, shopkeeper NPC, dialogue and choice system, child-sized player. NPC and dialogue work is not authorized in the Developer B roadmap yet; see [PROJECT_STATUS.md](PROJECT_STATUS.md#current-state).

## Scene 2 — Dinner table at home

**Decided:** it follows directly after father and son return home in Scene 1, and takes place at the dinner table in the Player Home.

**Open:** who sits at the table, what is said, what the player does, and how the choice from Scene 1 shows.

## Later scenes

Not defined yet. Add a sheet per scene with: age, place, what happens, what the player does, playable or cinematic, start and end point, and what it reuses from earlier scenes.
