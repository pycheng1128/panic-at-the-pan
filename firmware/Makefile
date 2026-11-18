# Integrated images and preserved standalone benches. Never flashes hardware.
.DEFAULT_GOAL := all
.PHONY: all pic1 pic2 check test clean game-sm game-sm-test score-timer score-timer-test \
        joystick-servo joystick-servo-test joystick-servo-2 joystick-servo-2-test eink eink-test \
        ingredient-eink ingredient-eink-pic1 ingredient-eink-pic2 ingredient-eink-test
all: pic1 pic2
pic1:
	$(MAKE) -C pic1 all
pic2:
	$(MAKE) -C pic2 all
check: all
	python3 tools/check_reuse.py
test:
	$(MAKE) -C tests/full_game test
	$(MAKE) -C tests/pic1 test
	$(MAKE) -C pic2 test
	$(MAKE) -C bench/game_sm test
game-sm:
	$(MAKE) -C bench/game_sm all
game-sm-test:
	$(MAKE) -C bench/game_sm test
.PHONY: game-buttons game-buttons-test
game-buttons:
	$(MAKE) -C bench/game_buttons all
game-buttons-test:
	$(MAKE) -C bench/game_buttons test
.PHONY: lcd-pic2 lcd-pic2-test
lcd-pic2:
	$(MAKE) -C bench/lcd_pic2 all
lcd-pic2-test:
	$(MAKE) -C bench/lcd_pic2 test
.PHONY: heat-pic2
heat-pic2:
	$(MAKE) -C bench/heat_pic2 all
score-timer:
	$(MAKE) -C bench/score_timer all
score-timer-test:
	$(MAKE) -C bench/score_timer test
joystick-servo:
	$(MAKE) -C bench/joystick_servo all
joystick-servo-test:
	$(MAKE) -C bench/joystick_servo test
joystick-servo-2:
	$(MAKE) -C bench/joystick_servo_2 all
joystick-servo-2-test:
	$(MAKE) -C bench/joystick_servo_2 test
eink:
	$(MAKE) -C bench/eink all
eink-test:
	$(MAKE) -C bench/eink test
ingredient-eink:
	$(MAKE) -C bench/ingredient_eink all
ingredient-eink-pic1:
	$(MAKE) -C bench/ingredient_eink pic1
ingredient-eink-pic2:
	$(MAKE) -C bench/ingredient_eink pic2
ingredient-eink-test:
	$(MAKE) -C bench/ingredient_eink test
clean:
	rm -rf build
