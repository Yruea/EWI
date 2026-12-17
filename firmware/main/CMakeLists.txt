idf_component_register(SRCS "main.c" "sensors.c" "midi.c"
                       PRIV_REQUIRES ewi_core esp_driver_gpio esp_driver_spi esp_driver_i2c esp_driver_uart esp_adc esp_timer)
