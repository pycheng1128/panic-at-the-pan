#include "BenchIO.h"
#ifdef GAME_BUTTONS_BENCH
#include "GameButtons.h"
#endif
#include "GameSM.h"
#include "IngredientSM.h"
#include "ScoreSM.h"
#include "GameConfig.h"
#include "ES_Framework.h"
#include "terminal.h"
#include "GameBenchConfig.h"
#include <stdio.h>
#include <xc.h>

/* The course clock wraps every 65.536 s. Sample it in every checker and action,
 * not only when a user presses a key. All callbacks are foreground-only.
 */
static uint16_t previous_tick;
static uint32_t milliseconds;
static bool error_posted, supply_settled;
volatile GameSMState_t GameBenchState;

static uint32_t now_ms(void)
{
    uint16_t tick = ES_Timer_GetTime();
    milliseconds += (uint16_t)(tick - previous_tick);
    previous_tick = tick;
    return milliseconds;
}

static bool service_display(void)
{
    /* Allow supply settling at boot; setters only update the pending frame. */
    if (!supply_settled) {
        if (now_ms() < 100u) return true;
        supply_settled = true;
    }
    return ScoreTimerDisplay_Service() != SCORE_TIMER_FAULT;
}

static bool output(GameSMAction_t action, int32_t value)
{
    static const char *const names[] = {
        "WELCOME", "DISH_INTRO", "COOKING_EARLY", "COOKING_FINISHABLE",
        "GAME_OVER", "TIMED_OUT", "FAULT"
    };
    bool ok = true;
    switch (action) {
    case GAME_ACTION_STATE:
        if (value < GAME_WELCOME || value > GAME_FAULT) return false;
        GameBenchState = (GameSMState_t)value;
#ifdef GAME_BUTTONS_BENCH
        if (value == GAME_FAULT) GameButtons_Stop();
#endif
        printf("\r\nState: %s\r\n", names[value]);
        break;
    case GAME_ACTION_WELCOME:
        ok = ScoreTimerDisplay_SetBanner(WELCOME_TEXT, (int16_t)value);
        break;
    case GAME_ACTION_DISH:
        ok = ScoreTimerDisplay_SetBanner(DISH_TEXT, (int16_t)value);
        break;
    case GAME_ACTION_DASHBOARD:
        /* Set all fields before Service can snapshot a new display frame. */
        ok = ScoreTimerDisplay_ShowLabels() && ScoreTimerDisplay_SetScore(0) &&
             ScoreTimerDisplay_SetTimerSeconds((uint32_t)value);
        break;
    case GAME_ACTION_COUNTDOWN:
        ok = ScoreTimerDisplay_SetTimerSeconds((uint32_t)value);
        break;
    case GAME_ACTION_FINISH_LED:
#ifdef GAME_BUTTONS_BENCH
        GameButtons_Lamp(value != 0);
        printf("Finish LED %s\r\n", value ? "ON" : "OFF");
#else
        printf("[STUB] Finish LED %s\r\n", value ? "ON" : "OFF");
#endif
        break;
    case GAME_ACTION_START:
#ifdef GAME_BUTTONS_BENCH
        GameButtons_Boundary();
#endif
        ok = IngredientSM_PostLifecycle(GAME_START, GameSM_InputGeneration()) &&
             ScoreSM_PostLifecycle(GAME_START, GameSM_InputGeneration());
        printf("GAME_START -> IngredientSM / ScoreSM\r\n");
        break;
    case GAME_ACTION_END:
#ifdef GAME_BUTTONS_BENCH
        GameButtons_Boundary();
#endif
        ok = IngredientSM_PostLifecycle(GAME_END, GameSM_InputGeneration());
        printf("GAME_END -> IngredientSM; [STUB] pan: %s\r\n",
               value == GAME_COMPLETED ? "GAME OVER" : "TIMEOUT");
        break;
    case GAME_ACTION_RESET:
#ifdef GAME_BUTTONS_BENCH
        GameButtons_Boundary();
#endif
        ok = IngredientSM_PostLifecycle(GAME_RESET, GameSM_InputGeneration()) &&
             ScoreSM_PostLifecycle(GAME_RESET, GameSM_InputGeneration());
        printf("GAME_RESET -> IngredientSM / ScoreSM\r\n");
        break;
    case GAME_ACTION_TREAT:
        printf("[STUB] Treat request x1 (no servo output)\r\n");
        break;
    default:
        return false;
    }
    Terminal_MoveBuffer2UART();
    return ok && service_display();
}

static bool ingredient_output(IngredientSMAction_t action, uint8_t value)
{
    if (action == INGREDIENT_ACTION_STATE) {
        static const char *const names[] = {"READY", "LOCKED", "FAULT"};
        if (value > INGREDIENT_FAULT) return false;
        printf("Ingredients: %s\r\n", names[value]);
    } else {
        if (value >= INGREDIENT_COUNT) return false;
        switch (action) {
        case INGREDIENT_ACTION_ADDED:
            if (!ScoreSM_PostIngredient(value, GameSM_InputGeneration())) return false;
            printf("[Ingredient %u] ADDED\r\n", (unsigned)value + 1u);
            printf("INGREDIENT_ADDED -> ScoreSM; [STUB] Heat / Stir / Pan\r\n");
            break;
        case INGREDIENT_ACTION_DUPLICATE:
            printf("[Ingredient %u] DUPLICATE - ignored\r\n", (unsigned)value + 1u);
            break;
        case INGREDIENT_ACTION_LOCKED:
            printf("[Ingredient %u] LOCKED - ignored\r\n", (unsigned)value + 1u);
            break;
        case INGREDIENT_ACTION_STALE:
            printf("[Ingredient %u] STALE/EXPIRED - ignored\r\n", (unsigned)value + 1u);
            break;
        default:
            return false;
        }
    }
    Terminal_MoveBuffer2UART();
    return service_display();
}

static bool score_display(int32_t value)
{
    if (!ScoreTimerDisplay_SetScore(value)) return false;
    printf("Score: %ld\r\n", (long)value);
    Terminal_MoveBuffer2UART();
    return service_display();
}

bool GameBenchIO_Init(void)
{
    const GameSMPort_t port = {now_ms, output};
    const IngredientSMPort_t ingredient_port = {
        GameSM_InputGeneration, GameSM_AcceptsGameplayInput, ingredient_output
    };
    const ScoreSMPort_t score_port = {
        GameSM_InputGeneration, GameSM_AcceptsScoreRound, score_display,
        BENCH_INGREDIENT_POINTS
    };
    previous_tick = 0;
    milliseconds = 0;
    error_posted = false;
    supply_settled = false;
#ifdef GAME_BUTTONS_BENCH
    GameButtons_Init(now_ms);
#endif
    return ScoreTimerDisplay_Init(&BenchDisplayConfig) && GameSM_BindPort(&port) &&
           IngredientSM_BindPort(&ingredient_port) && ScoreSM_BindPort(&score_port);
}

static bool post_fault(void)
{
#ifdef GAME_BUTTONS_BENCH
    GameButtons_Stop();
#endif
    if (error_posted) return false;
    error_posted = PostGameSM((ES_Event_t){ES_ERROR, 0});
    return error_posted;
}

bool CheckGameBenchIO(void)
{
    (void)now_ms();
#ifdef GAME_BUTTONS_BENCH
    if (!GameButtons_Service()) return post_fault();
#endif
    Terminal_MoveBuffer2UART();
    if (!service_display() || GameSM_HasFault() || IngredientSM_HasFault() || ScoreSM_HasFault())
        return post_fault();

    /* An overrun means a press might have been lost: fail visibly. Never use
     * the course blocking read unless URXDA says a byte is available.
     */
    if (U1STAbits.OERR) {
        U1STACLR = _U1STA_OERR_MASK;
        return post_fault();
    }
    if (!U1STAbits.URXDA) return false;
    if (U1STAbits.FERR || U1STAbits.PERR) {
        (void)U1RXREG;
        return post_fault();
    }
    uint8_t key = Terminal_ReadByte();
    uint32_t detected = now_ms();
    uint32_t generation = GameSM_InputGeneration();
    ES_EventType_t type;
    switch (key) {
#ifndef GAME_BUTTONS_BENCH
    case 'b': case 'B': type = START_PRESSED; break;
    case 'f': case 'F': type = FINISH_PRESSED; break;
#else
    case 's': case '?': GameButtons_Status(); return false;
#endif
    case 'a': case 'A': type = USER_ACTIVITY; break;
    case '1': case '2': case '3': case '4': case '5':
        type = USER_ACTIVITY;
        break;
    default: return false; /* Newlines and unrelated keys have no game effect. */
    }
    if (!GameSM_PostInput(type, detected, generation)) return post_fault();
    if (key >= '1' && key <= '5' &&
        !IngredientSM_PostSwitch((uint8_t)(key - '1'), detected, generation)) return post_fault();
    printf("[RX] %c\r\n", key); /* Receipt only; GameSM still applies state/time gates. */
    Terminal_MoveBuffer2UART();
    return true;
}
