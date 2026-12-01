# IMPORTS
from machine import Pin, PWM
from random import randint
import neopixel
from time import sleep_ms, ticks_ms

# WIN LEDS
winsledp1 = [
    Pin(4, Pin.OUT),
    Pin(5, Pin.OUT),
    Pin(6, Pin.OUT),
]

winsledp2 = [
    Pin(1, Pin.OUT),
    Pin(2, Pin.OUT),
    Pin(42, Pin.OUT),
]

# PLAYER 1 BUTTONS
p1takka = [
    Pin(40, Pin.IN, Pin.PULL_UP),
]

p1takki2 = [
    Pin(41, Pin.IN, Pin.PULL_UP),
]

# PLAYER 2 BUTTONS
p2takka = [
    Pin(7, Pin.IN, Pin.PULL_UP),
]

p2takki2 = [
    Pin(8, Pin.IN, Pin.PULL_UP),
]

# NEOPIXEL
npscore = neopixel.NeoPixel(Pin(16, Pin.OUT), 12)

np = neopixel.NeoPixel(Pin(18, Pin.OUT), 60)

# SCORE SYSTEM


def show_score():
    for i in range(12):
        if i < rope:
            npscore[i] = (255, 0, 0)  # RED
        else:
            npscore[i] = (0, 0, 255)  # BLUE
    npscore.write()
