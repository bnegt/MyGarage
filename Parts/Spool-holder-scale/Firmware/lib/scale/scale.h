// Weighing maths without hardware, so it can be tested on a computer.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>

namespace scale {

struct Calibration {
    int32_t zero = 0;           // raw reading with an empty axle
    float gramsPerCount = 0;    // 0 = not calibrated
    bool valid() const { return std::isfinite(gramsPerCount) && gramsPerCount != 0; }
};

// The HX711 sends 24 bits, two's complement.
inline int32_t signExtend24(uint32_t v) {
    v &= 0xFFFFFF;
    return (v & 0x800000) ? static_cast<int32_t>(v) - 0x1000000 : static_cast<int32_t>(v);
}

// 0x7FFFFF and 0x800000 mean the input is out of range, usually a loose wire.
inline bool saturated(int32_t raw) { return raw >= 0x7FFFFF || raw <= -0x800000; }

// Mean of the middle half of the samples. Sorts them in place.
inline int32_t trimmedMean(int32_t *s, size_t n) {
    if (n == 0) return 0;
    std::sort(s, s + n);
    size_t cut = n / 4;
    int64_t sum = 0;
    for (size_t i = cut; i < n - cut; i++) sum += s[i];
    return static_cast<int32_t>(sum / static_cast<int64_t>(n - 2 * cut));
}

// Two points: empty axle and a known weight. Refuses a step too small to be a real weight.
inline bool calibrate(int32_t rawZero, int32_t rawKnown, float grams, Calibration &out) {
    int64_t step = static_cast<int64_t>(rawKnown) - rawZero;
    if (!(grams > 0) || std::llabs(step) < 1000) return false;
    out = {rawZero, grams / static_cast<float>(step)};
    return true;
}

inline float gross(const Calibration &c, int32_t raw) {
    return static_cast<float>(static_cast<int64_t>(raw) - c.zero) * c.gramsPerCount;
}

// Filament left. Never negative, so an empty axle shows 0.
inline float net(float grossGrams, float spoolGrams) { return std::max(0.0f, grossGrams - spoolGrams); }

// Returns the length, or 0 if the buffer is too small. Batteries read near 0 V when none are fitted.
inline size_t toJson(char *buf, size_t size, float grossGrams, float spoolGrams, float volts, bool usb) {
    char bat[16] = "null";
    if (volts > 2.0f) std::snprintf(bat, sizeof bat, "%.2f", static_cast<double>(volts));
    int n = std::snprintf(buf, size, "{\"gross_g\":%.1f,\"net_g\":%.1f,\"spool_g\":%.0f,\"battery_v\":%s,\"source\":\"%s\"}",
                          static_cast<double>(grossGrams), static_cast<double>(net(grossGrams, spoolGrams)),
                          static_cast<double>(spoolGrams), bat, usb ? "usb" : "battery");
    return n > 0 && static_cast<size_t>(n) < size ? static_cast<size_t>(n) : 0;
}

}  // namespace scale
