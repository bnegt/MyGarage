#pragma once
#include <stdint.h>

// Pins on the carrier board (see ../PCB)
constexpr int PIN_BTN_WEIGH = 0;    // D0, wakes from deep sleep
constexpr int PIN_BTN_TARE = 1;     // D1, wakes from deep sleep
constexpr int PIN_VBAT = 2;         // D2, battery through 1M / 470k
constexpr int PIN_USB = 21;         // D3, high when USB is plugged in
constexpr int PIN_SDA = 22;         // D4
constexpr int PIN_SCL = 23;         // D5
constexpr int PIN_HX_SCK = 19;      // D8
constexpr int PIN_HX_DT = 20;       // D9
constexpr int PIN_PER_EN = 18;      // D10, low = HX711 and display on
constexpr int PIN_RF_SWITCH = 3;    // on the XIAO: low = antenna switch powered
constexpr int PIN_RF_SELECT = 14;   // on the XIAO: low = built-in antenna

constexpr float VBAT_RATIO = (1000.0f + 470.0f) / 470.0f;
constexpr float VBAT_LOW = 4.0f;            // 1.0 V per cell

constexpr uint32_t REPORT_MINUTES = 60;     // battery: timed wifi report, 0 = only on button press
constexpr uint32_t SHOW_MS = 15000;         // battery: display time after a button press
constexpr uint32_t USB_PERIOD_MS = 5000;    // USB: time between reports
constexpr uint32_t WIFI_TIMEOUT_MS = 8000;

constexpr float CAL_GRAMS = 500.0f;         // known weight used for calibration
constexpr float SPOOLS[] = {0, 140, 200, 250};  // empty spool weights the tare button steps through
constexpr const char *MQTT_TOPIC = "spoolscale/1/state";
