# Host tests for firmware/pic2/HeatView.c and the LcdSoftSPI half-bit timing.
HOST_CC ?= cc
HOST_CXX ?= c++
BUILD_DIR ?= ../../build/test_heatview
SAN := -fsanitize=address,undefined -g
LCD := ../../bench/lcd_pic2

.PHONY: test
test:
	@mkdir -p "$(BUILD_DIR)"
	$(HOST_CC) -std=c99 -Wall -Wextra -Werror $(SAN) -Ihost -I../../pic2 -I../../../PIC32-LCD/src \
	    test_heatview.c -o "$(BUILD_DIR)/test_heatview"
	"$(BUILD_DIR)/test_heatview"
	$(HOST_CXX) -std=c++17 -Wall -Wextra -Werror $(SAN) -x c++ -I../lcd_pic2/host -I$(LCD) -I../../../PIC32-LCD/src \
	    $(LCD)/LcdSoftSPI.c test_softspi_timing.cpp -o "$(BUILD_DIR)/test_timing_40"
	"$(BUILD_DIR)/test_timing_40" 40
	$(HOST_CXX) -std=c++17 -Wall -Wextra -Werror $(SAN) -x c++ -DLCD_HALF_BIT_TICKS=8 -I../lcd_pic2/host -I$(LCD) -I../../../PIC32-LCD/src \
	    $(LCD)/LcdSoftSPI.c test_softspi_timing.cpp -o "$(BUILD_DIR)/test_timing_8"
	"$(BUILD_DIR)/test_timing_8" 8
	$(HOST_CXX) -std=c++17 -Wall -Wextra -Werror $(SAN) -x c++ -DLCD_HALF_BIT_TICKS=8 -I../lcd_pic2/host -I$(LCD) -I../../../PIC32-LCD/src \
	    $(LCD)/LcdSoftSPI.c ../lcd_pic2/test_transport.cpp -o "$(BUILD_DIR)/test_transport_8"
	"$(BUILD_DIR)/test_transport_8"
