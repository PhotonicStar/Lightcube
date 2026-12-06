from machine import Pin
import neopixel
import random
import time

DATA_PINS = ("PA8", "PD0", "PD2")
BUTTON_PIN = "PB1"
PIXELS_PER_RING = 12
PIXEL_COLOR = (255, 100, 15)
OFF_COLOR = (0, 0, 0)
FADE_STEPS = 30
FADE_STEP_MS = 100
HOLD_TIME_MS = 5000
FLICKER_DURATION_MS = 6000
DIM_BRIGHTNESS = 51
FLICKER_ON_MIN_MS = (25, 40, 30)
FLICKER_ON_MAX_MS = (55, 90, 120)
FLICKER_OFF_START_MIN_MS = (30, 80, 140)
FLICKER_OFF_END_MIN_MS = (180, 300, 450)
FLICKER_OFF_START_MAX_MS = (120, 220, 350)
FLICKER_OFF_END_MAX_MS = (480, 650, 850)

green_led = Pin("PD12", Pin.OUT)
green_led.on()

rings = []
for data_pin in DATA_PINS:
    ring = neopixel.NeoPixel(Pin(data_pin), PIXELS_PER_RING)
    ring.fill(OFF_COLOR)
    ring.write()
    rings.append(ring)

blue_led = Pin("PD15", Pin.OUT)
blue_led.on()

button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)


def set_ring_color(ring, color):
    ring.fill(color)
    ring.write()


def button_is_pressed():
    if button.value() == 0:
        time.sleep_ms(20)
        return button.value() == 0
    return False


def set_all_rings_brightness(brightness):
    color = tuple(channel * brightness // 255 for channel in PIXEL_COLOR)
    for ring in rings:
        set_ring_color(ring, color)


def run_fade():
    for step in range(1, FADE_STEPS + 1):
        brightness = 255 - ((255 - DIM_BRIGHTNESS) * step // FADE_STEPS)
        set_all_rings_brightness(brightness)
        time.sleep_ms(FADE_STEP_MS)


def run_independent_flicker():
    flicker_start = time.ticks_ms()
    ring_is_on = [False] * len(rings)
    next_toggle = [
        time.ticks_add(flicker_start, random.randint(0, 250))
        for _ in rings
    ]

    while time.ticks_diff(time.ticks_ms(), flicker_start) < FLICKER_DURATION_MS:
        now = time.ticks_ms()
        elapsed_ms = time.ticks_diff(now, flicker_start)
        progress = elapsed_ms * 100 // FLICKER_DURATION_MS
        base_brightness = DIM_BRIGHTNESS * (
            FLICKER_DURATION_MS - elapsed_ms
        ) // FLICKER_DURATION_MS

        for index, ring in enumerate(rings):
            if time.ticks_diff(now, next_toggle[index]) < 0:
                continue

            if ring_is_on[index]:
                set_ring_color(ring, OFF_COLOR)
                ring_is_on[index] = False
                min_off_ms = FLICKER_OFF_START_MIN_MS[index] + (
                    (FLICKER_OFF_END_MIN_MS[index] - FLICKER_OFF_START_MIN_MS[index])
                    * progress
                    // 100
                )
                max_off_ms = FLICKER_OFF_START_MAX_MS[index] + (
                    (FLICKER_OFF_END_MAX_MS[index] - FLICKER_OFF_START_MAX_MS[index])
                    * progress
                    // 100
                )
                next_toggle[index] = time.ticks_add(
                    now,
                    random.randint(min_off_ms, max_off_ms),
                )
                continue

            brightness = base_brightness * random.randint(60, 100) // 100
            color = tuple(
                channel * brightness // 255
                for channel in PIXEL_COLOR
            )
            set_ring_color(ring, color)
            ring_is_on[index] = True
            next_toggle[index] = time.ticks_add(
                now,
                random.randint(
                    FLICKER_ON_MIN_MS[index],
                    FLICKER_ON_MAX_MS[index],
                ),
            )

        time.sleep_ms(10)

    for ring in rings:
        set_ring_color(ring, OFF_COLOR)


def run_light_sequence():
    for ring_index, ring in enumerate(rings):
        set_ring_color(ring, PIXEL_COLOR)
        if ring_index < len(rings) - 1:
            time.sleep_ms(1000)

    time.sleep_ms(HOLD_TIME_MS)
    run_fade()
    run_independent_flicker()


last_pressed = False
while True:
    pressed = button_is_pressed()
    if pressed and not last_pressed:
        run_light_sequence()
        last_pressed = button_is_pressed()
    else:
        last_pressed = pressed
    time.sleep_ms(5)
