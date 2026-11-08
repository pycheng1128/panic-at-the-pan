# Panic at the Pan — State Machine Design (Draft 1)

ME 218a Team 12 · Karl’s Kitchen CHEF

The game runs as six cooperating services on one PIC32 using the Events and Services framework. Each service is a small state machine. They run “in parallel” by passing events, so a player can heat, add ingredients and stir at the same time without one giant flat FSM.

Values that are just numbers (heat target, elapsed time, stir time, score) are **variables**, not states. States only capture changes in *behavior*.

---

## 1. System overview — who talks to whom

The overview is split into three smaller pictures so each one stays readable: what feeds the machines, how the machines talk to each other, and what each machine drives.

### 1a. Inputs to the state machines

```mermaid
%%{init: {'themeVariables': {'fontSize': '20px'}}}%%
flowchart LR
    SW[5 ingredient switches] -->|SWITCH_FLIPPED n| ING[Ingredient SM]
    FB[Finish button] -->|FINISH_PRESSED| GAME[Game SM]
    JOY[Joystick] -->|STIR_START, STIR_STOP| STIR[Stir SM]
    JOY -->|STIR_START, STIR_STOP| PAN[Pan Display SM]
    US[Ultrasonic sensor] -.->|distance, read every sample| HEAT[Heat SM]
    ANY[Any of the inputs above] -->|USER_ACTIVITY| GAME
```

### 1b. Events between the state machines

```mermaid
%%{init: {'themeVariables': {'fontSize': '20px'}}}%%
flowchart TB
    ING[Ingredient SM] -->|INGREDIENT_ADDED n| GAME[Game SM]
    ING -->|INGREDIENT_ADDED n| HEAT[Heat SM]
    ING -->|INGREDIENT_ADDED n| STIR[Stir SM]
    ING -->|INGREDIENT_ADDED n| PAN[Pan Display SM]
    ING -->|INGREDIENT_ADDED n| SCORE[Score SM]
    HEAT -->|HEAT_POINTS c, BURNED| SCORE
    STIR -->|STIR_RESULT n, t| SCORE
    GAME ==>|GAME_END, GAME_RESET| ALL[All other services]
```

### 1c. State machines to outputs

```mermaid
%%{init: {'themeVariables': {'fontSize': '20px'}}}%%
flowchart LR
    GAME[Game SM] --> O1[Timer panel, Finish LED, TREAT dispenser]
    SCORE[Score SM] --> O2[Score panel]
    HEAT[Heat SM] --> O3[Sizzle sound, heat LEDs, fire pop-out servo]
    STIR[Stir SM] --> O4[Spoon servo]
    PAN[Pan Display SM] --> O5[Pan LED array]
```

Each output device has exactly **one owner**, so no two machines ever fight over the same display, speaker or servo.

---

## 2. Game SM (top level)

Owns the game clock, the 20 s idle timer and the Finish button.

```mermaid
stateDiagram-v2
    [*] --> Welcome
    Welcome --> Cooking : INGREDIENT_ADDED

    state Cooking {
        [*] --> Early
        Early --> Early : GAME_TICK (elapsed under 30 s)
        Early --> Finishable : GAME_TICK (elapsed reaches 30 s)
        Finishable --> Finishable : GAME_TICK (elapsed under 60 s)
    }

    Finishable --> GameOver : GAME_TICK (elapsed reaches 60 s)
    Finishable --> GameOver : FINISH_PRESSED
    Cooking --> TimedOut : IDLE_TIMEOUT
    GameOver --> Welcome : RESULT_TIMEOUT
    TimedOut --> Welcome : TIMEOUT_DISPLAY_DONE
```

| State | Entry actions | Events handled inside (no state change) |
|---|---|---|
| **Welcome** | Post `GAME_RESET` to all services. Timer panel shows 0:00. Finish LED off. | — |
| **Cooking** (on entry from Welcome) | elapsed = 0. Start 1 s `GAME_TICK` timer. Start 20 s `IDLE_TIMER`. | `USER_ACTIVITY` → restart `IDLE_TIMER` |
| **Early** (0–30 s) | Finish LED off. | `GAME_TICK` → elapsed++, update timer panel, restart tick. `FINISH_PRESSED` → **ignored** (protects the 30 s minimum). |
| **Finishable** (30–60 s) | Finish LED on (lit button = “you may stop now”). | `GAME_TICK` → elapsed++, update timer panel, restart tick. |
| **GameOver** | Stop tick and idle timers. Post `GAME_END(completed)` to all. Dispense TREAT. Start `RESULT_TIMER` (e.g. 10 s, must be ≤ 30 s). | — |
| **TimedOut** | Stop tick timer. Post `GAME_END(timeout)` to all. **No TREAT.** Start `TIMEOUT_DISPLAY` timer (e.g. 5 s). | — |

---

## 3. Ingredient SM

Turns switch flips into ingredient events. Ingredient order does not matter; each ingredient can be added once per game.

```mermaid
%%{init: {'themeVariables': {'fontSize': '22px'}}}%%
stateDiagram-v2
    state "READY<br/>accepting ingredients" as Ready
    state "LOCKED<br/>ignoring switches" as Locked
    state check <<choice>>

    [*] --> Ready
    Ready --> check : SWITCH_FLIPPED n
    check --> Ready : n is new / post INGREDIENT_ADDED
    check --> Ready : n already added / ignore
    Ready --> Locked : GAME_END
    Locked --> Ready : GAME_RESET
```

This machine has only **two states**:

- **READY** accepts ingredients. It is the state at power-up, in Welcome mode, and during the whole game.
- **LOCKED** ignores every switch. It is the state while the score and GAME OVER (or the timeout) are shown.

The diamond is **not a state**. It is a **choice point**: the machine stops there for zero time to ask one question, “has ingredient n already been added this game?” Either answer leads straight back to READY.

**Walkthrough:**

1. Player flips the chicken switch. Chicken is new, so the machine posts `INGREDIENT_ADDED(chicken)` and stays in READY. (This first ingredient also starts the game.)
2. Player flips the onion switch. Onion is new, so it is posted and the machine stays in READY.
3. Player flips chicken again. Chicken was already added, so nothing happens and the machine stays in READY.
4. Time hits 60 s. Game SM posts `GAME_END`, and the machine moves to LOCKED. Switch flips now do nothing.
5. Score display finishes. Game SM posts `GAME_RESET`. The machine clears its list of added ingredients and returns to READY for the next player.

| From | Event | Guard | Actions | To |
|---|---|---|---|---|
| Ready | `SWITCH_FLIPPED n` | ingredient n **not** added yet | Mark n as added. Post `INGREDIENT_ADDED(n)` to Game, Heat, Stir, Score, Pan Display. | Ready |
| Ready | `SWITCH_FLIPPED n` | ingredient n already added | None (ignore repeat flips). | Ready |
| Ready | `GAME_END` | — | None. | Locked |
| Locked | `SWITCH_FLIPPED n` | — | None (ignored). | Locked |
| Locked | `GAME_RESET` | — | Clear all five “added” flags. | Ready |

The very first `INGREDIENT_ADDED` of a game is also what moves the Game SM from Welcome to Cooking. The Ingredient SM doesn’t need to know that. It treats every ingredient the same way. Whether an ingredient is right or wrong for the recipe is decided by the Score SM, not here.

---

## 4. Heat SM

Reads hand distance on a fast periodic sample and maps it to a continuous heat value. Target heat comes from the most recently added ingredient. Burn line = 1.5 × target.

```mermaid
%%{init: {'themeVariables': {'fontSize': '20px'}}}%%
stateDiagram-v2
    state "PAN EMPTY<br/>no ingredient yet" as PanEmpty
    state "COOKING" as Cooking
    state "OVERHEATING<br/>3 s burn timer running" as Overheating
    state "BURNING<br/>fire popped out" as Burning

    Cooking : on HEAT_SAMPLE, update sound + LEDs, earn points
    Cooking : on INGREDIENT_ADDED, set new target
    Overheating : on HEAT_SAMPLE, update sound + LEDs, earn points
    Overheating : on INGREDIENT_ADDED, set new target
    Burning : on HEAT_SAMPLE, update sound + LEDs, NO points

    [*] --> PanEmpty
    PanEmpty --> Cooking : INGREDIENT_ADDED n / set target, start sampling
    Cooking --> Overheating : HEAT_SAMPLE, heat above burn line
    Overheating --> Cooking : HEAT_SAMPLE, heat back below
    Overheating --> Burning : BURN_TIMEOUT / FIRE POPS OUT
    Burning --> Cooking : INGREDIENT_ADDED m / fire retracts, new target

    note left of PanEmpty
        GAME_END from ANY state
        returns here (fire retracts
        if it is out)
    end note
```

**How to read it:** arrows change state. Lines inside a box are internal events that run an action and stay in the same state. A `HEAT_SAMPLE` only moves the machine when heat crosses the burn line.

| State | Entry / exit | On every `HEAT_SAMPLE` (e.g. every 100 ms) |
|---|---|---|
| **PanEmpty** | Sizzle off, heat LEDs off, fire retracted and window closed. Stop `HEAT_SAMPLE` timer. | — |
| **PanEmpty → Cooking** (first ingredient) | target = target[n]. Start `HEAT_SAMPLE` timer. | — |
| **Cooking** | — | Compute heat from distance. Set sizzle pitch/volume and heat LEDs in proportion to heat. Post `HEAT_POINTS(closeness)` to Score. Restart sample timer. |
| **Overheating** | Entry: start 3 s `BURN_TIMER`. Exit: stop it. | Same outputs as Cooking. |
| **Burning** | Entry: **fire pops out** (servo opens the little window and pushes the printed fire image out, cuckoo-clock style), play burnt sound, post `BURNED` to Score. Exit (next ingredient or `GAME_END`): fire retracts and window closes. | Stays burnt whatever the heat does. Update sizzle and heat LEDs, but **no** heat points. |

**A burnt ingredient stays burnt.** Lowering the heat does not leave Burning. The only way out is adding the next ingredient: `INGREDIENT_ADDED m` retracts the fire, sets target = target[m], and returns to Cooking.

In Cooking and Overheating, `INGREDIENT_ADDED m` sets target = target[m] and stays in the same state. The next sample re-checks the burn line against the new target.

`closeness` should vary continuously, for example `1 − |heat − target| / target` (clamped at 0). That uses the analog nature of the input instead of a simple threshold.

---

## 5. Stir SM

Tracks stir time for the **most recently added ingredient**. When a new ingredient goes in, the previous one’s stir time is locked in and scored. Adding an ingredient without stirring gives it a stir time of 0. The spoon servo mirrors the joystick the whole game.

```mermaid
%%{init: {'themeVariables': {'fontSize': '20px'}}}%%
stateDiagram-v2
    state "IDLE<br/>no game running" as Idle
    state "NOT STIRRING" as NotStirring
    state "STIRRING" as Stirring

    NotStirring : on STIR_TICK, move spoon
    NotStirring : on INGREDIENT_ADDED, score last one and start new
    Stirring : on STIR_TICK, move spoon and add 50 ms
    Stirring : on INGREDIENT_ADDED, score last one and start new

    [*] --> Idle
    Idle --> NotStirring : INGREDIENT_ADDED n
    NotStirring --> Stirring : STIR_START
    Stirring --> NotStirring : STIR_STOP
    NotStirring --> Idle : GAME_END
    Stirring --> Idle : GAME_END
```

**How to read it:** arrows are the only things that change state. The lines written *inside* a state box are **internal events**: the machine runs the action and stays in that same state.

- Only `STIR_START` moves NOT STIRRING → STIRRING, and only `STIR_STOP` moves it back. Both come from the joystick event checker.
- `STIR_TICK` is just a 50 ms clock. It **never** changes state. It keeps the spoon servo following the joystick, and in STIRRING it also adds 50 ms to the stir time.
- `INGREDIENT_ADDED` also never changes state once the game is running. It sends the previous ingredient’s stir time to Score and starts counting from 0 for the new one.

| Event | Actions |
|---|---|
| IDLE → NOT STIRRING (first `INGREDIENT_ADDED n`) | current = n, stirTime = 0. Start 50 ms `STIR_TICK` timer. |
| `STIR_TICK` (both states) | Move spoon servo to match joystick. Restart tick. **In Stirring only:** stirTime += 50 ms. |
| `INGREDIENT_ADDED m` (both states) | Post `STIR_RESULT(current, stirTime)` to Score. current = m, stirTime = 0. |
| `GAME_END` | Post `STIR_RESULT(current, stirTime)` for the last ingredient. Stop tick. |

---

## 6. Score SM

The only code allowed to change the score. The score panel shows a live number for the whole game.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Active : INGREDIENT_ADDED n
    Active : on INGREDIENT_ADDED, HEAT_POINTS, BURNED or STIR_RESULT, update score
    Active --> Idle : GAME_RESET
```

| Event | Score change (then refresh score panel) |
|---|---|
| Enter **Idle** | score = 0, panel shows 0. |
| `INGREDIENT_ADDED n` | + points if n is in today’s recipe, − points if not. |
| `HEAT_POINTS(c)` | + k × c (continuous). |
| `BURNED` | − burn penalty. |
| `STIR_RESULT(n, t)` | + points that shrink as \|t − optimalStir[n]\| grows. |

Score deliberately ignores `GAME_END`. The final `STIR_RESULT` arrives just after the game ends and must still count. The other machines stop sending points once they receive `GAME_END`.

---

## 7. Pan Display SM

Owns the pan LED array and decides what shows when several machines want it.

```mermaid
stateDiagram-v2
    [*] --> Attract
    Attract --> Playing : INGREDIENT_ADDED n

    state Playing {
        [*] --> NewIngredient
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
| **PanView** | Small icons of everything currently in the pan. |
| **Swirl** | Swirl animation while the joystick is stirring. |
| **GameOverText** | “GAME OVER”. |
| **TimeoutIcon** | Pictorial timeout (e.g. sleeping chef or hourglass). |

New-ingredient icons take priority over the swirl. A swirl that starts during an icon is shown once the icon finishes.

---

## 8. Event dictionary

| Event | Parameter | Posted by | Posted to |
|---|---|---|---|
| `SWITCH_FLIPPED` | switch n | Switch event checker (debounced, edge) | Ingredient |
| `FINISH_PRESSED` | — | Button event checker | Game |
| `STIR_START` / `STIR_STOP` | — | Joystick event checker | Stir, Pan Display |
| `USER_ACTIVITY` | — | All input event checkers | Game |
| `INGREDIENT_ADDED` | ingredient n | Ingredient | Game, Heat, Stir, Score, Pan Display |
| `HEAT_POINTS` | closeness c | Heat | Score |
| `BURNED` | — | Heat | Score |
| `STIR_RESULT` | ingredient n, stir time t | Stir | Score |
| `GAME_END` | completed / timeout | Game | all services |
| `GAME_RESET` | — | Game | all services |
| `GAME_TICK`, `IDLE_TIMEOUT`, `RESULT_TIMEOUT`, `TIMEOUT_DISPLAY_DONE` | — | Framework timers | Game |
| `HEAT_SAMPLE`, `BURN_TIMEOUT` | — | Framework timers | Heat |
| `STIR_TICK` | — | Framework timer | Stir |
| `ICON_TIMEOUT` | — | Framework timer | Pan Display |

---

## 9. Assumptions to confirm with the team

1. **Game start:** the first ingredient switch both starts the game and counts as an ingredient.
2. **Heat target:** set by the most recently added ingredient.
3. **Burning (confirmed):** a burnt ingredient stays burnt. The fire stays popped out and heat scoring stops until the next ingredient is added. The burn penalty is applied once per burn.
4. **Timeout:** any switch, Finish press, joystick stir, or hand entering ultrasonic range counts as activity. A timed-out game gives no TREAT.
5. **Switch reset:** switches are read on *edges* (any change counts as adding), so the next player doesn’t have to flip them back. Momentary levers would avoid the issue entirely.
6. **Gyroscope pan flip:** left out, since it hasn’t come up since the slides. It could be added as a FLIP event into the Stir SM.
7. **Hysteresis:** consider returning from Overheating to Cooking only when heat drops a bit below the burn line (e.g. 1.4 × target), so the burn timer doesn’t keep restarting at the boundary.
