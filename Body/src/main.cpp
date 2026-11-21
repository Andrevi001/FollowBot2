#include <Arduino.h>
#include "utils/utils.h"
#include "Pan_Tilt/Pan_Tilt.h"
#include "config.h"
#include "ToF/ToF.h"
#include "freertos/task.h"

void setup() {
    //Serial communication
    Serial.begin(115200);
    Serial2.begin(115200, SERIAL_8N1, 16, 17);

    //initializing Pan_Tilt
    Pan_Tilt::getInstance().begin();

    //initializing ToF
    bool ToFInit = ToF::getInstance().begin();

    //initializing wheel control pins
    pinMode(STBY, OUTPUT);
    pinMode(AIN1,OUTPUT);
    pinMode(AIN2,OUTPUT);
    pinMode(BIN1,OUTPUT);
    pinMode(BIN2,OUTPUT);

    //Speed controll pin(PWM)
    ledcSetup(channel, 20000, 8);
    ledcAttachPin(PWM, channel);
    ledcWrite(channel, 55);

    //STBY always HIGH
    digitalWrite(STBY, HIGH);

    //Starting message.
    if (!ToFInit) {
        Serial.println("Initialization failed");
        return;
    }

    xTaskCreate(
    taskReadUpdate,
    "readUpdate",
    4096,
    nullptr,
    1,
    nullptr
    );

    xTaskCreate(
    taskToFUpdate,
    "ToFUpdate",
    4096,
    nullptr,
    1,
    nullptr
    );

    xTaskCreate(
    taskReact,
    "react",
    4096,
    nullptr,
    1,
    nullptr
    );

    Serial.println("Ready!");
}

void loop() {
}