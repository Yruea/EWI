// Drivers for the EWI main board: key chain, breath and bite sensors, MIDI out.
#pragma once

#include <stdbool.h>
#include <stdint.h>

void keys_init(void);
// Power the key sensors, latch all 22 at once, shift them in, power off (SPEC key strobe).
void keys_read(uint8_t raw[4]);

void breath_init(void);
// Breath pressure in pascals; false if the sensor did not answer or the reading is stale.
bool breath_read_pa(float *pa);

void bite_init(void);
float bite_read(void);  // 0-1 of the ADC range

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
