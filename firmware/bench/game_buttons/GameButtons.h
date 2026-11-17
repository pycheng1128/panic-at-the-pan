#ifndef GAME_BUTTONS_H
#define GAME_BUTTONS_H
#include <stdbool.h>
#include <stdint.h>
void GameButtons_Init(uint32_t (*clock)(void));
bool GameButtons_Service(void);
void GameButtons_Boundary(void);
void GameButtons_Lamp(bool on);
void GameButtons_Stop(void);
void GameButtons_Status(void);
#endif
