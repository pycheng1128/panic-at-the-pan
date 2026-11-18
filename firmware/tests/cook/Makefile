# Host tests for CookSM (heat/burn/stir/flip) and the final-game ScoreSM port.
HOST_CC ?= cc
BUILD_DIR ?= ../../build/cook_tests
CPPFLAGS := -DGAME_SM_BENCH -DGAME_BUTTONS_BENCH -I../game_sm/host -I../../config \
            -I../../services/include -I../../vendor/es_framework/FrameworkHeaders
CFLAGS := -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_cook.c ../../services/src/CookSM.c \
	    -o "$(BUILD_DIR)/test_cook"
	"$(BUILD_DIR)/test_cook"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_score_final.c ../../services/src/ScoreSM.c \
	    ../../services/src/CookSM.c -o "$(BUILD_DIR)/test_score_final"
	"$(BUILD_DIR)/test_score_final"
