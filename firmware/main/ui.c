// OLED (SSD1306 on I2C bus 1), the MENU/UP/DOWN buttons, the status LED, and settings kept in NVS.
#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_panel_ssd1306.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "io.h"
#include "nvs.h"
#include "pins.h"

static const char *TAG = "ui";

ewi_settings settings;
ewi_ui_status ui_status = {.note = -1, .battery = -1};
ewi_diag ui_diag;

static esp_lcd_panel_handle_t panel;

void settings_load(void)
{
    nvs_handle_t h;
    size_t size = sizeof settings;
    if (nvs_open("ewi", NVS_READONLY, &h) == ESP_OK) {
        const esp_err_t err = nvs_get_blob(h, "settings", &settings, &size);
        nvs_close(h);
        if (err == ESP_OK && size == sizeof settings && ewi_settings_valid(&settings)) return;
    }
    ewi_settings_default(&settings);  // first boot, or saved by a firmware with other settings
}

static void settings_save(void)
{
    nvs_handle_t h;
    if (nvs_open("ewi", NVS_READWRITE, &h) != ESP_OK) return;
    if (nvs_set_blob(h, "settings", &settings, sizeof settings) != ESP_OK || nvs_commit(h) != ESP_OK)
        ESP_LOGW(TAG, "settings not saved");
    nvs_close(h);
}

static void oled_init(void)
{
    i2c_master_bus_handle_t bus;
    i2c_master_bus_config_t cfg = {.i2c_port = I2C_NUM_1, .sda_io_num = PIN_SDA1, .scl_io_num = PIN_SCL1,
                                   .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7};  // R13/R14 pull up
    ESP_ERROR_CHECK(i2c_new_master_bus(&cfg, &bus));
    esp_lcd_panel_io_handle_t io;
    esp_lcd_panel_io_i2c_config_t io_cfg = {.dev_addr = 0x3C, .scl_speed_hz = 400000, .control_phase_bytes = 1,
                                            .dc_bit_offset = 6, .lcd_cmd_bits = 8, .lcd_param_bits = 8};
    ESP_ERROR_CHECK(esp_lcd_new_panel_io_i2c(bus, &io_cfg, &io));
    esp_lcd_panel_ssd1306_config_t ssd = {.height = 64};
    esp_lcd_panel_dev_config_t dev = {.bits_per_pixel = 1, .reset_gpio_num = -1, .vendor_config = &ssd};
    ESP_ERROR_CHECK(esp_lcd_new_panel_ssd1306(io, &dev, &panel));
    ESP_ERROR_CHECK(esp_lcd_panel_reset(panel));
    ESP_ERROR_CHECK(esp_lcd_panel_init(panel));
    ESP_ERROR_CHECK(esp_lcd_panel_disp_on_off(panel, true));
}

static void ui_task(void *arg)
{
    static const gpio_num_t pins[3] = {PIN_BTN_MENU, PIN_BTN_UP, PIN_BTN_DOWN};  // order of EWI_BTN_*
    static ewi_fb fb;
    ewi_menu menu = {.item = -1};
    int held[3] = {0};  // ms each button has been down; a press counts after 20 ms
    int since_draw = 0;
    bool diag = false, combo_used = false;
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(10));
        bool save = ewi_menu_tick(&menu, 10);
        for (int b = 0; b < 3; b++) held[b] = gpio_get_level(pins[b]) ? 0 : held[b] + 10;
        // UP + DOWN held 1 s on the home screen opens or closes the diagnostics screen (docs/bringup.md)
        if (held[EWI_BTN_UP] >= 1000 && held[EWI_BTN_DOWN] >= 1000 && !combo_used && menu.item < 0) {
            diag = !diag;
            combo_used = true;
            since_draw = 100;
        }
        if (!held[EWI_BTN_UP] && !held[EWI_BTN_DOWN]) combo_used = false;
        for (int b = 0; b < 3 && !diag; b++) {
            // UP and DOWN repeat every 150 ms after a 500 ms hold
            const bool repeat = b != EWI_BTN_MENU && held[b] >= 500 && (held[b] - 500) % 150 == 0;
            if (held[b] == 20 || repeat) {
                save |= ewi_menu_button(&menu, &settings, b);
                since_draw = 100;  // redraw now
            }
        }
        if (save) settings_save();
        const uint32_t ms = xTaskGetTickCount() * portTICK_PERIOD_MS;
        // on for the first 0.5 s: a sign of life before the OLED is known to work
        gpio_set_level(PIN_LED, ms < 500 || ewi_led_on(ui_status.charge, ui_status.battery, ms));
        if ((since_draw += 10) >= 100) {  // 10 frames a second; one frame is 1 KB, 25 ms on the bus
            since_draw = 0;
            if (diag) ewi_ui_draw_diag(&fb, &ui_diag);
            else ewi_ui_draw(&fb, &menu, &settings, &ui_status);
            esp_lcd_panel_draw_bitmap(panel, 0, 0, 128, 64, fb.px);
        }
    }
}

void ui_init(void)
{
    gpio_config(&(gpio_config_t){.pin_bit_mask = BIT64(PIN_BTN_MENU) | BIT64(PIN_BTN_UP) | BIT64(PIN_BTN_DOWN),
                                 .mode = GPIO_MODE_INPUT, .pull_up_en = GPIO_PULLUP_ENABLE});
    gpio_set_level(PIN_LED, 0);
    gpio_config(&(gpio_config_t){.pin_bit_mask = BIT64(PIN_LED), .mode = GPIO_MODE_OUTPUT});
    oled_init();
    // core 0 at low priority: the OLED's slow bus writes never hold up the control loop on core 1
    xTaskCreatePinnedToCore(ui_task, "ui", 4096, NULL, 2, NULL, 0);
}
