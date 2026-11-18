#include "ToF.h"
#include "pins.h"
#include "Wire.h"
#include "VL53L0X.h"

/**
 * Used to obtain Singleton instance
 */
ToF& ToF::getInstance() {
    static ToF instance;
    return instance;
}

/**
 * Used to initialize Singleton instance
 */
bool ToF::begin() {
    Wire.begin(ToFSDA, ToFSCL);

    if (!sensor.init()) {
        return false;
    }

    sensor.setTimeout(100);

    sensor.setSignalRateLimit(0.1);

    sensor.setVcselPulsePeriod(
        VL53L0X::VcselPeriodPreRange, 18
    );

    sensor.setVcselPulsePeriod(
        VL53L0X::VcselPeriodFinalRange, 14
    );

    sensor.setMeasurementTimingBudget(50000);

    sensor.startContinuous();
    return true;
}

/**
 * Used to update last recorded distance
 */
void ToF::update() {
    uint16_t distance = sensor.readRangeContinuousMillimeters() / 10;

    if (distance != 819) {
        distance_cm.store(distance);
    }
}

/**
 * Used to obtain next distance measurement
 */
uint16_t ToF::distance() {
    return distance_cm.load();
}