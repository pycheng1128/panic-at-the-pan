# Host test for the joystick-to-spoon-servo Follower.
HOST_CC ?= cc
BUILD_DIR ?= ../../build/tests_follower
FOLLOWER := ../../bench/joystick_servo_2

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g \
	    -I$(FOLLOWER) -I../../drivers/include -I../../drivers/reused \
	    test_follower.c $(FOLLOWER)/Follower.c -o "$(BUILD_DIR)/test_follower"
	"$(BUILD_DIR)/test_follower"
