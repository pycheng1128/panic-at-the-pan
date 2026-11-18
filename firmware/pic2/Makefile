XC32_CC ?= xc32-gcc
XC32_BIN2HEX ?= xc32-bin2hex
DFP_ROOT ?= $(lastword $(sort $(wildcard $(HOME)/.mchp_packs/Microchip/PIC32MX_DFP/*)))
DEBUG ?= 0
BUILD_DIR ?= ../build/pic2$(if $(filter 1,$(DEBUG)),_debug)
CC_HOST ?= cc
HOST_CFLAGS ?= -std=c99 -Wall -Wextra -Werror -pedantic
SANITIZE ?=
HOST_CFLAGS += $(SANITIZE)
FLAGS := -mprocessor=32MX170F256B -mdfp="$(DFP_ROOT)" -std=gnu99 -O2 -g -Wall -Wextra -Werror -ffunction-sections -fdata-sections
INCLUDES := -I. -I../link -I../../PIC32-Current-Code/src
ifeq ($(DEBUG),1)
FLAGS += -D__DEBUG -D__MPLAB_DEBUGGER_SNAP=1
LDFLAGS += -g -mdebugger -mreserve=data@0x0:0x1fc -mreserve=boot@0x1fc00490:0x1fc00bef \
           -Wl,--defsym=__MPLAB_BUILD=1,--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1
endif
SOURCES := main.c Audio.c Inputs.c Range.c McpInputs.c ../link/PeerLink.c ../link/PeerUart.c ../../PIC32-Current-Code/src/DeviceConfig.c
.PHONY: all test clean
all: $(BUILD_DIR)/panic_pic2.hex
$(BUILD_DIR)/panic_pic2.hex: $(SOURCES) $(wildcard *.h ../link/*.h)
	@mkdir -p "$(BUILD_DIR)"
	$(XC32_CC) $(FLAGS) $(INCLUDES) $(SOURCES) $(LDFLAGS) -Wl,--gc-sections,-Map=$(BUILD_DIR)/panic_pic2.map,--defsym=_min_heap_size=0,--defsym=_min_stack_size=2048 -o $(BUILD_DIR)/panic_pic2.elf
	$(XC32_BIN2HEX) $(BUILD_DIR)/panic_pic2.elf

test:
	@mkdir -p "$(BUILD_DIR)"
	$(CC_HOST) $(HOST_CFLAGS) -I../link ../link/PeerLink.c ../tests/link/test_link.c -o $(BUILD_DIR)/test_link
	$(BUILD_DIR)/test_link
	$(CC_HOST) $(HOST_CFLAGS) -I. -I../link -I../bench/game_buttons Inputs.c Range.c ../link/PeerLink.c ../bench/game_buttons/ButtonSensor.c ../tests/pic2/test_pic2.c -o $(BUILD_DIR)/test_pic2
	$(BUILD_DIR)/test_pic2
clean:
	rm -rf "$(BUILD_DIR)"
