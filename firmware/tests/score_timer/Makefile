# Host test for the MAX7219 score/timer strip driver.
HOST_CC ?= cc
BUILD_DIR ?= ../../build/tests_score_timer
DRIVERS := ../../drivers

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -Wno-parentheses -fsanitize=address,undefined -g \
	    -Ihost -I$(DRIVERS)/include -I$(DRIVERS)/reused \
	    test_score_timer.c $(DRIVERS)/src/ScoreTimerDisplay.c $(DRIVERS)/reused/FontStuff.c \
	    -o "$(BUILD_DIR)/test_score_timer"
	"$(BUILD_DIR)/test_score_timer"
