// Key chain (SPI), breath sensor (I2C) and bite sensor (ADC).
#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "driver/spi_master.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_check.h"
#include "esp_rom_sys.h"
#include "ewi_core.h"
#include "io.h"
#include "pins.h"

static spi_device_handle_t key_spi;

void keys_init(void)
{
    gpio_set_level(PIN_KEY_EN_N, 1);  // rail off (R18 also holds it off through reset)
    gpio_set_level(PIN_KEY_PL, 1);
    gpio_config(&(gpio_config_t){.pin_bit_mask = BIT64(PIN_KEY_EN_N) | BIT64(PIN_KEY_PL), .mode = GPIO_MODE_OUTPUT});
    spi_bus_config_t bus = {.sclk_io_num = PIN_KEY_SCK, .miso_io_num = PIN_KEY_QH, .mosi_io_num = -1,
                            .quadwp_io_num = -1, .quadhd_io_num = -1, .max_transfer_sz = 4};
    ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_DISABLED));
    // mode 0: QH already shows D7 after the load, and each rising edge shifts the next bit out
    spi_device_interface_config_t dev = {.clock_speed_hz = 1000000, .mode = 0, .spics_io_num = -1, .queue_size = 1};
    ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &dev, &key_spi));
}

void keys_read(uint8_t raw[4])
{
    gpio_set_level(PIN_KEY_EN_N, 0);
    esp_rom_delay_us(100);  // DRV5033 power-on time is 35-70 us
    gpio_set_level(PIN_KEY_PL, 0);
    esp_rom_delay_us(1);
    gpio_set_level(PIN_KEY_PL, 1);
    spi_transaction_t t = {.length = 32, .rxlength = 32, .flags = SPI_TRANS_USE_RXDATA};
    ESP_ERROR_CHECK(spi_device_polling_transmit(key_spi, &t));
    gpio_set_level(PIN_KEY_EN_N, 1);
    for (int i = 0; i < 4; i++) raw[i] = t.rx_data[i];
}

static i2c_master_dev_handle_t ms4525;

void breath_init(void)
{
    i2c_master_bus_handle_t bus;
    i2c_master_bus_config_t cfg = {.i2c_port = I2C_NUM_0, .sda_io_num = PIN_SDA0, .scl_io_num = PIN_SCL0,
                                   .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7};  // R15/R16 pull up
    ESP_ERROR_CHECK(i2c_new_master_bus(&cfg, &bus));
    ESP_ERROR_CHECK(i2c_master_bus_add_device(bus, &(i2c_device_config_t){.dev_addr_length = I2C_ADDR_BIT_LEN_7,
                                              .device_address = 0x28, .scl_speed_hz = 400000}, &ms4525));
}

bool breath_read_pa(float *pa)
{
    uint8_t b[2];
    if (i2c_master_receive(ms4525, b, sizeof b, 2) != ESP_OK) return false;
    if (b[0] >> 6) return false;  // status: 0 = fresh data; 2 = stale, 3 = fault
    *pa = ewi_ms4525_pa((uint16_t)(b[0] << 8 | b[1]));
    return true;
}

static adc_oneshot_unit_handle_t adc1;

void bite_init(void)
{
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&(adc_oneshot_unit_init_cfg_t){.unit_id = ADC_UNIT_1}, &adc1));
    // MP3V5004GP swings 0.6-3.0 V: 12 dB attenuation covers it
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc1, ADC_CHANNEL_0, &(adc_oneshot_chan_cfg_t){.atten = ADC_ATTEN_DB_12, .bitwidth = ADC_BITWIDTH_12}));
}

static adc_cali_handle_t vbat_cali;

void battery_init(void)
{
    // GPIO2 = ADC1_CH1, on the same ADC unit as the bite sensor (bite_init runs first)
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc1, ADC_CHANNEL_1, &(adc_oneshot_chan_cfg_t){.atten = ADC_ATTEN_DB_12, .bitwidth = ADC_BITWIDTH_12}));
    adc_cali_curve_fitting_config_t cal = {.unit_id = ADC_UNIT_1, .chan = ADC_CHANNEL_1, .atten = ADC_ATTEN_DB_12, .bitwidth = ADC_BITWIDTH_12};
    if (adc_cali_create_scheme_curve_fitting(&cal, &vbat_cali) != ESP_OK) vbat_cali = NULL;  // chip without eFuse calibration
    gpio_config(&(gpio_config_t){.pin_bit_mask = BIT64(PIN_CHG_STAT1) | BIT64(PIN_CHG_STAT2), .mode = GPIO_MODE_INPUT});  // R5/R6 pull up
}

int battery_read_mv(void)
{
    int raw = 0, mv;
    adc_oneshot_read(adc1, ADC_CHANNEL_1, &raw);
    if (!vbat_cali || adc_cali_raw_to_voltage(vbat_cali, raw, &mv) != ESP_OK) mv = raw * 3100 / 4095;
    return mv * 2;  // R7/R8 halve the cell voltage
}

int charger_state(void)
{
    return ewi_charge_state(gpio_get_level(PIN_CHG_STAT1), gpio_get_level(PIN_CHG_STAT2));
}

float bite_read(void)
{
    int raw = 0;
    adc_oneshot_read(adc1, ADC_CHANNEL_0, &raw);
    return raw / 4095.0f;
}
