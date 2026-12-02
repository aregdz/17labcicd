ARM=arm-none-eabi-
CC=$(ARM)gcc
OBJCOPY=$(ARM)objcopy
SIZE=$(ARM)size
FLAGS=-mcpu=cortex-m3 -mthumb -Os -ffreestanding -fdata-sections -ffunction-sections -Wall -Wextra -Werror
LDFLAGS=-mcpu=cortex-m3 -mthumb -nostdlib -Wl,--gc-sections -Wl,-Map=build/firmware.map -T firmware/stm32f103c8.ld
.PHONY: all clean
all: build/firmware.bin build/firmware.hex
build:
	mkdir -p build
build/main.o: firmware/main.c | build
	$(CC) $(FLAGS) -c $< -o $@
build/startup.o: firmware/startup.s | build
	$(CC) -mcpu=cortex-m3 -mthumb -c $< -o $@
build/firmware.elf: build/main.o build/startup.o firmware/stm32f103c8.ld
	$(CC) $(LDFLAGS) build/main.o build/startup.o -o $@
	$(SIZE) $@
build/firmware.bin: build/firmware.elf
	$(OBJCOPY) -O binary $< $@
build/firmware.hex: build/firmware.elf
	$(OBJCOPY) -O ihex $< $@
clean:
	rm -rf build
