HOST_CC ?= cc
BUILD_DIR ?= ../../build/tests_actuators
CFLAGS := -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g
CPPFLAGS := -I. -I../../drivers/include -I../../bench/game_buttons
TREAT := test_treat.c fake_actuators.c ../../bench/game_buttons/Treat.c
STIR := test_stirrer.c fake_actuators.c ../../bench/game_buttons/Stirrer.c \
        ../../bench/joystick_servo_2/Follower.c

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) -DTREAT_DRIVE_MS=0u $(TREAT) -o "$(BUILD_DIR)/test_treat"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) -DTREAT_DRIVE_MS=300u $(TREAT) -o "$(BUILD_DIR)/test_treat_drive"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) $(STIR) -o "$(BUILD_DIR)/test_stirrer"
	"$(BUILD_DIR)/test_treat"
	"$(BUILD_DIR)/test_treat_drive"
	"$(BUILD_DIR)/test_stirrer"
