#ifndef Config_H
#define Config_H

#include <Arduino.h>

//--------------------PINS-------------------//

//------------------PAN_TILT-------------------

constexpr uint8_t PAN = 26;
constexpr uint8_t TILT = 25;

//-------------------MOTORS--------------------

// Single standby
constexpr uint8_t STBY = 5;

// Single PWM
constexpr uint8_t PWM = 21;
constexpr uint8_t channel = 6;

// Motor A
constexpr uint8_t AIN1 = 4;  // brown
constexpr uint8_t AIN2 = 15; // purple

// Motor B
constexpr uint8_t BIN1 = 18; // grey
constexpr uint8_t BIN2 = 19; // white

//-------------------ToF-----------------------

constexpr uint8_t ToFSDA = 23;
constexpr uint8_t ToFSCL = 22;

//------------GLOBAL VARIABLES---------------//

constexpr uint8_t Pan_center = 85;
constexpr uint8_t Tilt_center = 30;

#endif