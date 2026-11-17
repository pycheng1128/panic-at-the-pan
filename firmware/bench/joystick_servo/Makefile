XC32_CC ?= xc32-gcc
XC32_BIN2HEX ?= xc32-bin2hex
HOST_CC ?= cc
DFP_ROOT ?= $(lastword $(sort $(wildcard $(HOME)/.mchp_packs/Microchip/PIC32MX_DFP/*)))
DEBUG ?= 0
BUILD_DIR := ../../build/joystick_servo$(if $(filter 1,$(DEBUG)),_debug)
IMAGE := $(BUILD_DIR)/joystick_servo_bench.elf
DRIVERS := ../../drivers
TARGET_FLAGS := -mprocessor=32MX170F256B -mdfp="$(DFP_ROOT)"
CPPFLAGS := -I. -I$(DRIVERS)/include -I$(DRIVERS)/reused
CFLAGS := $(TARGET_FLAGS) -std=gnu99 -O1 -g -Wall -Wextra -Werror \
          -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(TARGET_FLAGS) -Wl,--gc-sections,-Map=$(BUILD_DIR)/joystick_servo_bench.map \
           -Wl,--defsym=_min_heap_size=1024,--defsym=_min_stack_size=2048
ifeq ($(DEBUG),1)
CPPFLAGS += -D__DEBUG -D__MPLAB_DEBUGGER_SNAP=1
LDFLAGS += -g -mdebugger -mreserve=data@0x0:0x1fc -mreserve=boot@0x1fc00490:0x1fc00bef \
           -Wl,--defsym=__MPLAB_BUILD=1,--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1
endif
OBJECTS := $(addprefix $(BUILD_DIR)/,main.o Follower.o ClockConfig.o JoystickADC.o \
           SpoonServo.o ScoreTimerDisplay.o StatusDisplaySPI.o FontStuff.o)
LDLIBS := -lm
# Reuse the already tested oscillator/config bits without copying them again.
vpath %.c . ../score_timer $(DRIVERS)/src $(DRIVERS)/reused

.PHONY: all test
all: $(IMAGE)

$(IMAGE): $(OBJECTS)
	$(XC32_CC) $(LDFLAGS) $(OBJECTS) $(LDLIBS) -o "$@"
	$(XC32_BIN2HEX) "$@"

$(BUILD_DIR)/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) $(CFLAGS) -c "$<" -o "$@"

$(BUILD_DIR)/FontStuff.o: CFLAGS += -Wno-error=parentheses

test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g \
	    $(CPPFLAGS) ../../tests/joystick_servo/test_follower.c Follower.c \
	    -lm -o "$(BUILD_DIR)/test_follower"
	"$(BUILD_DIR)/test_follower"

-include $(OBJECTS:.o=.d)
