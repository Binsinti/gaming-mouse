/* PC test for src/input_logic.h. Build with any C compiler:
 *   cc -I../src test_input_logic.c -o input_test && ./input_test
 */
#include <stdio.h>

#include "input_logic.h"

static int failures;

#define CHECK(cond) \
	do { \
		if (!(cond)) { \
			printf("FAIL line %d: %s\n", __LINE__, #cond); \
			failures++; \
		} \
	} while (0)

static int turn(struct quad *q, int *phase, int dir, int steps)
{
	static const int a[4] = {1, 1, 0, 0}, b[4] = {1, 0, 0, 1};
	int total = 0;

	for (int i = 0; i < steps; i++) {
		*phase = (*phase + dir + 4) % 4;
		total += quad_update(q, a[*phase], b[*phase]);
	}
	return total;
}

int main(void)
{
	struct debounce d = {0};
	int changes = 0;

	/* a 4 ms glitch is ignored, a real press is seen once */
	for (int i = 0; i < 4; i++) changes += debounce_update(&d, true);
	changes += debounce_update(&d, false);
	CHECK(changes == 0 && !d.stable);
	for (int i = 0; i < 50; i++) changes += debounce_update(&d, true);
	CHECK(changes == 1 && d.stable);
	/* bouncing release: one change only, after it settles */
	for (int i = 0; i < 20; i++) changes += debounce_update(&d, i % 2);
	CHECK(changes == 1 && d.stable);
	for (int i = 0; i < 10; i++) changes += debounce_update(&d, false);
	CHECK(changes == 2 && !d.stable);

	/* buttons are independent: one being held does not hide another */
	struct debounce left = {0}, right = {0};
	int clicks = 0;
	for (int i = 0; i < 40; i++) {
		debounce_update(&left, true);
		clicks += debounce_update(&right, (i / 10) % 2);
	}
	CHECK(left.stable && clicks == 3);

	/* one full turn is 48 steps = 24 detents, equal and opposite each way */
	struct quad q;
	int phase = 0;

	quad_init(&q, 1, 1);
	int one = turn(&q, &phase, 1, 48);
	int two = turn(&q, &phase, -1, 48);
	CHECK(one == 24 || one == -24);
	CHECK(two == -one);
	/* one signal bouncing next to a detent must not scroll */
	int bounce = 0;
	for (int i = 0; i < 101; i++) bounce += quad_update(&q, 1, i % 2);
	for (int i = 0; i < 3; i++) bounce += quad_update(&q, 1, 1);
	CHECK(bounce == 0 && q.acc == 0);
	/* turning halfway to the next detent and back must not scroll */
	phase = 0;
	quad_init(&q, 1, 1);
	CHECK(turn(&q, &phase, 1, 1) == 0 && turn(&q, &phase, -1, 1) == 0 && q.acc == 0);
	/* turning back after a detent gives one detent the other way, not two */
	one = turn(&q, &phase, 1, 2);
	two = turn(&q, &phase, -1, 2);
	CHECK((one == 1 || one == -1) && two == -one);
	/* a wheel that starts at the other resting position counts the same */
	phase = 2;
	quad_init(&q, 0, 0);
	CHECK(turn(&q, &phase, 1, 48) == 24 * one);
	/* a skipped reading loses that detent, but the next ones still count */
	quad_init(&q, 1, 1);
	CHECK(quad_update(&q, 0, 0) == 0);
	phase = 2;
	CHECK(turn(&q, &phase, 1, 4) == 2 * one);
	quad_init(&q, 1, 1);
	/* impossible jump is ignored */
	CHECK(quad_update(&q, 0, 0) == 0 && q.acc == 0);

	printf(failures ? "%d FAILED\n" : "all tests passed\n", failures);
	return failures != 0;
}
