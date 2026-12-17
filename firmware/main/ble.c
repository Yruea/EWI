// BLE-MIDI (SPEC I2): the standard MIDI service, as a peripheral named "Echelis EWI".
// MIDI collects into one packet and goes out as a notification at most every 7.5 ms,
// the shortest BLE connection interval, so a busy breath CC stream does not flood the link.
#include <string.h>

#include "esp_check.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "sdkconfig.h"
#include "ewi_core.h"
#include "host/ble_hs.h"
#include "io.h"
#include "nimble/nimble_port.h"
#include "nimble/nimble_port_freertos.h"
#include "services/gap/ble_svc_gap.h"
#include "services/gatt/ble_svc_gatt.h"

static const char *TAG = "ble";
static const char *NAME = "Echelis EWI";

// 03B80E5A-EDE8-4B33-A751-6CE34EC4C700 and 7772E5DB-3868-4112-A1A9-F2669D106BF3, little-endian
static const ble_uuid128_t midi_svc = BLE_UUID128_INIT(0x00, 0xC7, 0xC4, 0x4E, 0xE3, 0x6C, 0x51, 0xA7, 0x33, 0x4B, 0xE8, 0xED, 0x5A, 0x0E, 0xB8, 0x03);
static const ble_uuid128_t midi_chr = BLE_UUID128_INIT(0xF3, 0x6B, 0x10, 0x9D, 0x66, 0xF2, 0xA9, 0xA1, 0x12, 0x41, 0x68, 0x38, 0xDB, 0xE5, 0x72, 0x77);

static uint16_t midi_handle, conn = BLE_HS_CONN_HANDLE_NONE;
static volatile bool subscribed;
static volatile int payload_max = 20;  // ATT MTU 23 until the central negotiates more
static uint8_t addr_type;
static ewi_blemidi packet;
static int64_t last_sent;

static int midi_access(uint16_t conn_handle, uint16_t attr, struct ble_gatt_access_ctxt *ctxt, void *arg)
{
#if CONFIG_EWI_LATENCY_TEST
    // echo whatever the central writes (latency.py pings), as a notification in the same BLE-MIDI format
    if (ctxt->op == BLE_GATT_ACCESS_OP_WRITE_CHR) {
        uint8_t buf[64];
        uint16_t len = 0;
        if (ble_hs_mbuf_to_flat(ctxt->om, buf, sizeof buf, &len) == 0) {
            struct os_mbuf *om = ble_hs_mbuf_from_flat(buf, len);
            if (om) ble_gatts_notify_custom(conn_handle, midi_handle, om);
        }
    }
#endif
    return 0;  // reads return an empty packet (as the spec asks); incoming MIDI is otherwise ignored
}

static const struct ble_gatt_svc_def services[] = {
    {.type = BLE_GATT_SVC_TYPE_PRIMARY, .uuid = &midi_svc.u,
     .characteristics = (struct ble_gatt_chr_def[]){
         {.uuid = &midi_chr.u, .access_cb = midi_access, .val_handle = &midi_handle,
          .flags = BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_WRITE_NO_RSP | BLE_GATT_CHR_F_NOTIFY},
         {0}}},
    {0},
};

static void advertise(void);

static int gap_event(struct ble_gap_event *e, void *arg)
{
    switch (e->type) {
    case BLE_GAP_EVENT_CONNECT:
        if (e->connect.status) {
            advertise();
            break;
        }
        conn = e->connect.conn_handle;
        // ask for the shortest connection interval, 7.5-15 ms, for low latency
        ble_gap_update_params(conn, &(struct ble_gap_upd_params){.itvl_min = 6, .itvl_max = 12, .latency = 0,
                                                                  .supervision_timeout = 400});
        break;
    case BLE_GAP_EVENT_DISCONNECT:
        conn = BLE_HS_CONN_HANDLE_NONE;
        subscribed = false;
        payload_max = 20;
        advertise();
        break;
    case BLE_GAP_EVENT_ADV_COMPLETE:
        advertise();
        break;
    case BLE_GAP_EVENT_SUBSCRIBE:
        if (e->subscribe.attr_handle == midi_handle) subscribed = e->subscribe.cur_notify;
        break;
    case BLE_GAP_EVENT_MTU:
        payload_max = e->mtu.value - 3;
        break;
    }
    return 0;
}

static void advertise(void)
{
    // the 128-bit service UUID fills most of the 31-byte advert, so the name goes in the scan response
    struct ble_hs_adv_fields adv = {.flags = BLE_HS_ADV_F_DISC_GEN | BLE_HS_ADV_F_BREDR_UNSUP,
                                    .uuids128 = &midi_svc, .num_uuids128 = 1, .uuids128_is_complete = 1};
    struct ble_hs_adv_fields rsp = {.name = (const uint8_t *)NAME, .name_len = strlen(NAME), .name_is_complete = 1};
    ble_gap_adv_set_fields(&adv);
    ble_gap_adv_rsp_set_fields(&rsp);
    int rc = ble_gap_adv_start(addr_type, NULL, BLE_HS_FOREVER,
                               &(struct ble_gap_adv_params){.conn_mode = BLE_GAP_CONN_MODE_UND, .disc_mode = BLE_GAP_DISC_MODE_GEN},
                               gap_event, NULL);
    if (rc) ESP_LOGW(TAG, "advertising failed: %d", rc);
}

static void on_sync(void)
{
    ESP_ERROR_CHECK(ble_hs_id_infer_auto(0, &addr_type));
    advertise();
}

static void host_task(void *arg)
{
    nimble_port_run();
    nimble_port_freertos_deinit();
}

void ble_init(void)
{
    ESP_ERROR_CHECK(nimble_port_init());
    ble_hs_cfg.sync_cb = on_sync;
    ble_svc_gap_init();
    ble_svc_gatt_init();
    ESP_ERROR_CHECK(ble_gatts_count_cfg(services));
    ESP_ERROR_CHECK(ble_gatts_add_svcs(services));
    ESP_ERROR_CHECK(ble_svc_gap_device_name_set(NAME));
    ewi_blemidi_reset(&packet, payload_max);
    nimble_port_freertos_init(host_task);
}

static void send_packet(void)
{
    if (packet.len) {
        struct os_mbuf *om = ble_hs_mbuf_from_flat(packet.buf, packet.len);
        // shortcut: a packet the stack has no buffer for is dropped; queue it if real use shows drops
        if (om) ble_gatts_notify_custom(conn, midi_handle, om);
        last_sent = esp_timer_get_time();
    }
    ewi_blemidi_reset(&packet, payload_max);
}

bool ble_connected(void)
{
    return subscribed;
}

// The two functions below run only in the control task, so the packet needs no lock.
void ble_midi_send(uint8_t status, uint8_t d1, uint8_t d2)
{
    if (!subscribed) return;
    const uint16_t ms = (uint16_t)(esp_timer_get_time() / 1000);
    if (!ewi_blemidi_add(&packet, ms, status, d1, d2)) {
        send_packet();  // full: send now, then start a new packet
        ewi_blemidi_add(&packet, ms, status, d1, d2);
    }
}

void ble_midi_flush(void)
{
    if (!subscribed) {
        ewi_blemidi_reset(&packet, payload_max);
        return;
    }
    if (packet.len && esp_timer_get_time() - last_sent >= 7500) send_packet();
}
