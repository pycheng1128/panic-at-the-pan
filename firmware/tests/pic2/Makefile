# Host tests for the PIC1<->PIC2 link and the PIC2 button/range inputs.
HOST_CC ?= cc
BUILD_DIR ?= ../../build/tests_pic2
CFLAGS := -std=c99 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -g
LINK := ../../link
PIC2 := ../../pic2
BUTTONS := ../../bench/game_buttons

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) $(CFLAGS) -I$(LINK) $(LINK)/PeerLink.c ../link/test_link.c -o "$(BUILD_DIR)/test_link"
	"$(BUILD_DIR)/test_link"
	$(HOST_CC) $(CFLAGS) -I$(PIC2) -I$(LINK) -I$(BUTTONS) $(PIC2)/Inputs.c $(PIC2)/Range.c \
	    $(LINK)/PeerLink.c $(BUTTONS)/ButtonSensor.c test_pic2.c -o "$(BUILD_DIR)/test_pic2"
	"$(BUILD_DIR)/test_pic2"
