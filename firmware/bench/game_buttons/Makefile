XC32_CC ?= xc32-gcc
XC32_BIN2HEX ?= xc32-bin2hex
HOST_CC ?= cc
DFP_ROOT ?= $(lastword $(sort $(wildcard $(HOME)/.mchp_packs/Microchip/PIC32MX_DFP/*)))
DEBUG ?= 0
BUILD_DIR := ../../build/game_buttons$(if $(filter 1,$(DEBUG)),_debug)
IMAGE := $(BUILD_DIR)/game_buttons_pic1.elf
FRAMEWORK := ../../vendor/es_framework
TARGET_FLAGS := -mprocessor=32MX170F256B -mdfp="$(DFP_ROOT)"
CPPFLAGS := -DGAME_SM_BENCH -DGAME_BUTTONS_BENCH -I. -I../game_sm -I../../link -I../../pic2 -I../../config -I../../services/include \
            -I../../pic1 -I../ingredient_eink -I../eink -I../../drivers/include -I../../drivers/reused -I../../app/include \
            -I$(FRAMEWORK)/FrameworkHeaders
CFLAGS := $(TARGET_FLAGS) -std=gnu99 -O1 -g -Wall -Wextra \
          -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(TARGET_FLAGS) -Wl,--gc-sections \
           -Wl,--defsym=_min_heap_size=1024,--defsym=_min_stack_size=2048
ifeq ($(DEBUG),1)
CPPFLAGS += -D__DEBUG -D__MPLAB_DEBUGGER_SNAP=1
LDFLAGS += -g -mdebugger -mreserve=data@0x0:0x1fc -mreserve=boot@0x1fc00490:0x1fc00bef \
           -Wl,--defsym=__MPLAB_BUILD=1,--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1
endif
APP_NAMES := pic1_main ButtonEInk ButtonEInkPort BenchCanvas EInkAsync EInkDisplay GameButtons PeerLink PeerUart BenchIO GameSM IngredientSM ScoreSM ScoreTimerDisplay StatusDisplaySPI \
             CookSM Servo50Hz Treat Stirrer Follower JoystickADC
FRAMEWORK_NAMES := ES_CheckEvents ES_DeferRecall ES_Framework ES_LookupTables \
                   ES_Port ES_PostList ES_Queue ES_Timers \
                   circular_buffer_no_modulo_threadsafe dbprintf terminal
OBJECTS := $(addprefix $(BUILD_DIR)/,$(addsuffix .o,$(APP_NAMES) FontStuff $(FRAMEWORK_NAMES)))
# ES_Port supplies the oscillator/config words. Do not link ClockConfig.c too.
vpath %.c . ../ingredient_eink ../../pic1 ../game_sm ../score_timer ../../link ../../pic2 ../../services/src ../../drivers/src ../../drivers/reused \
          ../joystick_servo_2 ../lcd_pic2 ../../../PIC32-LCD/src $(FRAMEWORK)/FrameworkSource

.PHONY: all pic1 pic2 test
all: pic1 pic2
pic1: $(IMAGE)
pic2: $(BUILD_DIR)/game_buttons_pic2.elf

$(IMAGE): $(OBJECTS)
	$(XC32_CC) $(LDFLAGS) $(OBJECTS) -o "$@"
	$(XC32_BIN2HEX) "$@"

$(BUILD_DIR)/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) $(CFLAGS) -c "$<" -o "$@"

$(addprefix $(BUILD_DIR)/,$(addsuffix .o,$(APP_NAMES))): CFLAGS += -Werror

PIC2_NAMES := pic2_main ButtonSensor PeerLink PeerUart Inputs McpInputs ClockConfig Range HeatAudio HeatView LcdSoftSPI st7789
# PIC2-only: LCD soft SPI pins, interrupt-driven UART2 RX, faster LCD bit timing
# (core ticks per half bit; 40 = the proven 2 us). PIC32-LCD/src supplies board.h/sizzle.h/st7789.
PIC2_CPPFLAGS := -DPIC2_LCD_SOFTSPI -DPEER_UART_ISR -DLCD_HALF_BIT_TICKS=8 -I../lcd_pic2 -I../../../PIC32-LCD/src
PIC2_OBJECTS := $(addprefix $(BUILD_DIR)/pic2/,$(addsuffix .o,$(PIC2_NAMES)))
$(BUILD_DIR)/game_buttons_pic2.elf: $(PIC2_OBJECTS)
	$(XC32_CC) $(LDFLAGS) -Wl,--gc-sections,-Map=$(BUILD_DIR)/game_buttons_pic2.map $(PIC2_OBJECTS) -o "$@"
	$(XC32_BIN2HEX) "$@"
$(BUILD_DIR)/pic2/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) $(PIC2_CPPFLAGS) $(CFLAGS) -Werror -c "$<" -o "$@"

test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g \
	    -I../../tests/game_sm/host $(CPPFLAGS) test_buttons.c GameButtons.c ButtonSensor.c ButtonEInk.c ../ingredient_eink/BenchCanvas.c \
	    ../../pic1/EInkAsync.c ../../drivers/src/EInkDisplay.c \
	    ../game_sm/BenchIO.c ../../pic2/Inputs.c ../../link/PeerLink.c \
	    ../../services/src/GameSM.c ../../services/src/IngredientSM.c ../../services/src/ScoreSM.c \
	    ../../services/src/CookSM.c -o "$(BUILD_DIR)/test_buttons"
	"$(BUILD_DIR)/test_buttons"
	"$(BUILD_DIR)/test_buttons" no-peer
	"$(BUILD_DIR)/test_buttons" display-fault
	"$(BUILD_DIR)/test_buttons" uart-noise
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g $(CPPFLAGS) \
	    test_eink.c ButtonEInk.c ../ingredient_eink/BenchCanvas.c \
	    ../../pic1/EInkAsync.c ../../drivers/src/EInkDisplay.c -o "$(BUILD_DIR)/test_eink"
	"$(BUILD_DIR)/test_eink"

-include $(OBJECTS:.o=.d) $(PIC2_OBJECTS:.o=.d)
