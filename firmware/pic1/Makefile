XC32_CC ?= xc32-gcc
XC32_BIN2HEX ?= xc32-bin2hex
HOST_CC ?= cc
DFP_ROOT ?= $(lastword $(sort $(wildcard $(HOME)/.mchp_packs/Microchip/PIC32MX_DFP/*)))
DEBUG ?= 0
JOYSTICK_MODE ?= 1
SPOON ?= 0
EINK ?= 1
BUILD_DIR := ../build/pic1$(if $(filter 1,$(DEBUG)),_debug)_j$(JOYSTICK_MODE)_s$(SPOON)_e$(EINK)
IMAGE := $(BUILD_DIR)/panic_pic1.elf
FRAMEWORK := ../vendor/es_framework
FOLLOWER_DIR := ../bench/$(if $(filter 2,$(JOYSTICK_MODE)),joystick_servo,joystick_servo_2)
CPPFLAGS := -DPIC1_JOYSTICK_MODE=$(JOYSTICK_MODE) -DPIC1_ENABLE_SPOON=$(SPOON) \
            -DPIC1_ENABLE_EINK=$(EINK) -I. -I../config -I../app/include \
            -I../services/include -I../drivers/include -I../drivers/reused \
            -I../link -I../bench/eink -I$(FOLLOWER_DIR) -I$(FRAMEWORK)/FrameworkHeaders
TARGET_FLAGS := -mprocessor=32MX170F256B -mdfp="$(DFP_ROOT)"
CFLAGS := $(TARGET_FLAGS) -std=gnu99 -O1 -g -Wall -Wextra \
          -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(TARGET_FLAGS) -Wl,--gc-sections,-Map=$(BUILD_DIR)/panic_pic1.map \
           -Wl,--defsym=_min_heap_size=1024,--defsym=_min_stack_size=4096
ifeq ($(DEBUG),1)
CPPFLAGS += -D__DEBUG -D__MPLAB_DEBUGGER_SNAP=1
LDFLAGS += -g -mdebugger -mreserve=data@0x0:0x1fc -mreserve=boot@0x1fc00490:0x1fc00bef \
           -Wl,--defsym=__MPLAB_BUILD=1,--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1
endif
APP_NAMES := main EventCheckers GameConfig GameIO Pic1Board EInkAsync PanCanvas PeerLink PeerUart \
    GameSM IngredientSM HeatSM StirSM ScoreSM PanDisplaySM ScoreTimerDisplay \
    StatusDisplaySPI JoystickADC SpoonServo Follower EInkDisplay
FRAMEWORK_NAMES := ES_CheckEvents ES_DeferRecall ES_Framework ES_LookupTables \
    ES_Port ES_PostList ES_Queue ES_Timers circular_buffer_no_modulo_threadsafe dbprintf terminal
OBJECTS := $(addprefix $(BUILD_DIR)/,$(addsuffix .o,$(APP_NAMES) FontStuff $(FRAMEWORK_NAMES)))
vpath %.c . ../app/src ../config ../services/src ../drivers/src ../drivers/reused \
    ../link ../bench/eink $(FOLLOWER_DIR) $(FRAMEWORK)/FrameworkSource
.PHONY: all test
all: $(IMAGE)
$(IMAGE): $(OBJECTS)
	$(XC32_CC) $(LDFLAGS) $(OBJECTS) -lm -o "$@"
	$(XC32_BIN2HEX) "$@"
$(BUILD_DIR)/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) $(CFLAGS) -c "$<" -o "$@"
$(addprefix $(BUILD_DIR)/,$(addsuffix .o,$(APP_NAMES))): CFLAGS += -Werror
test:
	$(MAKE) -C ../tests/pic1 test
-include $(OBJECTS:.o=.d)
