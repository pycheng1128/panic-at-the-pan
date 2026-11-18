# Panic at the Pan — State Machines (Draft 3, as built)

ME 218a Team 12 · Karl's Kitchen CHEF

**November 18, 2026.** This draft describes the firmware we actually flash: the **GameButtonsPIC1** and **GameButtonsPIC2** images. The game rules and numbers live in [final_game_spec.md](final_game_spec.md). This file shows the structure: which state machines exist, what their states are, and which events pass between them.

**The final game uses four state machines, all on PIC1: GameSM, IngredientSM, CookSM and ScoreSM** (§2–§5). PIC2 has none.

`firmware/services/src` also contains HeatSM, StirSM and PanDisplaySM. Those belong to an older six-service build and are not compiled into the final game: CookSM replaced HeatSM and StirSM, and the E-ink pan needs no state machine.

Values that are just numbers (heat target, elapsed time, zone, circle and flip counts, score) are **variables**, not states. States only capture changes in *behaviour*.

---

## 1. System overview

### 1a. Two controllers

PIC1 runs the game: the four state machines plus a few polled modules (§6). PIC2 runs a plain loop: it reads the inputs and drives the LCD, speaker and lamps from PIC1's heartbeat. The two talk over UART2 (PeerLink).

```mermaid
%%{init: {'themeVariables': {'fontSize': '18px'}}}%%
flowchart TB
    subgraph P2 ["PIC2"]
        direction LR
        IN2["Switches, buttons,<br/>flip switch"]
        US["Ultrasonic<br/>sensor"]
        OUT2["LCD, speaker,<br/>lamps"]
    end
    subgraph P1 ["PIC1"]
        direction LR
        ST["Stirrer:<br/>joystick → spoon"]
        SM["4 state<br/>machines"]
        OUT1["LED strips, E-ink,<br/>treat servo"]
    end
    IN2 -->|"input edges"| SM
    US -->|"distance"| SM
    ST -->|"circles"| SM
    SM --> OUT1
    SM -->|"heartbeat"| OUT2
```

- **PIC2 → PIC1:** input edges (ingredient ON, ingredient OFF, Start, Finish, flip) and ultrasonic readings.
- **PIC1 → PIC2 heartbeat:** Start lamp, Finish lamp, LCD mode, zone, heat target, sizzle on/off, burnt flag and a burn counter.

### 1b. Events between the state machines

Gameplay events:

```mermaid
%%{init: {'themeVariables': {'fontSize': '18px'}}}%%
flowchart TB
    IN["Inputs: PIC2 buttons and switches,<br/>joystick, hand distance"]
    IN -->|"START_PRESSED<br/>FINISH_PRESSED<br/>USER_ACTIVITY"| GAME[GameSM]
    IN -->|"SWITCH_FLIPPED"| ING[IngredientSM]
    IN -->|"FLIP_PRESSED"| COOK[CookSM]
    ING -->|"INGREDIENT_ADDED"| COOK
    ING -->|"INGREDIENT_ADDED"| SCORE[ScoreSM]
    COOK -->|"SCORE_DELTA"| SCORE
```

Lifecycle events, which GameSM broadcasts at each game boundary:

```mermaid
%%{init: {'themeVariables': {'fontSize': '18px'}}}%%
flowchart LR
    GAME[GameSM] ==>|"GAME_START<br/>GAME_END<br/>GAME_RESET"| ING[IngredientSM]
    GAME ==>|"GAME_START<br/>GAME_END<br/>GAME_RESET"| COOK[CookSM]
    GAME ==>|"GAME_START<br/>GAME_RESET"| SCORE[ScoreSM]
```

| State machine | ES priority | Owns |
|---|---|---|
| ScoreSM | 0 | The score: the only service allowed to change it |
| CookSM | 1 | Heat, burn, stir and flip points; the LCD and sound state sent to PIC2 |
| IngredientSM | 2 | Which ingredients are in the pan |
| GameSM | 3 | Game lifecycle, game timers, banners, lamps, when the treat may open |

### 1c. Output owners

Each output has **one owner**, so no two machines fight over the same display, speaker or servo.

| Output | Driven by |
|---|---|
| LED strips: banners, dashboard, end message, big score | GameSM (score digits come from ScoreSM) |
| E-ink pan icons | IngredientSM adds icons; GameSM clears them at the big score and on Reset |
| LCD heat bar, sizzle, burnt sound (PIC2) | CookSM, via the heartbeat |
| Start and Finish lamps (PIC2) | GameSM, via the heartbeat |
| Spoon servo | Stirrer module: follows the joystick while cooking, home otherwise |
| Treat servo | Treat module: GameSM's big score opens it if ScoreSM ≥ 50; the Dish intro closes it |

---

## 2. GameSM (top level)

GameSM owns the game clock, the 20 s idle timer, the banners, and when Start and Finish are allowed.

```mermaid
%%{init: {'themeVariables': {'fontSize': '18px'}}}%%
stateDiagram-v2
    [*] --> Welcome
    Welcome --> DishIntro : START_PRESSED
    DishIntro --> Cooking : intro done
    state Cooking {
        [*] --> Early
        Early --> Finishable : 30 s
    }
    Cooking --> TimedOut : IDLE_TIMEOUT
    TimedOut --> Welcome : at once
    Finishable --> GameOver : FINISH_PRESSED
    Cooking --> GameOver : 60 s
    state GameOver {
        [*] --> EndMessage
        EndMessage --> BigScore : message done
    }
    BigScore --> Welcome : 3 s
```

| Transition | Trigger | Action |
|---|---|---|
| Welcome → DishIntro | `START_PRESSED`: a fresh press, with the link ready | — |
| DishIntro → Cooking | The dish text has scrolled off (≈ 7.8 s) | Post `GAME_START` |
| Early → Finishable | `GAME_TICK`, 30 s of cooking | Finish lamp on |
| Finishable → GameOver | `FINISH_PRESSED`, press made ≥ 30 s into cooking | Post `GAME_END(completed)` |
| Cooking → GameOver | `GAME_TICK`, 60 s of cooking | Post `GAME_END(completed)` |
| Cooking → TimedOut → Welcome | `IDLE_TIMEOUT`: 20 s with no activity | Post `GAME_END(idle)`, then go straight to Welcome in the same step. **No treat.** |
| EndMessage → BigScore | The end message has scrolled off | Big score; **treat opens if the score is ≥ 50** |
| BigScore → Welcome | `RESULT_TIMER`, 3 s | — |
| Any state except Welcome → Welcome | `GAME_ABORT`: the link has been lost for 1.2 s (§7) | No treat |

Not drawn: any service fault puts GameSM in **Fault**. PIC1 then prints the reason and resets itself (§7).

| State | Entry actions | Inside the state |
|---|---|---|
| **Welcome** | Post `GAME_RESET` to IngredientSM, ScoreSM and CookSM. E-ink clears. Finish lamp off; Start lamp on once the link is ready. Scroll "Welcome to Panic at the Pan" across both strips, 25 ms per column, repeating. Treat untouched: an open gate stays open. | `WELCOME_SCROLL_TIMER` → next column. Finish, switches and flips are ignored. |
| **DishIntro** | Post `GAME_RESET` again, so a late reset cannot leave a service armed. **Treat closes.** Start lamp off. Scroll "YOUR DISH TODAY: chicken fried rice" once. | Start, Finish and switches are ignored. |
| **Cooking** (entry) | Record the start time. Post `GAME_START`. Dashboard: score 0, time 60. Start `GAME_TICK` (1 s) and `IDLE_TIMER` (20 s). | `USER_ACTIVITY` → restart the idle timer. `GAME_TICK` → recompute the time from the clock and update the countdown. Start presses are ignored. |
| **Early** (< 30 s) | Finish lamp off. | `FINISH_PRESSED` is ignored unless the press itself happened ≥ 30 s into cooking. |
| **Finishable** (30–60 s) | Finish lamp on ("you may stop now"). | — |
| **GameOver / EndMessage** | Stop the game timers. Finish lamp off. The top strip scrolls "TIME'S UP. GAME OVER" (at 60 s, ≈ 4.8 s) or "GAME OVER" (Finish pressed, ≈ 2.6 s) once. The bottom strip holds the final score. Icons stay. | Late score changes from this round still count. |
| **GameOver / BigScore** | Final score in a big font across both strips. E-ink starts clearing. Start `RESULT_TIMER` (3 s). | — |

**Rules:**

- **Time** always comes from the clock and the start timestamp, never from counting ticks. If 60 s and the idle deadline arrive together, 60 s wins and the game counts as completed.
- **Finish** is judged by the press's own timestamp: a press ≥ 30 s into cooking is valid even if the 30 s tick has not run yet.
- **Activity** is:
  - an ingredient switch turned ON or OFF;
  - the flip switch;
  - a joystick move (direction changes ≥ 8°, or the stick leaves or returns to the centre);
  - a hand 3–40 cm away for 3 readings in a row (at most one activity per 0.5 s).

  Start and early Finish presses are **not** activity.
- **Generations:** every lifecycle change bumps a generation number. Inputs and messages carry it, so anything queued before a Start, End or Reset is dropped.
- **Start** only works in Welcome, with the link ready, from a fresh press. A button held across a boundary must be released first.

---

## 3. IngredientSM

IngredientSM accepts each ingredient once per game, and only after `GAME_START`.

```mermaid
%%{init: {'themeVariables': {'fontSize': '18px'}}}%%
stateDiagram-v2
    [*] --> Locked
    Locked --> Ready : GAME_START
    Ready --> Ready : SWITCH_FLIPPED
    Ready --> Locked : GAME_END
    Ready --> Locked : GAME_RESET
```

| Event | Action |
|---|---|
| `GAME_START` | Clear the ingredient mask and go to Ready. |
| `SWITCH_FLIPPED n` in Ready, first time | Mark n as added. Send `INGREDIENT_ADDED n` to ScoreSM and CookSM, and add n's icon to the E-ink. |
| `SWITCH_FLIPPED n`, repeat | Ignored. Order does not matter, and each ingredient counts once. |
| `SWITCH_FLIPPED` while Locked, from an old generation, or after the 60 s or idle deadline | Ignored. |
| `GAME_END` | Lock. |
| `GAME_RESET` | Lock and clear the mask, in either state. |

- **Only ON edges count.** Inputs 0–4 become `SWITCH_FLIPPED`; OFF edges are only activity. A switch already ON when cooking starts must go OFF and then ON to count.
- **IngredientSM only reports which ingredient** was added; ScoreSM decides whether it is right or wrong.

---

## 4. CookSM: heat, burn, stir and flip scoring

- **Tick:** while cooking, CookSM runs a 100 ms `COOK_TICK`.
- **Real elapsed time:** each tick uses the time actually elapsed since the last tick, capped at 0.5 s, so a late tick never changes the points.
- **Score output:** every point change goes to ScoreSM as `SCORE_DELTA`, in thousandths of a point.
- **Playing** groups the three active states: `GAME_END` or `GAME_RESET` from any of them returns to Off.

```mermaid
%%{init: {'themeVariables': {'fontSize': '18px'}}}%%
stateDiagram-v2
    [*] --> Off
    Off --> Playing : GAME_START
    state Playing {
        direction LR
        [*] --> PanEmpty
        PanEmpty --> Cooking : INGREDIENT_ADDED
        Cooking --> Burnt : TOO MUCH 3 s
        Burnt --> Cooking : INGREDIENT_ADDED
    }
    Playing --> Off : GAME_END or GAME_RESET
```

**What each state does on `COOK_TICK` and `FLIP_PRESSED`:**

| State | `COOK_TICK` | `FLIP_PRESSED` |
|---|---|---|
| **Off** | No tick runs | Ignored |
| **PanEmpty** | Circles are taken and dropped | No points |
| **Cooking** | Circle points, zone, heat points, burn timer | Flip points |
| **Burnt** | Circle points, zone; no heat points | Flip points |

**The steps of a `COOK_TICK`:**

| Step | What happens |
|---|---|
| Circles | Take the full circles the Stirrer counted since the last tick. With an ingredient in the pan (burnt or not), score **+1 per circle** up to that ingredient's ideal count and **−1 for each circle beyond** it. |
| Zone | Compare the hand distance with the target. **JUST RIGHT** is within ±4 cm, **TOO MUCH** is closer, **NOT ENOUGH** is farther. No hand, or a reading outside 3–40 cm, counts as NOT ENOUGH. The displayed zone only changes after 2 ticks agree. |
| Heat points | When not burnt: up to **+1 point per second** exactly on target, falling linearly to 0 at 8 cm off. Posted about once per whole point. |
| Burn | Time in TOO MUCH adds up; any other zone resets it. After **3 s** the ingredient burns: **−10** once, and the burn counter goes up by 1 so PIC2 plays the burnt sound. |

**Other events:**

| Event | Action |
|---|---|
| `INGREDIENT_ADDED m` | Settle the previous ingredient up to now and post its leftover heat. Set the target from m. Clear the burn, the flip count, the circle count and the burn timer. Show the new zone at once. From Cooking this stays in Cooking. A repeat of the same ingredient is ignored. |
| `FLIP_PRESSED` | **+2 per flip** up to the ingredient's ideal flip count, then **−2 for each flip beyond** it. |
| `GAME_END` | Score circles not yet taken, post pending heat, stop the tick, go to Off. |
| `GAME_RESET` | Stop the tick and go to Off. Pending heat is dropped. |

**Per-ingredient values** (from `CookSM.h`):

| | Protein | Carb | Vegetables | Spice | Oil |
|---|---|---|---|---|---|
| Heat target | 14 cm | 24 cm | 32 cm | 28 cm | 10 cm |
| Ideal circles | 3 | 5 | 0 | 6 | 0 |
| Ideal flips | 2 | 4 | 1 | 3 | 0 |

**What PIC2 shows for each CookSM state:**

| CookSM state | LCD mode | LCD shows | Sound |
|---|---|---|---|
| Off | ATTRACT | Bar sweeps by itself; "WAITING FOR HEAT INPUTS" | Music |
| PanEmpty | WAITING | Bar follows the hand; "WAITING" | Music |
| Cooking | ZONE | Heat bar, band marks, zone label | Music + sizzle for the zone |
| Burnt | ZONE | "BURNT" | Burnt sound once, then music + sizzle |

---

## 5. ScoreSM

ScoreSM is the only service allowed to change the score. The dashboard shows the score live during cooking.

```mermaid
%%{init: {'themeVariables': {'fontSize': '18px'}}}%%
stateDiagram-v2
    [*] --> Idle
    Idle --> Active : GAME_START
    Active --> Active : INGREDIENT_ADDED, SCORE_DELTA
    Active --> Idle : GAME_RESET
```

| Event | Score change |
|---|---|
| `GAME_START` | Go to Active with score 0; the dashboard shows 0. |
| `INGREDIENT_ADDED n` | **+10** if n is in the recipe (Protein, Carb, Spice, Oil); **−10** for Vegetables. Once per ingredient. |
| `SCORE_DELTA` | Add CookSM's heat, burn, circle and flip changes. |
| After every change | The score never goes below 0; points lost below 0 are not remembered. For example, Vegetables first gives 0, then Protein gives 10. The display shows whole points and only repaints when the whole number changes. |
| `GAME_RESET` | Go to Idle with score 0, without drawing over the Welcome banner. |

ScoreSM deliberately **ignores `GAME_END`**. Changes earned in the round still count during the end sequence, such as the last circles and heat posted at End. Messages from any other round are dropped.

---

## 6. Other modules (not state machines)

The main loop polls these modules on every pass. None of them is an ES service.

- **Stirrer** (joystick → spoon and circles):
  - Samples the joystick ADC every 10 ms.
  - Learns the joystick's rest position at power-up (stick still for 0.3 s). When not cooking, it re-learns after the stick sits still for 3 s at a new spot.
  - **Circles:** outside the centre zone (60 counts), the stick's position falls in one of 8 sectors of 45°.
    - Moving one sector counter-clockwise adds a step; moving one sector clockwise removes one.
    - **±8 steps = one full circle**, in either direction.
    - Returning to the centre drops a partial circle, going back and forth cancels out, and a jump of 2 or more sectors is ignored.
    - CookSM takes the count on every tick.
  - **Activity:** the stick changes direction by ≥ 8°, or leaves or returns to the centre zone.
  - **Spoon:** follows X only while cooking; otherwise it sits at home. The filter chain is:
    1. median of the last 3 readings;
    2. a low-pass filter on X;
    3. the follower (deadband, per-side range, 10 µs per 20 ms slew);
    4. 4 µs output hysteresis.
- **Treat** (MG995 dispenser):
  - Closed at power-up.
  - Opens at the big score if the score is ≥ 50, and stays open.
  - Every Dish intro commands closed.
  - While open it keeps receiving pulses; after a close, the pulses stop 2.5 s later and the gearbox holds the gate.
- **LED strips** (two MAX7219 strips): GameSM picks the screen. The screens are the Welcome banner, the dish banner, the dashboard (score, plus time counting 60 → 0), the end message with the score, and the big score.
- **E-ink pan:**
  - Shows the icons of added ingredients. Ingredients added within 0.5 s of each other share one refresh.
  - Starts clearing at the big score.
  - Also clears on Reset (idle timeout or link loss) and on faults.
- **PIC2:**
  - The LCD and sound follow CookSM (table in §4). Music always plays, and there is no zone-change chime.
  - The Start lamp is on in Welcome once the link is ready; the Finish lamp is on in Finishable.

---

## 7. Link loss and faults

- **Heartbeat:** PIC1 sends a heartbeat and PIC2 sends back inputs and readings.
  - If no frames arrive for 0.6 s, the link is not ready. The Start lamp stays off and Start is ignored until the link is back.
  - Every lifecycle boundary restarts the link session, and PIC2 resyncs within about 0.1–0.2 s.
- **Link drops during a round** (Dish intro, cooking or end sequence):
  - The link gets **1.2 s to resync**, so a momentary glitch keeps the round.
  - If it is still down after 1.2 s, GameButtons posts `GAME_ABORT` → Welcome, with no treat.
- **Any other fault** — a full queue, a timer that will not start, a display error — makes that service return `ES_ERROR`. GameSM goes to Fault and `ES_Run` ends. PIC1 then prints `FATAL: <reason>` and resets itself after 300 ms, back to power-up.

---

## 8. Event dictionary

Most events carry a **ticket** in `EventParam`. The real payload (ingredient, generation, timestamp, millipoints) sits in a slot owned by the receiving service. A repeated or stale ticket is used at most once and is otherwise ignored.

| Event | Payload | Posted by | Posted to |
|---|---|---|---|
| `START_PRESSED`, `FINISH_PRESSED` | press time, generation | GameButtons (PIC2 input edge) | GameSM |
| `USER_ACTIVITY` | detection time, generation | GameButtons (switch ON/OFF, flip, hand); Stirrer (joystick move) | GameSM |
| `SWITCH_FLIPPED` | ingredient n, time, generation | GameButtons (ON edge, inputs 0–4) | IngredientSM |
| `INGREDIENT_ADDED` | ingredient n, round | IngredientSM | ScoreSM, CookSM |
| `FLIP_PRESSED` | round | GameButtons (flip edge, only while GameSM accepts gameplay input) | CookSM |
| `SCORE_DELTA` | millipoints, round | CookSM | ScoreSM |
| `GAME_START` | generation | GameSM | IngredientSM, ScoreSM, CookSM |
| `GAME_END` | generation; completed or idle | GameSM | IngredientSM, CookSM |
| `GAME_RESET` | generation | GameSM | IngredientSM, ScoreSM, CookSM |
| `GAME_ABORT` | generation | GameButtons (link lost for 1.2 s) | GameSM |
| `ES_TIMEOUT`: `GAME_TICK_TIMER` (0) | 1 s countdown step | ES timer | GameSM |
| `ES_TIMEOUT`: `IDLE_TIMER` (1) | 20 s with no activity | ES timer | GameSM |
| `ES_TIMEOUT`: `RESULT_TIMER` (2) | 3 s big score | ES timer | GameSM |
| `ES_TIMEOUT`: `WELCOME_SCROLL_TIMER` (9) | 25 ms scroll step: Welcome, dish intro, end message | ES timer | GameSM |
| `ES_TIMEOUT`: `COOK_TICK_TIMER` (4) | 100 ms cook tick | ES timer | CookSM |

---

## 9. Deferred and open items

- **Deferred** (also listed in the spec):
  - more dishes with different recipes;
  - a required ingredient order;
  - a pictorial recipe hint.
- **Course-spec notes:** the course asks for a displayed timeout condition after 20 s idle, and a "creative" display of elapsed time. Both were chosen as-is for now: straight to Welcome, and a 60 → 0 number.
- **Calibration on the built hardware:** the spoon pulse endpoints (`STIR_PULSE_MIN_US` / `STIR_PULSE_MAX_US`) and the final treat positions.
