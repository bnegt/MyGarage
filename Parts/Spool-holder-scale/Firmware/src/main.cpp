// Spool holder scale: XIAO ESP32-C6, HX711, SSD1306, MQTT.
// Battery: sleeps, wakes on a button or once per REPORT_MINUTES. USB: always on.
#include <Arduino.h>
#include <Preferences.h>
#include <PubSubClient.h>
#include <U8g2lib.h>
#include <WiFi.h>
#include <Wire.h>
#include <esp_sleep.h>
#include <scale.h>

#include "config.h"
#if __has_include("secrets.h")
#include "secrets.h"
#else
#include "secrets.example.h"
#endif

static U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE);
static Preferences prefs;
static WiFiClient net;
static PubSubClient mqtt(net);
static scale::Calibration cal;
static uint8_t spool = 0;
static bool oledOn = false;

static bool usbPresent() { return digitalRead(PIN_USB) == HIGH; }
static bool pressed(int pin) { return digitalRead(pin) == LOW; }
static float batteryVolts() { return analogReadMilliVolts(PIN_VBAT) * VBAT_RATIO / 1000.0f; }

// --- HX711 -------------------------------------------------------------------------------
static bool readRaw(int32_t &raw) {
    uint32_t t = millis();
    while (digitalRead(PIN_HX_DT) == HIGH) {
        if (millis() - t > 600) return false;
        delay(1);
    }
    uint32_t v = 0;
    noInterrupts();     // SCK high for more than 60 us would put the chip to sleep
    for (int i = 0; i < 25; i++) {      // 25 pulses: channel A, gain 128
        digitalWrite(PIN_HX_SCK, HIGH);
        delayMicroseconds(1);
        digitalWrite(PIN_HX_SCK, LOW);
        if (i < 24) v = (v << 1) | digitalRead(PIN_HX_DT);
        delayMicroseconds(1);
    }
    interrupts();
    raw = scale::signExtend24(v);
    return !scale::saturated(raw);
}

static bool weigh(int32_t &raw, size_t n = 10) {
    int32_t s[20];
    n = min(n, sizeof s / sizeof *s);
    for (size_t i = 0; i < n; i++)
        if (!readRaw(s[i])) return false;
    raw = scale::trimmedMean(s, n);
    return true;
}

// --- Power -------------------------------------------------------------------------------
static void peripherals(bool on) {
    if (on) {
        pinMode(PIN_PER_EN, OUTPUT);
        digitalWrite(PIN_PER_EN, LOW);
        pinMode(PIN_HX_SCK, OUTPUT);
        digitalWrite(PIN_HX_SCK, LOW);
        pinMode(PIN_HX_DT, INPUT);
        delay(500);     // HX711 settling time at 10 readings per second
    } else {
        if (oledOn) oled.setPowerSave(1);
        oledOn = false;
        Wire.end();
        // No pin may feed the unpowered boards. R3 holds the power switch off.
        for (int p : {PIN_SDA, PIN_SCL, PIN_HX_SCK, PIN_HX_DT, PIN_PER_EN}) pinMode(p, INPUT);
    }
}

[[noreturn]] static void sleepNow() {
    while (pressed(PIN_BTN_WEIGH) || pressed(PIN_BTN_TARE)) delay(20);
    if (WiFi.getMode() != WIFI_OFF) {
        mqtt.disconnect();
        WiFi.disconnect(true);
        WiFi.mode(WIFI_OFF);
    }
    peripherals(false);
    pinMode(PIN_RF_SWITCH, INPUT);
    pinMode(PIN_RF_SELECT, INPUT);
    esp_sleep_enable_ext1_wakeup((1ULL << PIN_BTN_WEIGH) | (1ULL << PIN_BTN_TARE), ESP_EXT1_WAKEUP_ANY_LOW);
    if (REPORT_MINUTES && WIFI_SSID[0]) esp_sleep_enable_timer_wakeup(REPORT_MINUTES * 60ULL * 1000000ULL);
    esp_deep_sleep_start();
    __builtin_unreachable();
}

// --- Display -----------------------------------------------------------------------------
static void text(const char *big, const char *small) {
    if (!oledOn) {
        Wire.begin(PIN_SDA, PIN_SCL);
        oled.begin();
        oledOn = true;
    }
    oled.clearBuffer();
    oled.setFont(u8g2_font_logisoso28_tf);
    oled.drawStr((128 - oled.getStrWidth(big)) / 2, 34, big);
    oled.setFont(u8g2_font_6x12_tf);
    oled.drawStr((128 - oled.getStrWidth(small)) / 2, 58, small);
    oled.sendBuffer();
}

static void showWeight(float grossGrams) {
    char a[16], b[32];
    float v = batteryVolts();
    snprintf(a, sizeof a, "%.0f g", scale::net(grossGrams, SPOOLS[spool]));
    if (usbPresent()) snprintf(b, sizeof b, "spool %.0f g  USB", SPOOLS[spool]);
    else snprintf(b, sizeof b, "spool %.0f g  %.1fV%s", SPOOLS[spool], v, v < VBAT_LOW ? " LOW" : "");
    text(a, b);
}

// --- Wifi and MQTT -----------------------------------------------------------------------
static bool online(uint32_t timeout) {
    if (!WIFI_SSID[0] || !MQTT_HOST[0]) return false;
    if (WiFi.getMode() == WIFI_OFF) {
        pinMode(PIN_RF_SWITCH, OUTPUT);
        digitalWrite(PIN_RF_SWITCH, LOW);
        pinMode(PIN_RF_SELECT, OUTPUT);
        digitalWrite(PIN_RF_SELECT, LOW);
        WiFi.mode(WIFI_STA);
        WiFi.begin(WIFI_SSID, WIFI_PASS);
        mqtt.setServer(MQTT_HOST, MQTT_PORT);
        mqtt.setSocketTimeout(3);
    }
    for (uint32_t t = millis(); WiFi.status() != WL_CONNECTED; delay(20))
        if (millis() - t >= timeout) return false;
    if (mqtt.connected()) return true;
    String id = "spoolscale-" + String(static_cast<uint32_t>(ESP.getEfuseMac() >> 16), HEX);
    return mqtt.connect(id.c_str(), MQTT_USER[0] ? MQTT_USER : nullptr, MQTT_PASS[0] ? MQTT_PASS : nullptr);
}

static void report(float grossGrams, uint32_t timeout) {
    char b[160];
    if (!scale::toJson(b, sizeof b, grossGrams, SPOOLS[spool], batteryVolts(), usbPresent())) return;
    Serial.println(b);
    if (online(timeout)) {
        mqtt.publish(MQTT_TOPIC, b, true);
        mqtt.loop();
        net.flush();
    }
}

// --- Buttons -----------------------------------------------------------------------------
static void save() {
    prefs.putInt("zero", cal.zero);
    prefs.putFloat("gpc", cal.gramsPerCount);
}

static void zero() {
    text("Zero", "keep the axle empty");
    int32_t raw;
    if (weigh(raw, 20)) {
        cal.zero = raw;
        save();
        text("OK", "zero saved");
    } else {
        text("Error", "check the wiring");
    }
    delay(1000);
}

static void calibrate() {
    char b[32];
    int32_t empty, known;
    text("Empty", "clear axle, press WEIGH");
    while (pressed(PIN_BTN_WEIGH) || pressed(PIN_BTN_TARE)) delay(20);
    uint32_t t = millis();
    auto wait = [&] {
        while (!pressed(PIN_BTN_WEIGH))
            if (delay(20), millis() - t > 60000) return false;
        while (pressed(PIN_BTN_WEIGH)) delay(20);
        delay(1500);    // let the axle stop swinging
        t = millis();
        return true;
    };
    bool ok = wait() && weigh(empty, 20);
    if (ok) {
        snprintf(b, sizeof b, "hang %.0f g, press WEIGH", CAL_GRAMS);
        text("Load", b);
        ok = wait() && weigh(known, 20) && scale::calibrate(empty, known, CAL_GRAMS, cal);
    }
    if (ok) save();
    text(ok ? "OK" : "Error", ok ? "calibration saved" : "not changed");
    delay(1500);
}

// Tare button: short = next empty spool weight, 2 s = zero. Both buttons for 2 s = calibrate.
// Returns true when something was pressed.
static bool buttons() {
    if (!pressed(PIN_BTN_WEIGH) && !pressed(PIN_BTN_TARE)) return false;
    bool a = false, b = false;
    uint32_t t = millis();
    while ((pressed(PIN_BTN_WEIGH) || pressed(PIN_BTN_TARE)) && millis() - t < 2000) {
        a |= pressed(PIN_BTN_WEIGH);
        b |= pressed(PIN_BTN_TARE);
        delay(10);
    }
    bool held = millis() - t >= 2000;
    if (a && b) {
        if (held) calibrate();
    } else if (b && held) {
        zero();
    } else if (b) {
        spool = (spool + 1) % (sizeof SPOOLS / sizeof *SPOOLS);
        prefs.putUChar("spool", spool);
    }
    while (pressed(PIN_BTN_WEIGH) || pressed(PIN_BTN_TARE)) delay(10);
    return true;
}

// Weighs and shows the result. Returns false when there is no valid weight to report.
static bool measure(float &grams, bool show) {
    int32_t raw;
    bool ok = weigh(raw);
    if (ok && cal.valid()) {
        grams = scale::gross(cal, raw);
        if (show) showWeight(grams);
        return true;
    }
    if (show) text(ok ? "Cal?" : "Error", ok ? "hold both buttons 2 s" : "check the wiring");
    return false;
}

void setup() {
    Serial.begin(115200);
    pinMode(PIN_BTN_WEIGH, INPUT);
    pinMode(PIN_BTN_TARE, INPUT);
    pinMode(PIN_USB, INPUT);
    prefs.begin("scale");
    cal.zero = prefs.getInt("zero", 0);
    cal.gramsPerCount = prefs.getFloat("gpc", 0);
    spool = prefs.getUChar("spool", 0) % (sizeof SPOOLS / sizeof *SPOOLS);
    peripherals(true);

    if (usbPresent()) return;   // loop() takes over
    float g;
    if (esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_TIMER) {
        if (measure(g, false)) report(g, WIFI_TIMEOUT_MS);
        sleepNow();
    }
    buttons();
    if (measure(g, true)) report(g, WIFI_TIMEOUT_MS);
    for (uint32_t t = millis(); millis() - t < SHOW_MS && !usbPresent();) {
        if (buttons()) {
            measure(g, true);
            t = millis();
        }
        delay(20);
    }
    if (!usbPresent()) sleepNow();
}

void loop() {
    static uint32_t last = 0;
    static bool first = true;
    if (!usbPresent()) sleepNow();
    if (buttons() || first || millis() - last >= USB_PERIOD_MS) {
        first = false;
        last = millis();
        float g;
        if (measure(g, true)) report(g, 0);     // never blocks on wifi, the next round tries again
    }
    mqtt.loop();
    delay(20);
}
