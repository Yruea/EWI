// EWI firmware: 1 kHz control loop. Keys and breath in, MIDI out over USB, TRS and BLE and to the onboard synth.
// Not yet here: synth presets.
#include <math.h>

#include "esp_log.h"
#include "ewi_core.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "io.h"
#include "esp_timer.h"
#include "nvs_flash.h"
#include "sdkconfig.h"

static const char *TAG = "ewi";

#define LOOP_HZ        1000
#define BREATH_LP_HZ   80.0f    // passed the 50-100 Hz flat requirement in sim/breath_chain.py (SPEC R3)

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
    int last_bend = -1, note = 62, battery = -1, charge = EWI_CHG_IDLE;
    float cell_mv = battery_read_mv();
    uint32_t tick = 0;
    float pa = 0;

    TickType_t wake = xTaskGetTickCount();
    for (;;) {
        vTaskDelayUntil(&wake, 1);
        const int64_t sampled_at = esp_timer_get_time();  // the latency test times events from here
        const ewi_settings set = settings;  // the menu may change it at any time: read it once per tick
        if (set.channel != voice.channel) {  // end the note on the old channel, or it hangs there
            if (voice.note >= 0) send(0x80 | voice.channel, voice.note, 0);
            voice.note = -1;
            voice.channel = set.channel;
        }
        voice.breath_cc = set.breath_cc;
        voice.hires = set.breath_14bit;
        audio_apply(&set);

        uint8_t raw[4];
        keys_read(raw);
        const uint32_t keys = ewi_keys_from_chain(raw);
        int fingered = ewi_fingering_note(keys);
        if (fingered >= 0) note = fingered + set.transpose;

        breath_read_pa(&pa);  // keeps the last good value on a stale or missed reading
        float target = fmaxf(0.0f, (pa - breath_zero) / (set.breath_kpa * 1000.0f));
#if CONFIG_EWI_LATENCY_TEST
        int stim_note;  // the fixed test pattern replaces what the sensors read
        ewi_latency_stimulus(tick, &target, &stim_note);
        note = stim_note + set.transpose;
#endif
        const float breath = ewi_lowpass_step(&lp, target);
        const int before = voice.note;
        ewi_voice_update(&voice, breath, note, send);
#if CONFIG_EWI_LATENCY_TEST
        if (voice.note >= 0 && voice.note != before)
            latency_event(before < 0 ? EWI_LAT_ONSET : EWI_LAT_LEGATO, sampled_at, voice.note);
        latency_report();
#else
        (void)before, (void)sampled_at;
#endif
        midi_poll();

        int bend = ewi_bite_bend(bite_read(), bite_rest, set.bite_depth) >> 4 << 4;  // drop ADC noise bits
        if (bend != last_bend) {
            send(0xE0 | voice.channel, bend & 0x7F, bend >> 7);
            last_bend = bend;
        }
        ble_midi_flush();
        if (++tick % LOOP_HZ == 0) {  // once a second; the 30 s average rides out load steps from the synth
            cell_mv += (battery_read_mv() - cell_mv) / 30.0f;
            battery = ewi_battery_percent((int)cell_mv);
            charge = charger_state();
        }
        ui_status = (ewi_ui_status){.note = voice.note, .breath = breath, .usb = usb_connected(), .ble = ble_connected(),
                                    .battery = battery, .charge = charge};
        ui_diag = (ewi_diag){.keys = keys, .breath_pa = pa - breath_zero, .bite = (int)(bite_read() * 4095.0f),
                             .cell_mv = (int)cell_mv, .charge = charge, .usb = ui_status.usb, .ble = ui_status.ble};
    }
}

void app_main(void)
{
    esp_err_t err = nvs_flash_init();  // settings, and the BLE stack's PHY calibration
    if (err == ESP_ERR_NVS_NO_FREE_PAGES || err == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        err = nvs_flash_init();
    }
    ESP_ERROR_CHECK(err);
    settings_load();
    keys_init();
    breath_init();
    bite_init();
    battery_init();
    midi_init();
    audio_init();
    ble_init();
    ui_init();
    xTaskCreatePinnedToCore(control_task, "control", 4096, NULL, configMAX_PRIORITIES - 2, NULL, 1);
}
