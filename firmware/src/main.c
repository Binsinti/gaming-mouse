/* GAMING-MOUSE-V1 hardware test.
 *
 * Prints button, wheel, sensor and battery results to a serial port over USB-C.
 * It does not act as a mouse, so it will not move the cursor or click.
 */
#include <zephyr/device.h>
#include <zephyr/drivers/adc.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/uart.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <zephyr/usb/usb_device.h>

#include "input_logic.h"
#include "sensor.h"

#define USER_NODE DT_PATH(zephyr_user)
#define KEYS_NODE DT_NODELABEL(keys)

#define KEY_SPEC(node)  GPIO_DT_SPEC_GET(node, gpios),
#define KEY_LABEL(node) DT_PROP(node, label),

static const struct gpio_dt_spec keys[] = {DT_FOREACH_CHILD(KEYS_NODE, KEY_SPEC)};
static const char *const key_names[] = {DT_FOREACH_CHILD(KEYS_NODE, KEY_LABEL)};
static const struct gpio_dt_spec enc_a = GPIO_DT_SPEC_GET(USER_NODE, enc_a_gpios);
static const struct gpio_dt_spec enc_b = GPIO_DT_SPEC_GET(USER_NODE, enc_b_gpios);
static const struct adc_dt_spec vbat = ADC_DT_SPEC_GET(USER_NODE);
static const struct device *const console = DEVICE_DT_GET(DT_CHOSEN(zephyr_console));

enum event_type {
	EV_KEY,
	EV_WHEEL,
};

struct event {
	uint8_t type;
	uint8_t key;
	int8_t value;
};

K_MSGQ_DEFINE(events, sizeof(struct event), 64, 1);

static struct debounce key_state[ARRAY_SIZE(keys)];
static struct quad wheel;

/* Runs every 1 ms from the timer interrupt. */
static void scan(struct k_timer *timer)
{
	ARG_UNUSED(timer);

	for (size_t i = 0; i < ARRAY_SIZE(keys); i++) {
		if (debounce_update(&key_state[i], gpio_pin_get_dt(&keys[i]) > 0)) {
			struct event ev = {EV_KEY, (uint8_t)i, key_state[i].stable};

			(void)k_msgq_put(&events, &ev, K_NO_WAIT);
		}
	}

	int step = quad_update(&wheel, gpio_pin_get_dt(&enc_a) > 0, gpio_pin_get_dt(&enc_b) > 0);

	if (step) {
		struct event ev = {EV_WHEEL, 0, (int8_t)step};

		(void)k_msgq_put(&events, &ev, K_NO_WAIT);
	}
}

K_TIMER_DEFINE(scan_timer, scan, NULL);

static int inputs_init(void)
{
	for (size_t i = 0; i < ARRAY_SIZE(keys); i++) {
		int err = gpio_pin_configure_dt(&keys[i], GPIO_INPUT);

		if (err) {
			return err;
		}
	}

	int err = gpio_pin_configure_dt(&enc_a, GPIO_INPUT);

	err = err ? err : gpio_pin_configure_dt(&enc_b, GPIO_INPUT);
	k_msleep(1); /* let the pull-ups settle */
	quad_init(&wheel, gpio_pin_get_dt(&enc_a) > 0, gpio_pin_get_dt(&enc_b) > 0);
	return err;
}

static void battery_test(void)
{
	int16_t sample = 0;
	struct adc_sequence seq = {.buffer = &sample, .buffer_size = sizeof(sample)};
	int32_t mv;
	int err = adc_sequence_init_dt(&vbat, &seq);

	err = err ? err : adc_read_dt(&vbat, &seq);
	if (err) {
		printk("BATTERY FAIL  ADC error %d\n", err);
		return;
	}
	mv = sample;
	err = adc_raw_to_millivolts_dt(&vbat, &mv);
	if (err) {
		printk("BATTERY FAIL  conversion error %d\n", err);
		return;
	}
	/* R7 = 1M on top, R8 = 2M below: battery = pin voltage x 3/2 */
	printk("BATTERY about %d mV (compare with a multimeter)\n", (int)(mv * 3 / 2));
}

static void banner(void)
{
	printk("\n=== GAMING-MOUSE-V1 hardware test ===\n");
	sensor_test();
	battery_test();
	for (size_t i = 0; i < ARRAY_SIZE(keys); i++) {
		if (key_state[i].stable) {
			printk("WARNING %s is already pressed: stuck or shorted?\n", key_names[i]);
		}
	}
	printk("Press each button and turn the wheel. Keys: s = sensor, b = battery, h = all\n");
}

int main(void)
{
	bool connected = false;
	int position = 0;
	int motion = -1;
	int sensor_err = sensor_init();
	int input_err = inputs_init();
	int adc_err = adc_is_ready_dt(&vbat) ? adc_channel_setup_dt(&vbat) : -ENODEV;

	if (usb_enable(NULL)) {
		return 0;
	}
	k_timer_start(&scan_timer, K_MSEC(1), K_MSEC(1));

	while (1) {
		struct event ev;
		uint32_t dtr = 0;
		unsigned char c;

		(void)uart_line_ctrl_get(console, UART_LINE_CTRL_DTR, &dtr);
		if (dtr && !connected) {
			k_msleep(200); /* give the terminal time to start listening */
			if (sensor_err || input_err || adc_err) {
				printk("SETUP   FAIL  sensor %d, inputs %d, adc %d\n", sensor_err,
				       input_err, adc_err);
			}
			banner();
		}
		connected = dtr != 0;

		while (k_msgq_get(&events, &ev, K_MSEC(20)) == 0) {
			if (ev.type == EV_KEY) {
				printk("BUTTON  %s %s\n", key_names[ev.key],
				       ev.value ? "pressed" : "released");
			} else {
				position += ev.value;
				printk("WHEEL   %+d (total %d)\n", ev.value, position);
			}
		}

		int level = sensor_motion_level();

		if (level != motion) {
			motion = level;
			printk("SENSOR  MOTION pin is now %s\n", level ? "high" : "low");
		}

		if (uart_poll_in(console, &c) == 0) {
			if (c == 's') {
				sensor_test();
			} else if (c == 'b') {
				battery_test();
			} else if (c == 'h') {
				banner();
			}
		}
	}
}
