# Host tests for GameSM, IngredientSM, ScoreSM and BenchIO (plain GAME_SM_BENCH build).
HOST_CC ?= cc
BUILD_DIR ?= ../../build/tests_game_sm
BENCH := ../../bench/game_sm
SRC := ../../services/src
CPPFLAGS := -DGAME_SM_BENCH -Ihost -I$(BENCH) -I../../config -I../../services/include \
            -I../../drivers/include -I../../drivers/reused -I../../app/include \
            -I../../vendor/es_framework/FrameworkHeaders
CFLAGS := -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_game_sm.c $(SRC)/GameSM.c -o "$(BUILD_DIR)/test_game_sm"
	"$(BUILD_DIR)/test_game_sm"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_bench_io.c $(BENCH)/BenchIO.c -o "$(BUILD_DIR)/test_bench_io"
	"$(BUILD_DIR)/test_bench_io"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_ingredient_sm.c $(SRC)/IngredientSM.c -o "$(BUILD_DIR)/test_ingredient_sm"
	"$(BUILD_DIR)/test_ingredient_sm"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_score_sm.c $(SRC)/ScoreSM.c -o "$(BUILD_DIR)/test_score_sm"
	"$(BUILD_DIR)/test_score_sm"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_game_ingredient.c $(BENCH)/BenchIO.c \
	    $(SRC)/GameSM.c $(SRC)/IngredientSM.c $(SRC)/ScoreSM.c -o "$(BUILD_DIR)/test_game_ingredient"
	"$(BUILD_DIR)/test_game_ingredient"
