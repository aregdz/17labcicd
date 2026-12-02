#include <stdint.h>

/* STM32F103C8: internal LED on pin PC13 (active low). */
#define RCC_APB2ENR (*(volatile uint32_t *)0x40021018UL)
#define GPIOC_CRH (*(volatile uint32_t *)0x40011004UL)
#define GPIOC_BSRR (*(volatile uint32_t *)0x40011010UL)

static void delay(volatile uint32_t loops) {
  while (loops-- != 0U) { __asm__ volatile ("nop"); }
}

int main(void) {
  RCC_APB2ENR |= (1UL << 4);
  GPIOC_CRH = (GPIOC_CRH & ~(0xFUL << 20)) | (0x2UL << 20);
  while (1) {
    GPIOC_BSRR = (1UL << 29);
    delay(250000UL);
    GPIOC_BSRR = (1UL << 13);
    delay(250000UL);
  }
}
