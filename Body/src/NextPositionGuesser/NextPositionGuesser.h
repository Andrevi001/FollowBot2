#ifndef NEXT_POSITION_GUESSER_H
#define NEXT_POSITION_GUESSER_H

#include <Arduino.h>
#include "CircularList/CircularList.h"

/**
 * Class built to guess the next position of the target based on previous positions.
 */
struct NextPositionGuesser {
    private:
    CircularList panValues;
    CircularList tiltValues;

    int16_t weightedAverage(const int16_t* valori);

    public:
    void addValues(int16_t pan, int16_t tilt);
    void guess(int16_t& predictedPan, int16_t& predictedTilt);
};

#endif