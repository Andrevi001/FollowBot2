#include "ToF.h"
#include "config.h"
#include "Wire.h"
#include "VL53L0X.h"
#include "cmath"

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
 * Used to update last recorded distance projecting the measurement on the horizontal axis according to the given angle.
 * 
 * @param angle of measurement in degrees.
 */
void ToF::update(int16_t angle) {

    uint16_t distance = sensor.readRangeContinuousMillimeters();
    

    if (distance != 8190 && distance != 8191) {
        distance_cm.store(lround((distance * cos(angle * PI / 180.0f)) / 10));
    }
}

/**
 * Used to obtain next distance measurement
 */
uint16_t ToF::distance() {
    return distance_cm.load();
}