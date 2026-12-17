// MIDI out: class-compliant USB-MIDI (SPEC I1) and the 3.5 mm TRS jack, type A (SPEC I3).
#include "driver/uart.h"
#include "esp_check.h"
#include "ewi_core.h"
#include "io.h"
#include "pins.h"
#include "sdkconfig.h"
#include "tinyusb.h"
#include "tinyusb_default_config.h"

enum { ITF_MIDI = 0, ITF_MIDI_STREAMING, ITF_COUNT };
enum { EP_MIDI = 1 };

static const char *strings[] = {
    (char[]){0x09, 0x04},  // English
    "Echelis",
    "EWI",
    "0001",
    "EWI MIDI",
};

static const uint8_t config_desc[] = {
    TUD_CONFIG_DESCRIPTOR(1, ITF_COUNT, 0, TUD_CONFIG_DESC_LEN + TUD_MIDI_DESC_LEN, 0, 100),
    TUD_MIDI_DESCRIPTOR(ITF_MIDI, 4, EP_MIDI, 0x80 | EP_MIDI, 64),
};

#define MIDI_UART UART_NUM_1

void midi_init(void)
{
    tinyusb_config_t usb = TINYUSB_DEFAULT_CONFIG();
    usb.descriptor.string = strings;
    usb.descriptor.string_count = sizeof strings / sizeof strings[0];
    usb.descriptor.full_speed_config = config_desc;
    ESP_ERROR_CHECK(tinyusb_driver_install(&usb));

    uart_config_t cfg = {.baud_rate = 31250, .data_bits = UART_DATA_8_BITS, .parity = UART_PARITY_DISABLE,
                         .stop_bits = UART_STOP_BITS_1, .flow_ctrl = UART_HW_FLOWCTRL_DISABLE, .source_clk = UART_SCLK_DEFAULT};
    ESP_ERROR_CHECK(uart_driver_install(MIDI_UART, 256, 256, 0, NULL, 0));
    ESP_ERROR_CHECK(uart_param_config(MIDI_UART, &cfg));
    ESP_ERROR_CHECK(uart_set_pin(MIDI_UART, PIN_MIDI_TX, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));
}

void midi_send(uint8_t status, uint8_t d1, uint8_t d2)
{
    const uint8_t msg[3] = {status, d1, d2};
    const int len = ewi_midi_len(status);
    if (tud_midi_mounted()) {
        tud_midi_stream_write(0, msg, len);
    }
    uart_write_bytes(MIDI_UART, msg, len);  // buffered: never waits on the 1 ms/byte wire
}

bool usb_connected(void)
{
    return tud_midi_mounted();
}

void midi_poll(void)
{
    // the host may send to the EWI too; drain it so the host never blocks
    uint8_t packet[4];
    while (tud_midi_available() && tud_midi_packet_read(packet)) {
#if CONFIG_EWI_LATENCY_TEST
        if (packet[1] == 0x9F) tud_midi_stream_write(0, packet + 1, 3);  // ping on channel 16: echo it at once
#endif
    }
}

void midi_send_sysex(const uint8_t *msg, int len)
{
    if (tud_midi_mounted()) tud_midi_stream_write(0, msg, len);
}
