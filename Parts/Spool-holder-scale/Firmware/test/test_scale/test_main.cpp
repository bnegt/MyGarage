#include <scale.h>
#include <string.h>
#include <unity.h>
using namespace scale;

void setUp() {}
void tearDown() {}

void sign_extension() {
    TEST_ASSERT_EQUAL_INT32(0, signExtend24(0));
    TEST_ASSERT_EQUAL_INT32(8388607, signExtend24(0x7FFFFF));
    TEST_ASSERT_EQUAL_INT32(-8388608, signExtend24(0x800000));
    TEST_ASSERT_EQUAL_INT32(-1, signExtend24(0xFFFFFF));
    TEST_ASSERT_TRUE(saturated(signExtend24(0x7FFFFF)));
    TEST_ASSERT_TRUE(saturated(signExtend24(0x800000)));
    TEST_ASSERT_FALSE(saturated(123456));
}

void mean_ignores_spikes() {
    int32_t s[] = {100, 102, 98, 100, 8000000, 101, 99, -8000000};
    TEST_ASSERT_INT32_WITHIN(1, 100, trimmedMean(s, 8));
    int32_t one[] = {7};
    TEST_ASSERT_EQUAL_INT32(7, trimmedMean(one, 1));
    TEST_ASSERT_EQUAL_INT32(0, trimmedMean(one, 0));
    int32_t big[] = {8000000, 8000000, 8000000, 8000000, 8000000, 8000000, 8000000, 8000000};
    TEST_ASSERT_EQUAL_INT32(8000000, trimmedMean(big, 8));
}

void two_point_calibration() {
    Calibration c;
    TEST_ASSERT_FALSE(c.valid());
    TEST_ASSERT_TRUE(calibrate(-20000, 180000, 500, c));
    TEST_ASSERT_TRUE(c.valid());
    TEST_ASSERT_FLOAT_WITHIN(0.01, 0, gross(c, -20000));
    TEST_ASSERT_FLOAT_WITHIN(0.01, 500, gross(c, 180000));
    TEST_ASSERT_FLOAT_WITHIN(0.01, 1250, gross(c, 480000));
}

void swapped_signal_wires_still_work() {
    Calibration c;
    TEST_ASSERT_TRUE(calibrate(1000, -199000, 500, c));
    TEST_ASSERT_FLOAT_WITHIN(0.01, 250, gross(c, -99000));
}

void bad_calibration_is_refused() {
    Calibration c{5, 0.5f};
    TEST_ASSERT_FALSE(calibrate(0, 10, 500, c));
    TEST_ASSERT_FALSE(calibrate(0, 100000, 0, c));
    TEST_ASSERT_EQUAL_INT32(5, c.zero);
    TEST_ASSERT_EQUAL_FLOAT(0.5f, c.gramsPerCount);
}

void net_is_never_negative() {
    TEST_ASSERT_EQUAL_FLOAT(800, net(1000, 200));
    TEST_ASSERT_EQUAL_FLOAT(0, net(3, 200));
}

void json() {
    char b[160];
    TEST_ASSERT_GREATER_THAN(0, toJson(b, sizeof b, 1050.04f, 200, 5.9f, false));
    TEST_ASSERT_EQUAL_STRING("{\"gross_g\":1050.0,\"net_g\":850.0,\"spool_g\":200,\"battery_v\":5.90,\"source\":\"battery\"}", b);
    toJson(b, sizeof b, 0, 0, 0.1f, true);
    TEST_ASSERT_NOT_NULL(strstr(b, "\"battery_v\":null,\"source\":\"usb\""));
    char tiny[10];
    TEST_ASSERT_EQUAL(0, toJson(tiny, sizeof tiny, 1, 1, 5, true));
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(sign_extension);
    RUN_TEST(mean_ignores_spikes);
    RUN_TEST(two_point_calibration);
    RUN_TEST(swapped_signal_wires_still_work);
    RUN_TEST(bad_calibration_is_refused);
    RUN_TEST(net_is_never_negative);
    RUN_TEST(json);
    return UNITY_END();
}
