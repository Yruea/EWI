// Drivers for the EWI main board: key chain, breath and bite sensors, MIDI out.
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "ewi_ui.h"

void keys_init(void);
// Power the key sensors, latch all 22 at once, shift them in, power off (SPEC key strobe).
void keys_read(uint8_t raw[4]);

void breath_init(void);
// Breath pressure in pascals; false if the sensor did not answer or the reading is stale.
bool breath_read_pa(float *pa);

void bite_init(void);
float bite_read(void);  // 0-1 of the ADC range

void battery_init(void);  // after bite_init: shares its ADC unit
int battery_read_mv(void);  // cell voltage; read only from the control task, like the bite ADC
int charger_state(void);    // EWI_CHG_*

void midi_init(void);
// Sends one channel message to USB-MIDI (when a host is connected) and the TRS jack.
void midi_send(uint8_t status, uint8_t d1, uint8_t d2);

void audio_init(void);
// Plays one channel message on the onboard synth.
void audio_midi(uint8_t status, uint8_t d1, uint8_t d2);

void ble_init(void);
// Queues one channel message for BLE-MIDI; nothing happens until a central subscribes.
void ble_midi_send(uint8_t status, uint8_t d1, uint8_t d2);
// Call every control tick: sends the queued messages once per BLE connection interval.
void ble_midi_flush(void);
bool ble_connected(void);  // a central is subscribed to MIDI
bool usb_connected(void);  // a USB host has the MIDI interface
void audio_apply(const ewi_settings *s);

extern ewi_settings settings;    // owned by ui.c; the control task reads it every tick
extern ewi_ui_status ui_status;  // written by the control task, shown by ui.c
extern ewi_diag ui_diag;         // raw readings for the diagnostics screen, written by the control task
void settings_load(void);        // from NVS, or the defaults
void ui_init(void);              // OLED, buttons and the menu task

void midi_poll(void);  // every control tick: reads what the USB host sent (echoes pings in latency test mode)
void midi_send_sysex(const uint8_t *msg, int len);  // USB only

// Latency test mode (CONFIG_EWI_LATENCY_TEST): latency.c
void latency_event(int type, int64_t sampled_at, int note);
void latency_audio_out(int rendered_note);
void latency_report(void);
