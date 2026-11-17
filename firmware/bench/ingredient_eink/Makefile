XC32_CC ?= xc32-gcc
XC32_BIN2HEX ?= xc32-bin2hex
HOST_CC ?= cc
DFP_ROOT ?= $(lastword $(sort $(wildcard $(HOME)/.mchp_packs/Microchip/PIC32MX_DFP/*)))
DEBUG ?= 0
BUILD_DIR := ../../build/ingredient_eink$(if $(filter 1,$(DEBUG)),_debug)
TARGET_FLAGS := -mprocessor=32MX170F256B -mdfp="$(DFP_ROOT)"
CPPFLAGS := -I. -I../eink -I../../drivers/include -I../../pic1 -I../../pic2
CFLAGS := $(TARGET_FLAGS) -std=gnu99 -O1 -g -Wall -Wextra -Werror \
          -ffunction-sections -fdata-sections -MMD -MP
LDFLAGS := $(TARGET_FLAGS) -Wl,--gc-sections,--defsym=_min_heap_size=0,--defsym=_min_stack_size=2048
ifeq ($(DEBUG),1)
CPPFLAGS += -D__DEBUG -D__MPLAB_DEBUGGER_SNAP=1
LDFLAGS += -g -mdebugger -mreserve=data@0x0:0x1fc -mreserve=boot@0x1fc00490:0x1fc00bef \
           -Wl,--defsym=__MPLAB_BUILD=1,--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1
endif
COMMON := BenchBoard BenchModel BenchWire ClockConfig
PIC1_OBJECTS := $(addprefix $(BUILD_DIR)/pic1/,$(addsuffix .o,$(COMMON) pic1_main BenchCanvas EInkAsync EInkDisplay))
PIC2_OBJECTS := $(addprefix $(BUILD_DIR)/pic2/,$(addsuffix .o,$(COMMON) pic2_main McpInputs))
vpath %.c . ../score_timer ../../pic1 ../../pic2 ../../drivers/src
.PHONY: all pic1 pic2 test
all: pic1 pic2
pic1: $(BUILD_DIR)/ingredient_eink_pic1.hex
pic2: $(BUILD_DIR)/ingredient_eink_pic2.hex
$(BUILD_DIR)/ingredient_eink_pic1.hex: $(PIC1_OBJECTS)
	$(XC32_CC) $(LDFLAGS) -Wl,-Map=$(@:.hex=.map) $^ -o "$(@:.hex=.elf)"
	$(XC32_BIN2HEX) "$(@:.hex=.elf)"
$(BUILD_DIR)/ingredient_eink_pic2.hex: $(PIC2_OBJECTS)
	$(XC32_CC) $(LDFLAGS) -Wl,-Map=$(@:.hex=.map) $^ -o "$(@:.hex=.elf)"
	$(XC32_BIN2HEX) "$(@:.hex=.elf)"
$(BUILD_DIR)/pic1/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) -DBENCH_PIC=1 $(CFLAGS) -c "$<" -o "$@"
$(BUILD_DIR)/pic2/%.o: %.c
	@mkdir -p "$(@D)"
	$(XC32_CC) $(CPPFLAGS) -DBENCH_PIC=2 $(CFLAGS) -c "$<" -o "$@"
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g $(CPPFLAGS) \
	    test_bench.c BenchModel.c BenchWire.c BenchCanvas.c ../eink/BenchImages.c \
	    ../../drivers/src/EInkDisplay.c ../../pic1/EInkAsync.c -o "$(BUILD_DIR)/test_bench"
	"$(BUILD_DIR)/test_bench"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g $(CPPFLAGS) \
	    ../../tests/pic1/test_eink_async.c ../../pic1/EInkAsync.c -o "$(BUILD_DIR)/test_eink_async"
	"$(BUILD_DIR)/test_eink_async"
-include $(PIC1_OBJECTS:.o=.d) $(PIC2_OBJECTS:.o=.d)
