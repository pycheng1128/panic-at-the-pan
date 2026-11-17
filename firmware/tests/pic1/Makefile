HOST_CC ?= cc
BUILD := ../../build/pic1_host
CPPFLAGS := -I../../tests/game_sm/host -I../../pic1 -I../../link -I../../config \
    -I../../services/include -I../../drivers/include -I../../drivers/reused \
    -I../../bench/eink -I../../vendor/es_framework/FrameworkHeaders
CFLAGS := -std=c99 -g -Wall -Wextra -Werror -fsanitize=address,undefined
.PHONY: test
test:
	@mkdir -p $(BUILD)
	$(HOST_CC) $(CPPFLAGS) $(CFLAGS) test_eink_async.c ../../pic1/EInkAsync.c -o $(BUILD)/test_eink_async
	$(BUILD)/test_eink_async
	$(HOST_CC) $(CPPFLAGS) $(CFLAGS) test_pan_canvas.c ../../pic1/PanCanvas.c \
	    ../../drivers/src/EInkDisplay.c ../../bench/eink/BenchImages.c font_stub.c \
	    -o $(BUILD)/test_pan_canvas
	$(BUILD)/test_pan_canvas
	$(HOST_CC) $(CPPFLAGS) $(CFLAGS) -DPIC1_ENABLE_EINK=0 \
	    test_integration.c ../../pic1/GameIO.c ../../pic1/EInkAsync.c ../../pic1/PanCanvas.c \
	    ../../link/PeerLink.c ../../config/GameConfig.c ../../services/src/*.c \
	    ../../drivers/src/EInkDisplay.c \
	    font_stub.c -lm -o $(BUILD)/test_integration
	$(BUILD)/test_integration
	$(BUILD)/test_integration board-init-fails
	$(BUILD)/test_integration display-init-fails
	$(HOST_CC) $(CPPFLAGS) $(CFLAGS) -DPIC1_ENABLE_EINK=0 -DTEST_CONFIGURED \
	    test_integration.c configured_tuning.c ../../pic1/GameIO.c ../../pic1/EInkAsync.c \
	    ../../pic1/PanCanvas.c ../../link/PeerLink.c ../../services/src/*.c \
	    ../../drivers/src/EInkDisplay.c font_stub.c -lm -o $(BUILD)/test_configured
	$(BUILD)/test_configured
