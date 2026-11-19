 #ifndef ToF_H
#define ToF_H

#include <Arduino.h>
#include "atomic"
#include "VL53L0X.h"

/**
 * Singleton class designed to manage the ToF system.
 */
class ToF {
    private:
        std::atomic<uint16_t> distance_cm{0};
        VL53L0X sensor;

        ToF() = default;

        ToF(const ToF&) = delete;
        ToF& operator=(const ToF&) = delete;

    public:
        static ToF& getInstance();

        bool begin();
        void update(int16_t angle);
        uint16_t distance();
};

#endif