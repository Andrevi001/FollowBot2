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

    sensor.startContinuous();
    return true;
}

/**
 * Used to update last recorded distance
 */
void ToF::update() {
    distance_cm.store(
        sensor.readRangeContinuousMillimeters() / 10
    );
}

/**
 * Used to obtain next distance measurement
 */
uint16_t ToF::distance() {
    return distance_cm.load();
}