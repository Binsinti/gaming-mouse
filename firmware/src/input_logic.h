/* Button debounce and scroll-wheel decoding. No hardware access, so it can be
 * tested on a PC (see tests/test_input_logic.c). Call both once per ms.
 */
#ifndef INPUT_LOGIC_H
#define INPUT_LOGIC_H

#include <stdbool.h>
#include <stdint.h>

#define DEBOUNCE_MS 5

struct debounce {
	bool stable;
	uint8_t count;
};

/* Returns true when the settled state changes. */
static inline bool debounce_update(struct debounce *d, bool raw)
{
	if (raw == d->stable) {
		d->count = 0;
		return false;
	}
	if (++d->count < DEBOUNCE_MS) {
		return false;
	}
	d->stable = raw;
	d->count = 0;
	return true;
}

/* EC10E1220501: 12 pulses and 24 detents per turn. One pulse is 4 steps of the
 * A/B pattern, so one detent is 2 steps.
 */
#define QUAD_STEPS_PER_DETENT 2

struct quad {
	uint8_t prev;
	int8_t acc;
};

static inline void quad_init(struct quad *q, bool a, bool b)
{
	q->prev = (uint8_t)((a << 1) | b);
	q->acc = 0;
}

/* Returns +1 or -1 for each detent passed, otherwise 0. Contact bounce cancels
 * itself out, and impossible jumps (both signals changing) are ignored.
 */
static inline int quad_update(struct quad *q, bool a, bool b)
{
	static const int8_t step[16] = {
		0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0,
	};
	uint8_t now = (uint8_t)((a << 1) | b);

	q->acc += step[(q->prev << 2) | now];
	q->prev = now;

	if (q->acc >= QUAD_STEPS_PER_DETENT) {
		q->acc -= QUAD_STEPS_PER_DETENT;
		return 1;
	}
	if (q->acc <= -QUAD_STEPS_PER_DETENT) {
		q->acc += QUAD_STEPS_PER_DETENT;
		return -1;
	}
	return 0;
}

#endif
