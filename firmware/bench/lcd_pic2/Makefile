XC32_CC ?= xc32-gcc
XC32_BIN2HEX ?= xc32-bin2hex
DFP_ROOT ?= $(lastword $(sort $(wildcard $(HOME)/.mchp_packs/Microchip/PIC32MX_DFP/*)))
DEBUG ?= 0
BUILD_DIR := ../../build/lcd_pic2$(if $(filter 1,$(DEBUG)),_debug)
TARGET_FLAGS := -mprocessor=32MX170F256B -mdfp="$(DFP_ROOT)"
CPPFLAGS := -DPIC2_LCD_SOFTSPI -DLCD_HEAT_ONLY -I. -I../../../PIC32-LCD/src -I../../pic2
CFLAGS := $(TARGET_FLAGS) -std=gnu99 -O1 -g -Wall -Wextra -Werror -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(TARGET_FLAGS) -Wl,--gc-sections,--defsym=_min_heap_size=0,--defsym=_min_stack_size=2048
ifeq ($(DEBUG),1)
CPPFLAGS += -D__DEBUG -D__MPLAB_DEBUGGER_SNAP=1
LDFLAGS += -g -mdebugger -mreserve=data@0x0:0x1fc -mreserve=boot@0x1fc00490:0x1fc00bef \
           -Wl,--defsym=__MPLAB_BUILD=1,--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1
endif
NAMES := main LcdSoftSPI st7789 heat_lcd McpInputs ClockConfig
OBJECTS := $(addprefix $(BUILD_DIR)/,$(addsuffix .o,$(NAMES)))
vpath %.c . ../../../PIC32-LCD/src ../../pic2 ../score_timer
.PHONY: all
all: $(BUILD_DIR)/lcd_pic2.elf
$(BUILD_DIR)/lcd_pic2.elf: $(OBJECTS)
	$(XC32_CC) $(LDFLAGS) $(OBJECTS) -o "$@"
	$(XC32_BIN2HEX) "$@"
$(BUILD_DIR)/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) $(CFLAGS) -c "$<" -o "$@"
-include $(OBJECTS:.o=.d)

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	c++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -g -x c++ \
	    -I../../tests/lcd_pic2/host -I. -I../../../PIC32-LCD/src \
	    LcdSoftSPI.c ../../tests/lcd_pic2/test_transport.cpp -o "$(BUILD_DIR)/test_transport"
	"$(BUILD_DIR)/test_transport"
