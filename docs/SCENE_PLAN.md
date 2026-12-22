# Favela — Scene plan

Story scenes come first; the neighborhood is designed to serve them (Owner, 2026-12-23). Each scene gets a sheet here before any layout or modeling work. **Decided** is what the Owner stated. **Proposed** is the director's suggestion. **Open** is not decided, and nobody fills it in silently.

## How scenes share the neighborhood

**Decided (Owner, 2026-12-23):** one shared neighborhood, produced scene by scene.

- A light one-page master map holds the main streets, heights, landmarks, and spots reserved for later scenes. It has no detail and may change as the story grows.
- Production covers only what a scene needs: walkable places get full detail and collision, places visible from the route get facades and rooftops, and places nobody sees are not built.
- Distant places, such as a school, can be separate sets.

## Scene 1 — Walk with father

**Decided**

- The son is about 3 years old, and the player controls him. He follows wherever the father goes.
- The player may look around without straying far from the father, and finds small discoverables along the way.
- The walk winds a little; the short Home→Plaza alley is closed.
- This route is the first and only part of the neighborhood made playable now. Everything else is unreachable but must look convincing from the route.

| Beat | What happens (Owner, 2026-12-23) |
| --- | --- |
| 1. Leaving | Father and son leave home and walk toward the market area. |
| 2. Football | They play football in the empty lot beside the market, with small mini-games. |
| 3. The ball | Near the end the ball hits the market. Whether it hits the window or a shelf does not matter. |
| 4. The shopkeeper | The shopkeeper comes out to the street and talks with the father. The theme is the father's debts to the market and that he has to pay them. The player makes the first choice of the game. |
| 5. Return | When the dialogue and interactions end, father and son go back home. The dinner table scene begins there (Scene 2). |

**What the layout must provide**

- The empty lot directly beside the market, with the market window or open shopfront in reach of the ball.
- Space in front of the market where three people can stand and talk, clearly visible from the lot.
- A route from home to the lot that also works in the other direction.

**Open**

| Question | Why it matters | Proposed |
| --- | --- | --- |
| What is the first choice, and what does it change? | Sets the dialogue, the animation, and a later consequence. | Something a 3-year-old can do, with its effect visible in Scene 2. |
| Whose kick sends the ball into the market? | Decides how responsible the player feels. | The player's own kick; the result is always the same. |
| What are the mini-games? | Sets lot size and Developer B work. | Two or three short ones that teach movement and kicking. |
| Is the return walked, and does it take the same route? | Doubles the use of the route or adds a second one. | Same route, shorter, playable, with a changed mood. |
| Does the player enter the Mercadinho? | Decides whether the interior is part of this scene. | No; the interior is only seen from outside. |
| What are the discoverables, and does any return at a later age? | They need places on the route. | — |
| What happens if the child stops or wanders off? | Sets the father's behavior and the route limits. | — |
| How long should the walk last? | Sets route length together with the child's speed. | — |
| Child height, speed, and camera | Needed before street widths are fixed. Agree with Developer B. | — |

**Developer B dependencies:** father NPC that leads and waits, ball and mini-games, shopkeeper NPC, dialogue and choice system, child-sized player. NPC and dialogue work is not authorized in the Developer B roadmap yet; see [PROJECT_STATUS.md](PROJECT_STATUS.md#current-state).

## Scene 2 — Dinner table at home

**Decided:** it follows directly after father and son return home in Scene 1, and takes place at the dinner table in the Player Home.

**Open:** who sits at the table, what is said, what the player does, and how the choice from Scene 1 shows.

## Later scenes

Not defined yet. Add a sheet per scene with: age, place, what happens, what the player does, playable or cinematic, start and end point, and what it reuses from earlier scenes.
