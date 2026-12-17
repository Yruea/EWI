// Onboard synth to the PCM5102A DAC over I2S, then the TPA6132A2 headphone amp.
#include "driver/gpio.h"
#include "driver/i2s_std.h"
#include "esp_check.h"
#include "ewi_synth.h"
#include "ewi_ui.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "io.h"
#include "pins.h"
#include "sdkconfig.h"

#define RATE  48000
#define BLOCK 48  // 1 ms. With 3 DMA buffers, at most 3 ms waits between the synth and the DAC (SPEC R6)

static ewi_synth synth;
static i2s_chan_handle_t tx;

void audio_midi(uint8_t status, uint8_t d1, uint8_t d2)
{
    ewi_synth_midi(&synth, status, d1, d2);  // called from the control task; the audio task only reads
}

void audio_apply(const ewi_settings *set)
{
    ewi_synth_preset(&synth, set->sound);
    synth.breath_cc = set->breath_cc;
    synth.gain = set->volume * 0.08f;  // 10 = 0.8, the level the synth was tuned at
}

static void audio_task(void *arg)
{
    float mono[BLOCK];
    int16_t frames[BLOCK * 2];
    for (;;) {
        const int note = synth.note;  // the note this block starts with
        ewi_synth_render(&synth, mono, BLOCK);
        for (int i = 0; i < BLOCK; i++) frames[2 * i] = frames[2 * i + 1] = (int16_t)(mono[i] * 32767.0f);
        size_t written;
        i2s_channel_write(tx, frames, sizeof frames, &written, portMAX_DELAY);  // blocks until a DMA buffer frees
#if CONFIG_EWI_LATENCY_TEST
        latency_audio_out(note);
#else
        (void)note;
#endif
    }
}

void audio_init(void)
{
    // the mute and amp-enable pins stay low until clean I2S frames are flowing, so power-up does not pop
    gpio_set_level(PIN_DAC_XSMT, 0);
    gpio_set_level(PIN_AMP_EN, 0);
    gpio_config(&(gpio_config_t){.pin_bit_mask = BIT64(PIN_DAC_XSMT) | BIT64(PIN_AMP_EN), .mode = GPIO_MODE_OUTPUT});

    ewi_synth_init(&synth, RATE);
    i2s_chan_config_t chan = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
    chan.dma_desc_num = 3;
    chan.dma_frame_num = BLOCK;
    chan.auto_clear = true;  // a missed block plays silence, not the old buffer again
    ESP_ERROR_CHECK(i2s_new_channel(&chan, &tx, NULL));
    i2s_std_config_t std = {
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(RATE),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {.mclk = I2S_GPIO_UNUSED, .bclk = PIN_I2S_BCK, .ws = PIN_I2S_LRCK, .dout = PIN_I2S_DIN, .din = I2S_GPIO_UNUSED},
    };
    ESP_ERROR_CHECK(i2s_channel_init_std_mode(tx, &std));
    ESP_ERROR_CHECK(i2s_channel_enable(tx));
    xTaskCreatePinnedToCore(audio_task, "audio", 4096, NULL, configMAX_PRIORITIES - 1, NULL, 0);

    vTaskDelay(pdMS_TO_TICKS(20));  // PCM5102A PLL locks to BCK
    gpio_set_level(PIN_DAC_XSMT, 1);
    gpio_set_level(PIN_AMP_EN, 1);
}
