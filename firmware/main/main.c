// EWI firmware: 1 kHz control loop. Keys and breath in, MIDI out over USB, TRS and BLE and to the onboard synth.
// Not yet here: synth presets, OLED menu, battery and charger status.
#include <math.h>

#include "esp_log.h"
#include "ewi_core.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "io.h"

static const char *TAG = "ewi";

#define LOOP_HZ        1000
#define BREATH_FULL_PA 8000.0f  // top of the breath range (SPEC R1)
#define BREATH_LP_HZ   80.0f    // passed the 50-100 Hz flat requirement in sim/breath_chain.py (SPEC R3)
#define BITE_DEPTH     2.0f     // pitch-bend range per unit of bite travel

static float mean(float (*read)(void), int n)
{
    float s = 0;
    for (int i = 0; i < n; i++) {
        s += read();
        vTaskDelay(1);
    }
    return s / n;
}

static float breath_raw(void)
{
    float pa = 0;
    breath_read_pa(&pa);
    return pa;
}

// every message goes to the outputs and the onboard synth alike
static void send(uint8_t status, uint8_t d1, uint8_t d2)
{
    midi_send(status, d1, d2);
    ble_midi_send(status, d1, d2);
    audio_midi(status, d1, d2);
}

static void control_task(void *arg)
{
    // zero both pressure sensors at power-on: nobody is blowing or biting yet
    const float breath_zero = mean(breath_raw, 100), bite_rest = mean(bite_read, 100);
    ESP_LOGI(TAG, "breath zero %.0f Pa, bite rest %.3f", breath_zero, bite_rest);

    ewi_lowpass lp;
    // shortcut: breath is read once per 1 ms tick (1 kSPS); SPEC R5 asks 2-10 kSPS once V1 shows the noise needs it
    ewi_lowpass_init(&lp, BREATH_LP_HZ, LOOP_HZ);
    ewi_voice voice;
    ewi_voice_init(&voice);
    int last_bend = -1, note = 62;
    float pa = 0;

    TickType_t wake = xTaskGetTickCount();
    for (;;) {
        vTaskDelayUntil(&wake, 1);
        uint8_t raw[4];
        keys_read(raw);
        int fingered = ewi_fingering_note(ewi_keys_from_chain(raw));
        if (fingered >= 0) note = fingered;

        breath_read_pa(&pa);  // keeps the last good value on a stale or missed reading
        float breath = ewi_lowpass_step(&lp, fmaxf(0.0f, (pa - breath_zero) / BREATH_FULL_PA));
        ewi_voice_update(&voice, breath, note, send);

        int bend = ewi_bite_bend(bite_read(), bite_rest, BITE_DEPTH) >> 4 << 4;  // drop ADC noise bits
        if (bend != last_bend) {
            send(0xE0 | voice.channel, bend & 0x7F, bend >> 7);
            last_bend = bend;
        }
        ble_midi_flush();
    }
}

void app_main(void)
{
    keys_init();
    breath_init();
    bite_init();
    midi_init();
    audio_init();
    ble_init();
    xTaskCreatePinnedToCore(control_task, "control", 4096, NULL, configMAX_PRIORITIES - 2, NULL, 1);
}
