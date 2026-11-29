# Final game (GameButtonsPIC1 + GameButtonsPIC2) and its host tests. Never flashes hardware.
.DEFAULT_GOAL := all
TESTS := tests/actuators tests/cook tests/eink tests/game_sm tests/heatview tests/joystick_servo_2 \
         tests/pic2 tests/score_timer
.PHONY: all pic1 pic2 test check clean
all:
	$(MAKE) -C bench/game_buttons all
pic1:
	$(MAKE) -C bench/game_buttons pic1
pic2:
	$(MAKE) -C bench/game_buttons pic2
test:
	$(MAKE) -C bench/game_buttons test
	@set -e; for t in $(TESTS); do $(MAKE) -C $$t test; done
check: all test
	python3 tools/check_reuse.py
clean:
	rm -rf build
