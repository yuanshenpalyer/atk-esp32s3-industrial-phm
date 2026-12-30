#pragma once
#include <Arduino.h>

/**
 * 正点原子 ATK-DNESP32S3 (N16R8) 板级引脚定义
 * 跳线帽核对:
 *  - P5: 短接 IO_SEL <-> LCD_DC (GPIO40)
 *  - P3: 短接 AIN <-> RV1 (GPIO8 蓝色电位器，用于调节异常检测灵敏度)
 */

#define PIN_LED             1

/* 共享 I2C0 总线 (XL9555 / ES8388 / QMA6100P / AP3216C) */
#define PIN_I2C0_SDA        41
#define PIN_I2C0_SCL        42
#define I2C0_FREQ_HZ        400000

#define ADDR_XL9555         0x20
#define ADDR_ES8388         0x10
#define ADDR_QMA6100P       0x12
#define ADDR_AP3216C        0x1E

/* XL9555 16位扩展IO位掩码 */
#define XL_AP_INT           (1U << 0)
#define XL_QMA_INT          (1U << 1)
#define XL_SPK_EN           (1U << 2)   /* 低电平打开板载喇叭功放 */
#define XL_BEEP             (1U << 3)   /* 低电平蜂鸣器发声 */
#define XL_SLCD_RST         (1U << 10)  /* P12: SPI LCD 复位 */
#define XL_SLCD_PWR         (1U << 11)  /* P13: SPI LCD 背光 (高有效) */
#define XL_KEY3             (1U << 12)  /* P14: KEY3 (低有效) */
#define XL_KEY2             (1U << 13)  /* P15: KEY2 (低有效) */
#define XL_KEY1             (1U << 14)  /* P16: KEY1 (低有效) */
#define XL_KEY0             (1U << 15)  /* P17: KEY0 (低有效) */
#define XL_DIR_CFG          0xF003U

/* 共享 SPI2 总线 (1.3寸 ST7789 IPS 屏 + TF卡) */
#define PIN_SPI_SCK         12
#define PIN_SPI_MOSI        11
#define PIN_SPI_MISO        13
#define PIN_LCD_CS          21
#define PIN_LCD_DC          40
#define PIN_SD_CS           2

/* 1.3寸 240x240 ST7789 正屏参数 (180° 手持正立 + 80行显存偏移) */
#define LCD_W               240
#define LCD_H               240
#define LCD_Y_OFFSET        80
#define LCD_MADCTL_UPRIGHT  0xC0

/* ES8388 全双工 I2S0 引脚 (16kHz 声学采集 + 故障提示音合成) */
#define PIN_I2S_MCLK        3
#define PIN_I2S_BCK         46
#define PIN_I2S_WS          9
#define PIN_I2S_DOUT        10
#define PIN_I2S_DIN         14

/* RV1 蓝色电位器 (ADC1_CH7) */
#define PIN_POT_ADC         8
