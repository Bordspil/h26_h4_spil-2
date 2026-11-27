from machine import Pin, PWM
from random import randint
import neopixel
import random
from time import sleep_ms, ticks_ms

roundwinled = [
    Pin(15, Pin.OUT),
    Pin(16, Pin.OUT),
    Pin(17, Pin.OUT),
]

p1takka = [
    Pin(14, Pin.IN, Pin.PULL_UP),
    Pin(13, Pin.IN, Pin.PULL_UP),
]

p2takka = [
    Pin(14, Pin.IN, Pin.PULL_UP),
    Pin(13, Pin.IN, Pin.PULL_UP),
]
