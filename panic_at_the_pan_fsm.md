# Panic at the Pan — State Machine Design (Draft 2)

ME 218a Team 12 · Karl’s Kitchen CHEF

**November 8, 2026:** Heat-bar output and joystick-following spatula are confirmed. Flip detection, flip animation, and flip-related Game/Score changes are optional (§9). Those optional behaviors remain design-only.

**November 12, 2026:** Welcome continuously scrolls **“Welcome to Panic at the Pan”**. Start triggers one **“YOUR DISH TODAY: chicken fried rice”** scroll, then the full **60 → 0** countdown begins. Ingredients stay locked during both banners. The 30-second Finish gate and 20-second idle rule start when cooking begins. [Timer/score interface summary](firmware/docs/score_timer_state_machines.md).

**Implementation update — November 15, 2026:** all six services and separate PIC1/PIC2 targets are implemented. [Architecture and boundaries](firmware/docs/architecture.md) records the current e-ink, limited S51 and two-controller integration. Formal scoring/heat/stir remain disabled until approved tuning; existing [GameSMBench](firmware/bench/game_sm/README.md) retains its explicit +10 rule. Integrated hardware validation remains pending.

The game runs as six cooperating services on PIC1 using the Events and Services framework; PIC2 owns switches, ultrasonic input, audio and the Finish lamp. Each service is a small state machine. They run “in parallel” by passing events, so a player can heat, add ingredients and stir at the same time without one giant flat FSM.

Values that are just numbers (heat target, elapsed time, stir time, score) are **variables**, not states. States only capture changes in *behavior*.

---

## 1. System overview — who talks to whom

The overview is split into three smaller pictures so each one stays readable: what feeds the machines, how the machines talk to each other, and what each machine drives.

### 1a. Inputs to the state machines

```mermaid
%%{init: {'themeVariables': {'fontSize': '20px'}}}%%
flowchart LR
    SW[5 ingredient switches] -->|SWITCH_FLIPPED n| ING[Ingredient SM]
    SB[Start button] -->|START_PRESSED| GAME[Game SM]
    FB[Finish button] -->|FINISH_PRESSED| GAME
    JOY[Joystick angular-motion checker] -->|STIR_START, STIR_STOP| STIR[Stir SM]
    JOY -.->|latest angle or home target| STIR
    JOY -->|STIR_START, STIR_STOP| PAN[Pan Display SM]
    US[Ultrasonic sensor] -.->|distance, read every sample| HEAT[Heat SM]
    ANY[Any of the inputs above] -->|USER_ACTIVITY| GAME
```

### 1b. Events between the state machines

```mermaid
%%{init: {'themeVariables': {'fontSize': '20px'}}}%%
flowchart TB
    ING[Ingredient SM] -->|INGREDIENT_ADDED n| HEAT[Heat SM]
    ING -->|INGREDIENT_ADDED n| STIR[Stir SM]
    ING -->|INGREDIENT_ADDED n| PAN[Pan Display SM]
    ING -->|INGREDIENT_ADDED n| SCORE[Score SM]
    HEAT -->|HEAT_POINTS c, BURNED| SCORE
    STIR -->|STIR_RESULT n, t| SCORE
    GAME[Game SM] ==>|GAME_START, GAME_END, GAME_RESET| ALL[All other services]
```

### 1c. State machines to outputs

```mermaid
%%{init: {'themeVariables': {'fontSize': '20px'}}}%%
flowchart LR
    GAME[Game SM] --> O1[Welcome banner, countdown, Finish LED, TREAT dispenser]
    SCORE[Score SM] --> O2[Score panel]
    HEAT[Heat SM] --> O3[Sizzle and burnt sound, LED heat bar and burn warning]
    STIR[Stir SM] --> O4[Position-controlled spatula motor]
    PAN[Pan Display SM] --> O5[Pan LED array]
```

Each output device has exactly **one owner**, so no two machines ever fight over the same display, speaker or servo.

---

## 2. Game SM (top level)

Owns the welcome banner, game clock, 20 s idle timer, Start and Finish eligibility. Welcome scrolls continuously; it has no game or idle countdown. Only a new debounced Start press in Welcome can begin a game.

**Boundary policy:** derive elapsed time from the framework clock and the game-start timestamp. While cooking, reaching 60 seconds takes priority over a simultaneous idle timeout and produces a completed game. A Finish press timestamped at or after 30 seconds is valid even if its display tick has not run; an earlier queued press remains invalid. Preserve input timestamps in the main controller's clock domain. Before accepting an idle timeout, recheck the latest activity timestamp; a queued timeout may predate a timer restart. Use wrap-safe time arithmetic and reject stale events after end/reset. See the [implementation contract](firmware/docs/score_timer_state_machines.md).

```mermaid
stateDiagram-v2
    [*] --> Welcome
    Welcome --> Welcome : WELCOME_SCROLL / advance or repeat banner
    Welcome --> DishIntro : START_PRESSED
    DishIntro --> Cooking : dish scroll complete / GAME_START

    state Cooking {
        [*] --> Early
        Early --> Early : GAME_TICK (elapsed under 30 s)
        Early --> Finishable : GAME_TICK (elapsed reaches 30 s)
        Finishable --> Finishable : GAME_TICK (elapsed under 60 s)
    }

    Finishable --> GameOver : GAME_TICK (elapsed reaches 60 s)
    Early --> GameOver : FINISH_PRESSED (press elapsed >= 30 s)
    Finishable --> GameOver : FINISH_PRESSED (press elapsed >= 30 s)
    Cooking --> TimedOut : IDLE_TIMEOUT
    GameOver --> Welcome : RESULT_TIMEOUT
    TimedOut --> Welcome : TIMEOUT_DISPLAY_DONE
```

| State | Entry actions | Events handled inside (no state change) |
|---|---|---|
| **Welcome** | Post `GAME_RESET`; loop “Welcome to Panic at the Pan” across both status strips. Start `WELCOME_SCROLL_TIMER`. Finish LED off; game/idle timers stopped. | Scroll timeout → advance banner and repeat after it exits. Ignore ingredients and Finish. |
| **DishIntro** | Reassert `GAME_RESET`; scroll “YOUR DISH TODAY: chicken fried rice” once using timer 9. Game/idle timers off; ingredients Locked. | Ignore Start/Finish and ingredient input; advance scroll until the text exits. |
| **Cooking** (on entry from DishIntro) | Record cooking start time; select dashboard with score 0 / time 60. Post `GAME_START`; start game and idle timers. | `USER_ACTIVITY` → restart `IDLE_TIMER`; additional Start presses ignored. |
| **Early** (elapsed < 30 s) | Finish LED off. | `GAME_TICK` → recompute elapsed from clock, update countdown/state, restart tick only while cooking. `FINISH_PRESSED` → ignore if the press timestamp is before 30 s elapsed; otherwise complete. |
| **Finishable** (30 ≤ elapsed < 60 s) | Finish LED on (lit button = “you may stop now”). | `GAME_TICK` → recompute elapsed, update countdown/state; restart tick only while cooking. |
| **GameOver** | Stop tick and idle timers. Finish LED off; hold remaining time. Post `GAME_END(completed)` to all. Dispense TREAT. Start `RESULT_TIMER` (e.g. 10 s, must be ≤ 30 s). | — |
| **TimedOut** | Stop tick and idle timers. Finish LED off; hold remaining time. Post `GAME_END(timeout)` to all. **No TREAT.** Start `TIMEOUT_DISPLAY` timer (e.g. 5 s). | — |

Start uses a debounced press edge and must rearm on release. Ignore a held Start across boot, results, reset or peer restart. Presses outside Welcome do not restart the game. Until UART synchronization is ready, Start stays inhibited. After the dish scroll, a game with no ingredients still runs countdown and the 20-second idle rule.

Process reset/start/end in session order and check every event post. `GAME_START` arms Ingredient/Score/Pan; Heat and Stir remain empty/idle until an ingredient arrives. The status display owner selects Welcome, DishIntro or Dashboard mode; score resets cannot overwrite either banner. Scroll handling uses the current phase and due time; queued old events cannot restart a banner.

---

## 3. Ingredient SM

Accept each ingredient once per game, only after GameSM announces `GAME_START`.

```mermaid
stateDiagram-v2
    [*] --> Locked
    Locked --> Ready : GAME_START / clear ingredient mask
    Ready --> Ready : new SWITCH_FLIPPED / INGREDIENT_ADDED
    Ready --> Locked : GAME_END
    Ready --> Locked : GAME_RESET / clear mask
    Locked --> Locked : GAME_RESET / clear mask
```

| State / event | Action |
|---|---|
| Locked at boot, Welcome, DishIntro or results | Ignore switch events; do not queue ingredients for the next game. |
| `GAME_START` in Locked | Clear the mask; accept only new edges from the active session after Start. Enter Ready. |
| New ingredient in Ready | Mark added; post `INGREDIENT_ADDED(n)` to Heat, Stir, Score and PanDisplay. |
| Repeated ingredient in Ready | Ignore; ingredient order does not matter. |
| `GAME_END` / `GAME_RESET` | Lock immediately. Reset also clears the mask. |

An ingredient switch held before Start does not count automatically; require a new post-Start edge. Discard stale queued edges using the session/timestamp contract. IngredientSM reports identity; ScoreSM decides whether it belongs in the recipe.

---

## 4. Heat SM — confirmed

Keep the four existing states. Hand distance controls continuous heat; the LED bar shows heat level. **Remove all flame-servo actions.** Heat owns the heat bar and its burn warning; the warning pattern is TBD and must preserve readable heat feedback.

```mermaid
stateDiagram-v2
    [*] --> PanEmpty
    PanEmpty --> Cooking : INGREDIENT_ADDED / set target, start sampling
    Cooking --> Overheating : HEAT_SAMPLE, heat above burn line
    Overheating --> Cooking : HEAT_SAMPLE, heat back below
    Overheating --> Burning : BURN_TIMEOUT / warning, burnt sound, BURNED
    Burning --> Cooking : INGREDIENT_ADDED / clear warning, new target

    Cooking : HEAT_SAMPLE / update sound and bar, earn points
    Overheating : HEAT_SAMPLE / update sound and bar, earn points
    Burning : HEAT_SAMPLE / update sound and bar, no heat points

    note left of PanEmpty
        GAME_END from any active state:
        stop heat and burn timers,
        clear outputs, return to PanEmpty.
    end note
```

| State | Entry / exit | On `HEAT_SAMPLE` (100 ms) |
|---|---|---|
| **PanEmpty** | Sound and heat bar off; warning cleared. Stop heat/burn timers. | Ignore samples. First ingredient sets target and starts sampling. |
| **Cooking** | Clear any previous burn warning. | Compute heat, update sound/bar, post `HEAT_POINTS(closeness)`, restart sample timer. |
| **Overheating** | Entry: start 3 s burn timer. Exit: cancel it. | Same heat outputs and points as Cooking. |
| **Burning** | Entry: show burn warning, play burnt sound and post `BURNED` once. Exit: clear warning. | Continue heat indication; no heat points. |

- Burn line remains **1.5 × target**. Sustained overheating for 3 s burns the ingredient.
- A burnt ingredient stays burnt until the next ingredient or game end. Lowering heat does not clear it.
- In Cooking/Overheating, a new ingredient updates the target; the next sample rechecks the threshold, as in Draft 1.
- Heat scoring stays continuous: `closeness = max(0, 1 − |heat − target| / target)`. The finite number of bar segments does not change scoring.
- `GAME_RESET` clears timers and outputs and returns to PanEmpty. Burn-warning appearance and threshold hysteresis remain TBD.

---

## 5. Stir SM — confirmed

Keep **Idle**, **NotStirring** and **Stirring**. One motor positions the spatula like a clock hand: joystick X/Y direction commands angle; centering commands a fixed home angle. Angle and target are variables, not separate states.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> NotStirring : INGREDIENT_ADDED / start stir tick
    NotStirring --> Stirring : STIR_START
    Stirring --> NotStirring : STIR_STOP
    NotStirring --> Idle : GAME_END / score last ingredient, stop motor
    Stirring --> Idle : GAME_END / score last ingredient, stop motor

    NotStirring : STIR_TICK / update angle or home target
    Stirring : STIR_TICK / update target and accumulate stir time
    NotStirring : INGREDIENT_ADDED / score previous, start new
    Stirring : INGREDIENT_ADDED / score previous, start new
```

| Event | Actions |
|---|---|
| First `INGREDIENT_ADDED n` | Set current ingredient; zero stir time; initialize motion detection; start 50 ms `STIR_TICK`. |
| `STIR_TICK` during cooking | Update motor target from latest joystick direction or home command. Restart tick. Accumulate time only in Stirring. |
| `STIR_START` | Enter Stirring when qualifying player-directed angular movement begins. |
| `STIR_STOP` | Enter NotStirring when movement stops or the joystick centers. Motor still follows its target. |
| Later `INGREDIENT_ADDED m` | Post previous `STIR_RESULT`; select m and zero its stir time. |
| `GAME_END` while active | Post final `STIR_RESULT` once, stop tick and motor motion, clear motion detection, enter Idle. Ignore later stir/tick events while Idle. |
| `GAME_RESET` | Stop tick/motor, clear ingredient and stir-time records, enter Idle without scoring. |

**Motion detection:** the joystick checker uses changes in commanded angle, not merely deflection. A held joystick commands a stationary angle and must not earn continuous stir time. Treat wraparound (359° → 0°) as a small angle change. Publish the latest angle/home target for Stir and post `STIR_START` / `STIR_STOP` to Stir and Pan Display.

The input-based detector does not prove actual motor motion. Motor selection, position feedback and startup referencing remain TBD. Motor movement must be nonblocking; reaching home does not need a new gameplay state.

**Still TBD:** home angle, center deadband, movement threshold/debounce, maximum speed and wraparound travel policy. Recommended scoring rule: automatic return-home motion earns no stir points; the baseline detector treats centering as `STIR_STOP`. Pan-lift interlocks are optional and not included here.

---

## 6. Score SM

The only service allowed to change the score. The score panel shows a live number during cooking. **Implemented bench milestone:** +10 per new ingredient, with duplicate protection and earned-round tickets. The recipe/heat/burn/stir rules below remain the target design.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Active : GAME_START / score = 0
    Active : on INGREDIENT_ADDED, HEAT_POINTS, BURNED or STIR_RESULT, update score
    Active --> Idle : GAME_RESET
```

| Event | Score change (then refresh score panel) |
|---|---|
| Enter **Idle** / `GAME_RESET` | Internal score = 0; leave the Welcome banner intact. No score-field rendering. |
| `GAME_START` | Enter Active at zero; dashboard shows 0. |
| `INGREDIENT_ADDED n` | + points if n is in today’s recipe, − points if not. |
| `HEAT_POINTS(c)` | + k × c (continuous). |
| `BURNED` | − burn penalty. |
| `STIR_RESULT(n, t)` | + points that shrink as \|t − optimalStir[n]\| grows. |

Score ignores ingredient/heat/burn/stir events while Idle. Only Active publishes score-field changes. Score deliberately ignores `GAME_END`; accepted ingredient credits already queued at End still count. In the target design, a final `STIR_RESULT` arrives just after the game ends and must still count; that input is not implemented yet. The other machines stop sending points once they receive `GAME_END`.

---

## 7. Pan Display SM

Owns the pan LED array and decides what shows when several machines want it.

```mermaid
stateDiagram-v2
    [*] --> Attract
    Attract --> Playing : GAME_START

    state Playing {
        [*] --> PanView
        NewIngredient --> NewIngredient : INGREDIENT_ADDED m
        NewIngredient --> Swirl : ICON_TIMEOUT (player is stirring)
        NewIngredient --> PanView : ICON_TIMEOUT (not stirring)
        PanView --> NewIngredient : INGREDIENT_ADDED m
        PanView --> Swirl : STIR_START
        Swirl --> PanView : STIR_STOP
        Swirl --> NewIngredient : INGREDIENT_ADDED m
    }

    Playing --> GameOverText : GAME_END completed
    Playing --> TimeoutIcon : GAME_END timeout
    GameOverText --> Attract : GAME_RESET
    TimeoutIcon --> Attract : GAME_RESET
```

| State | What the pan array shows |
|---|---|
| **Attract** | Pulsing dish icon to invite play (animation timer). |
| **NewIngredient** | Large icon of the ingredient just added (e.g. chicken drumstick) for ~1.5 s (`ICON_TIMER`). |
| **PanView** | Empty pan after Start; then small icons of everything currently in the pan. |
| **Swirl** | Swirl animation while the joystick is stirring. |
| **GameOverText** | “GAME OVER”. |
| **TimeoutIcon** | Pictorial timeout (e.g. sleeping chef or hourglass). |

New-ingredient icons take priority over the swirl. A swirl that starts during an icon is shown once the icon finishes.

---

## 8. Event dictionary

| Event | Parameter | Posted by | Posted to |
|---|---|---|---|
| `SWITCH_FLIPPED` | switch n | Switch event checker (debounced, edge) | Ingredient |
| `START_PRESSED` | Press timestamp/session (encoding TBD) | Start checker via sensor UART | Game |
| `FINISH_PRESSED` | Press timestamp/session (encoding TBD) | Button event checker | Game |
| `STIR_START` / `STIR_STOP` | — | Joystick angular-motion checker (not simple deflection) | Stir, Pan Display |
| `USER_ACTIVITY` | Detection timestamp/session (encoding TBD) | Input event checkers | Game |
| `INGREDIENT_ADDED` | ingredient n | Ingredient | Heat, Stir, Score, Pan Display |
| `HEAT_POINTS` | closeness c | Heat | Score |
| `BURNED` | — | Heat | Score |
| `STIR_RESULT` | ingredient n, stir time t | Stir | Score |
| `GAME_START` | Accepted game session (encoding TBD) | Game | all other services |
| `GAME_END` | completed / timeout | Game | all other services |
| `GAME_RESET` | — | Game | all services |
| `WELCOME_SCROLL`, `GAME_TICK`, `IDLE_TIMEOUT`, `RESULT_TIMEOUT`, `TIMEOUT_DISPLAY_DONE` | Timer ID in `ES_TIMEOUT` | Framework timers | Game |
| `HEAT_SAMPLE`, `BURN_TIMEOUT` | — | Framework timers | Heat |
| `STIR_TICK` | — | Framework timer | Stir |
| `ICON_TIMEOUT` | — | Framework timer | Pan Display |

---

## 9. Optional changes — outside the confirmed baseline

These three additions are **optional**. They are not included in the active diagrams or event dictionary above.

| Optional addition | Proposed behavior | Decisions still needed |
|---|---|---|
| **Flip detection** | `Armed → Triggered → Armed`; emit one `PAN_FLIPPED` at the trigger, then wait for return before rearming. | Angle threshold vs. handle switch; debounce; return condition and startup state. |
| **Pan Display: flip animation** | During cooking, `PAN_FLIPPED` starts `FlipAnimation`; completion returns to the appropriate cooking display. Game end interrupts it. | Animation, duration, priority vs. ingredient icons/swirl, and repeated-flip handling. |
| **Game / Score: flip handling** | Optionally treat a flip as `USER_ACTIVITY` and optionally award a bonus. | Idle reset and bonus are separate decisions; no flip bonus is currently counted. |

Whether lifting pauses heat scoring or spatula motion is also undecided. No new service is required by this draft; the flip detector's implementation/owner remains TBD.

---

## 10. Assumptions and remaining decisions

1. **Game start:** only a new Start press in Welcome begins the dish intro. Cooking begins after the text exits; switches held or queued from either banner do not add ingredients.
2. **Heat target:** set by the most recently added ingredient.
3. **Burning (confirmed):** a burnt ingredient stays burnt. The burn warning remains and heat scoring stops until the next ingredient is added. The burn penalty is applied once per burn.
4. **Timeout:** any switch, Finish press, joystick stir, or hand entering ultrasonic range counts as activity. A timed-out game gives no TREAT.
5. **Switch reset:** switches are read on *edges* (any change counts as adding), so the next player doesn’t have to flip them back. Momentary levers would avoid the issue entirely.
6. **Pan flip:** the three additions in §9 are optional. Neither a gyroscope nor a specific sensor has been selected.
7. **Hysteresis:** consider returning from Overheating to Cooking only when heat drops a bit below the burn line (e.g. 1.4 × target), so the burn timer doesn’t keep restarting at the boundary.
