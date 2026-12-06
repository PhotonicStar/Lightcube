from machine import Pin
#import neopixel

DATA_PIN = "PA8"
LED_COUNT = 12

green_led = Pin("PD12", Pin.OUT)
green_led.on()

#ring = neopixel.NeoPixel(Pin(DATA_PIN), LED_COUNT)
#ring.fill((50, 0, 0))
#ring.write()

blue_led = Pin("PD15", Pin.OUT)
blue_led.on()
