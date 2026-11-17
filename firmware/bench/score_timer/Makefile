XC32_CC ?= xc32-gcc
XC32_BIN2HEX ?= xc32-bin2hex
HOST_CC ?= cc
DFP_ROOT ?= $(lastword $(sort $(wildcard $(HOME)/.mchp_packs/Microchip/PIC32MX_DFP/*)))
BUILD_DIR := ../../build/score_timer
IMAGE := $(BUILD_DIR)/score_timer_bench.elf
DRIVERS := ../../drivers
TARGET_FLAGS := -mprocessor=32MX170F256B -mdfp="$(DFP_ROOT)"
CPPFLAGS := -I. -I$(DRIVERS)/include -I$(DRIVERS)/reused
CFLAGS := $(TARGET_FLAGS) -std=gnu99 -O1 -g -Wall -Wextra -Werror \
          -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(TARGET_FLAGS) -Wl,--gc-sections,-Map=$(BUILD_DIR)/score_timer_bench.map \
           -Wl,--defsym=_min_heap_size=1024,--defsym=_min_stack_size=2048
OBJECTS := $(addprefix $(BUILD_DIR)/,main.o ClockConfig.o ScoreTimerDisplay.o StatusDisplaySPI.o FontStuff.o)
vpath %.c . $(DRIVERS)/src $(DRIVERS)/reused

.PHONY: all test
all: $(IMAGE)

$(IMAGE): $(OBJECTS)
	$(XC32_CC) $(LDFLAGS) $(OBJECTS) -o "$@"
	$(XC32_BIN2HEX) "$@"

$(BUILD_DIR)/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) $(CFLAGS) -c "$<" -o "$@"

# Preserve the copied Lab font file; its existing precedence warning is documented.
$(BUILD_DIR)/FontStuff.o: CFLAGS += -Wno-error=parentheses

test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -Wno-parentheses \
	    -fsanitize=address,undefined -g $(CPPFLAGS) -I../../tests/score_timer/host \
	    ../../tests/score_timer/test_score_timer.c $(DRIVERS)/src/ScoreTimerDisplay.c \
	    $(DRIVERS)/reused/FontStuff.c -o "$(BUILD_DIR)/test_score_timer"
	"$(BUILD_DIR)/test_score_timer"

-include $(OBJECTS:.o=.d)
