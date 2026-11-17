XC32_CC ?= xc32-gcc
XC32_BIN2HEX ?= xc32-bin2hex
HOST_CC ?= cc
DFP_ROOT ?= $(lastword $(sort $(wildcard $(HOME)/.mchp_packs/Microchip/PIC32MX_DFP/*)))
DEBUG ?= 0
BUILD_DIR := ../../build/game_sm$(if $(filter 1,$(DEBUG)),_debug)
IMAGE := $(BUILD_DIR)/game_sm_bench.elf
FRAMEWORK := ../../vendor/es_framework
TARGET_FLAGS := -mprocessor=32MX170F256B -mdfp="$(DFP_ROOT)"
CPPFLAGS := -DGAME_SM_BENCH -I. -I../../config -I../../services/include \
            -I../../drivers/include -I../../drivers/reused -I../../app/include \
            -I$(FRAMEWORK)/FrameworkHeaders
CFLAGS := $(TARGET_FLAGS) -std=gnu99 -O1 -g -Wall -Wextra \
          -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(TARGET_FLAGS) -Wl,--gc-sections,-Map=$(BUILD_DIR)/game_sm_bench.map \
           -Wl,--defsym=_min_heap_size=1024,--defsym=_min_stack_size=2048
ifeq ($(DEBUG),1)
CPPFLAGS += -D__DEBUG -D__MPLAB_DEBUGGER_SNAP=1
LDFLAGS += -g -mdebugger -mreserve=data@0x0:0x1fc -mreserve=boot@0x1fc00490:0x1fc00bef \
           -Wl,--defsym=__MPLAB_BUILD=1,--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1
endif
APP_NAMES := main BenchIO GameSM IngredientSM ScoreSM ScoreTimerDisplay StatusDisplaySPI
FRAMEWORK_NAMES := ES_CheckEvents ES_DeferRecall ES_Framework ES_LookupTables \
                   ES_Port ES_PostList ES_Queue ES_Timers \
                   circular_buffer_no_modulo_threadsafe dbprintf terminal
OBJECTS := $(addprefix $(BUILD_DIR)/,$(addsuffix .o,$(APP_NAMES) FontStuff $(FRAMEWORK_NAMES)))
# ES_Port supplies the oscillator/config words. Do not link ClockConfig.c too.
vpath %.c . ../../services/src ../../drivers/src ../../drivers/reused $(FRAMEWORK)/FrameworkSource

.PHONY: all test
all: $(IMAGE)

$(IMAGE): $(OBJECTS)
	$(XC32_CC) $(LDFLAGS) $(OBJECTS) -o "$@"
	$(XC32_BIN2HEX) "$@"

$(BUILD_DIR)/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) $(CFLAGS) -c "$<" -o "$@"

$(addprefix $(BUILD_DIR)/,$(addsuffix .o,$(APP_NAMES))): CFLAGS += -Werror

test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g \
	    -I../../tests/game_sm/host $(CPPFLAGS) \
	    ../../tests/game_sm/test_game_sm.c ../../services/src/GameSM.c \
	    -o "$(BUILD_DIR)/test_game_sm"
	"$(BUILD_DIR)/test_game_sm"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g \
	    -I../../tests/game_sm/host $(CPPFLAGS) \
	    ../../tests/game_sm/test_bench_io.c BenchIO.c \
	    -o "$(BUILD_DIR)/test_bench_io"
	"$(BUILD_DIR)/test_bench_io"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g \
	    -I../../tests/game_sm/host $(CPPFLAGS) \
	    ../../tests/game_sm/test_ingredient_sm.c ../../services/src/IngredientSM.c \
	    -o "$(BUILD_DIR)/test_ingredient_sm"
	"$(BUILD_DIR)/test_ingredient_sm"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g \
	    -I../../tests/game_sm/host $(CPPFLAGS) \
	    ../../tests/game_sm/test_score_sm.c ../../services/src/ScoreSM.c \
	    -o "$(BUILD_DIR)/test_score_sm"
	"$(BUILD_DIR)/test_score_sm"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g \
	    -I../../tests/game_sm/host $(CPPFLAGS) \
	    ../../tests/game_sm/test_game_ingredient.c BenchIO.c \
	    ../../services/src/GameSM.c ../../services/src/IngredientSM.c ../../services/src/ScoreSM.c \
	    -o "$(BUILD_DIR)/test_game_ingredient"
	"$(BUILD_DIR)/test_game_ingredient"

-include $(OBJECTS:.o=.d)
