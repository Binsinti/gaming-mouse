#ifndef SENSOR_H
#define SENSOR_H

/* Set up the sensor pins and hold it in reset. Returns 0 on success. */
int sensor_init(void);

/* Reset the sensor, read its ID registers and print the result. */
void sensor_test(void);

/* Raw level of the MOTION pin (0 or 1). */
int sensor_motion_level(void);

#endif
