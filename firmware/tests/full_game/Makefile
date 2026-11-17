HOST_CC ?= cc
BUILD := ../../build/full_game_tests
CPPFLAGS := -I../game_sm/host -I../../config -I../../services/include -I../../vendor/es_framework/FrameworkHeaders
CFLAGS := -std=c99 -Wall -Wextra -Werror -g -fsanitize=address,undefined
SERVICES := ../../services/src/HeatSM.c ../../services/src/StirSM.c ../../services/src/PanDisplaySM.c ../../services/src/ScoreSM.c ../../config/GameConfig.c
.PHONY: test
test: $(BUILD)/test_subservices
	"$<"
	"$<" unconfigured
	"$<" preserve-burn
$(BUILD)/test_subservices: test_subservices.c $(SERVICES) $(wildcard ../../services/include/*.h) ../../config/GameConfig.h
	@mkdir -p $(BUILD)
	$(HOST_CC) $(CPPFLAGS) $(CFLAGS) test_subservices.c $(SERVICES) -o "$@"
