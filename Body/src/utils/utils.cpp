#include <Arduino.h>
#include "utils.h"
#include "motors/motors.h"
#include "Pan_Tilt/Pan_Tilt.h"
#include "MotionState/MotionState.h"
#include "config.h"
#include "ToF/ToF.h"

updateData data;
Pan_Tilt& pt = Pan_Tilt::getInstance();
NextPositionGuesser guesser;
MotionState& state = MotionState::getInstance();

bool approach = false;
bool recede = false;
bool newData = false;

/** 
 * Used to read the data sent by the center of processing through Serial2.
 * The data is read in blocks of 3 bytes, to be then saved in the updateData structure. 
 */
void readUpdate() {
    while (Serial2.available() >= 5) {
        uint8_t sync_byte = Serial2.read();
        if (sync_byte == 170) {
            data.header = Serial2.read();
            data.pan_next = Serial2.read();
            data.tilt_next = Serial2.read();
            uint8_t checksum = Serial2.read();
            Serial.printf("header : %d, pan : %d, tilt : %d checksum : %d\n", data.header, data.pan_next, data.tilt_next, checksum);

            uint8_t compare_sum = (data.header + data.pan_next + data.tilt_next) % 256;

            if (checksum == compare_sum) {
                if (data.header == 83) {
                    pt.centerFov();
                } else {
                    newData = true;
                }
            } else {
                newData = false;
            }
        }
    }
}

/** 
 * used to align the rover's body and camera. 
 * if limSx is exceeded and header is 70, the body will turn counterclockwise, 
 * if limDx is exceeded and header is 70, the body will turn clockwise.
 * 
 * @param limSx left side limit for the value of pan
 * @param limDx right side limit for the value of pan 
 */
void alignCameraAndBody(uint8_t limSx, uint8_t limDx) {
    if (pt.getPan() > limSx && data.header == 70) {
        SxRotation();
    } else if (pt.getPan() < limDx && data.header == 70) {
        DxRotation();
    } else {
        Stop();
    }
}

/** 
 * Used to decide if to approach or recede from the target.
 * The movement is perpendicular to the target.
 * The rover will approach if the distance is over 160cm, it will recede if the distance is between 20cm and 100cm.
 */
void FwBw() {
    if (approach) {
        if (pt.getPan() > 100 || pt.getPan() < 70) {
            alignCameraAndBody(100, 70);
            return;
        }
        Forward();
    } else if (recede) {
        if (pt.getPan() > 100 || pt.getPan() < 70) {
            alignCameraAndBody(100, 70);
            return;
        }
        Backward();
    }
}

/** 
 * Used to coordinate the rover's movements (Pan/Tilt and wheels) using MotionState.
 */
void react() {

    if (newData) {
        pt.updateServos(data.pan_next, data.tilt_next);
        newData = false;
    }
    
    if (state.state() == TOWER) {
        //alignCameraAndBody(150,20);
    }

    uint16_t distance = ToF::getInstance().distance();
    
    approach = distance > MaxDistanceCm && data.header == 70;
    recede = distance < MinDistanceCm && distance > 20 && data.header == 70;

    
    if (approach || recede) {
        //FwBw();
        state.rover();
    } else if (state.state() == ROVER) {
        Stop();
        state.tower();
    }
}

/**
 * Wrapping utils.readUpdate() for FreeRTOS use.
 */
void taskReadUpdate(void *parameter) {
    while(true) {
        readUpdate();
        vTaskDelay(pdMS_TO_TICKS(2));
    }
}

/**
 * Wrapping ToF::getInstance().update() for FreeRTOS use.
 */
void taskToFUpdate(void *parameter) {
    while (true){
        ToF::getInstance().update(Pan_Tilt::getInstance().getTilt() - (Tilt_center + 45) );
        vTaskDelay(pdMS_TO_TICKS(1));
    }
}

/**
 * Wrapping utils.react() for FreeRTOS use.
 */
void taskReact(void *parameter) {
    while (true){
        react();
        vTaskDelay(pdMS_TO_TICKS(1));
    }
}