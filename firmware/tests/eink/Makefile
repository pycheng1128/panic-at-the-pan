# Host tests for the e-ink driver (EInkDisplay) and the nonblocking EInkAsync adapter.
HOST_CC ?= cc
BUILD_DIR ?= ../../build/tests_eink
CPPFLAGS := -I. -I../../drivers/include -I../../pic1 -I../../bench/eink
CFLAGS := -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined -g

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_eink.c BenchImages.c ../../drivers/src/EInkDisplay.c \
	    -o "$(BUILD_DIR)/test_eink"
	"$(BUILD_DIR)/test_eink" "$(BUILD_DIR)"
	$(HOST_CC) $(CFLAGS) $(CPPFLAGS) test_eink_async.c ../../pic1/EInkAsync.c -o "$(BUILD_DIR)/test_eink_async"
	"$(BUILD_DIR)/test_eink_async"
