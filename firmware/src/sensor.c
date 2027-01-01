/* PAW3395 communication test. It only reads registers and never writes any.
 *
 * Bus timing comes from section 2.4 of the PixArt product brief. That PDF leaves
 * out the register chapters, so the two register addresses, the ID values and
 * the SPI mode below are UNVERIFIED: they are the commonly used PAW3395 values,
 * not taken from a PixArt document. Check them against the full datasheet.
 */
#include <zephyr/device.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/spi.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>

#include "sensor.h"

#define REG_PRODUCT_ID     0x00
#define REG_INV_PRODUCT_ID 0x5F
#define EXPECTED_ID        0x51
#define EXPECTED_INV_ID    0xAE

#define USER_NODE DT_PATH(zephyr_user)

static const struct gpio_dt_spec ncs = GPIO_DT_SPEC_GET(USER_NODE, sensor_ncs_gpios);
static const struct gpio_dt_spec nreset = GPIO_DT_SPEC_GET(USER_NODE, sensor_nreset_gpios);
static const struct gpio_dt_spec motion = GPIO_DT_SPEC_GET(USER_NODE, sensor_motion_gpios);
static const struct device *const bus = DEVICE_DT_GET(DT_NODELABEL(spi1));

/* Mode 3 at 1 MHz. The sensor allows 10 MHz; slower is safer for a first test. */
static const struct spi_config cfg = {
	.frequency = 1000000,
	.operation = SPI_OP_MODE_MASTER | SPI_WORD_SET(8) | SPI_TRANSFER_MSB |
		     SPI_MODE_CPOL | SPI_MODE_CPHA,
};

static int read_reg(uint8_t reg, uint8_t *val)
{
	uint8_t addr = reg & 0x7F; /* top bit clear = read */
	struct spi_buf tx = {.buf = &addr, .len = 1};
	struct spi_buf rx = {.buf = val, .len = 1};
	struct spi_buf_set txs = {.buffers = &tx, .count = 1};
	struct spi_buf_set rxs = {.buffers = &rx, .count = 1};
	int err;

	gpio_pin_set_dt(&ncs, 1);
	k_busy_wait(1); /* tNCS-SCLK: 120 ns */
	err = spi_write(bus, &cfg, &txs);
	k_busy_wait(5); /* tSRAD: 2 us */
	if (!err) {
		err = spi_read(bus, &cfg, &rxs);
	}
	k_busy_wait(1); /* tSCLK-NCS: 120 ns */
	gpio_pin_set_dt(&ncs, 0);
	k_busy_wait(5); /* tSRR and MISO release */
	return err;
}

int sensor_init(void)
{
	if (!gpio_is_ready_dt(&ncs) || !device_is_ready(bus)) {
		return -ENODEV;
	}
	/* NRESET must always be driven, never left floating. */
	int err = gpio_pin_configure_dt(&nreset, GPIO_OUTPUT_ACTIVE);

	err = err ? err : gpio_pin_configure_dt(&ncs, GPIO_OUTPUT_INACTIVE);
	return err ? err : gpio_pin_configure_dt(&motion, GPIO_INPUT);
}

int sensor_motion_level(void)
{
	return gpio_pin_get_dt(&motion);
}

void sensor_test(void)
{
	uint8_t id = 0, inv = 0;

	gpio_pin_set_dt(&nreset, 1);
	k_msleep(10);
	gpio_pin_set_dt(&nreset, 0);
	k_msleep(50);

	int err = read_reg(REG_PRODUCT_ID, &id);

	err = err ? err : read_reg(REG_INV_PRODUCT_ID, &inv);
	if (err) {
		printk("SENSOR  FAIL  SPI error %d\n", err);
		return;
	}

	printk("SENSOR  read ID 0x%02X, inverse 0x%02X (expected 0x%02X, 0x%02X)\n", id, inv,
	       EXPECTED_ID, EXPECTED_INV_ID);
	if (id == EXPECTED_ID && inv == EXPECTED_INV_ID) {
		printk("SENSOR  PASS\n");
	} else if ((id == 0xFF && inv == 0xFF) || (id == 0x00 && inv == 0x00)) {
		printk("SENSOR  FAIL  no answer: check 1.9 V, 3.0 V, NRESET and soldering\n");
	} else if ((uint8_t)~id == inv) {
		printk("SENSOR  CHECK  it answers, but the ID is not the expected one\n");
	} else {
		printk("SENSOR  FAIL  bad data: check SCLK, MOSI, MISO and nCS\n");
	}
}
