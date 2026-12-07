from machine import Pin
from time import sleep_ms
import neopixel
import time
import random
from buzzer_music import music


# Wires
win_leds = [
    [Pin(4, Pin.OUT), Pin(5, Pin.OUT), Pin(6, Pin.OUT)],
    [Pin(1, Pin.OUT), Pin(2, Pin.OUT), Pin(42, Pin.OUT)]
]


big_buttons = [Pin(40, Pin.IN, Pin.PULL_UP), Pin(7, Pin.IN, Pin.PULL_UP)]
small_buttons = [Pin(41, Pin.IN, Pin.PULL_UP), Pin(8, Pin.IN, Pin.PULL_UP)]


np = neopixel.NeoPixel(Pin(18, Pin.OUT), 60)
npscore = neopixel.NeoPixel(Pin(16, Pin.OUT), 11)


# Color
RED = [255, 0, 0]
BLUE = [0, 0, 255]
PURPLE = [255, 0, 255]
WHITE = [255, 255, 255]
YELLOW = [255, 255, 0]
OFF = [0, 0, 0]


colours = [RED, BLUE]


# Musik
BUZZER_PIN = 17   # The pin the buzzer is connected to
SOUND_TEMPO = 3   # Lower = faster, higher = slower

# Songs from onlinesequencer.net (time, note, length, instrument)
START_SONG = '0 C6 4 13;4 F6 4 13;8 A6 4 13'
HIT_SONG = '0 A6 4 13'
VICTORY_SONG = '0 C6 1 57;2 C6 1 57;4 C6 1 57;6 C6 6 57;12 G#5 6 57;18 A#5 6 57;24 C6 4 57;28 A#5 2 57;30 C6 18 57'


buzzer = Pin(BUZZER_PIN)
sound = None
last_sound_tick = 0


# Starts a sound without stopping the game. Stops the sound that was playing before.
def play(song):
    global sound
    if not song:
        return
    if sound:
        sound.stop()
    sound = music(song, looping=False, tempo=SOUND_TEMPO, pins=[buzzer])


# Has to run all the time. Moves the music forward every 40 ms.
def update_sound():
    global sound, last_sound_tick
    if sound and time.ticks_diff(time.ticks_ms(), last_sound_tick) >= 40:
        last_sound_tick = time.ticks_ms()
        if not sound.tick():
            sound = None


# Plays the whole sound and waits until it is done.
def play_and_wait(song):
    play(song)
    while sound:
        update_sound()
        time.sleep_ms(1)


# Same as time.sleep_ms but the music keeps playing, so the buzzer doesn't get stuck on one note.
def wait_ms(ms):
    start = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), start) < ms:
        update_sound()
        time.sleep_ms(1)


# GAME Stuff!!!
start_speed = 140
minimum_speed = 40
speed_increase = 20


streak_limit = 5
penalty_time = 500
debounce = 20


yellow_chance = 10
yellow_interval = 1000


maximum_score = 10
wins_required = 2
round_pause = 1000


# Game Rounds and such
new_game = True
new_round = True


round_wins = [0, 0]
white_targets = [[], []]


# Start sound when the board is turned on
play_and_wait(START_SONG)


# MAIN GAME!
while True:


    # Reset full game
    if new_game:
        round_wins = [0, 0]
        white_targets = [[], []]


        for p in range(2):
            for i in range(3):
                win_leds[p][i].value(0)


        new_round = True


    # Reset for a new round
    if new_round:
        positions = [0, 30]
        speeds = [start_speed, start_speed]
        lengths = [2, 2]
        streaks = [0, 0]


        locked = [False, False]
        lock_start = [0, 0]


        yellow_position = -1
        score = 5


        # This checks where the players are
        player_leds = [[], []]
        for p in range(2):
            for i in range(lengths[p]):
                led = (positions[p] - i) % 60
                player_leds[p].append(led)


        # White points
        if new_game:
            for target in range(2):
                other_target = white_targets[1 - target]


                occupied = (player_leds[0] + player_leds[1] + other_target)


                for led in other_target:
                    occupied.append((led - 1) % 60)
                    occupied.append((led + 1) % 60)


                available = []
                for i in range(60):
                    if i not in occupied and (i + 1) % 60 not in occupied:
                        available.append(i)


                position = random.choice(available)
                white_targets[target] = [position, (position + 1) % 60]


        # Change score so it resets
        for i in range(maximum_score):
            if i < score:
                npscore[i] = RED
            else:
                npscore[i] = BLUE


        npscore[10] = OFF
        npscore.write()


        # A little start for the game just blinking lights
        for i in range(3):
            np.fill(WHITE)
            np.write()
            sleep_ms(500)


            np.fill(OFF)
            np.write()
            sleep_ms(500)


        # Makes the players and white points.
        np.fill(OFF)


        for target in white_targets[0] + white_targets[1]:
            np[target] = WHITE


        for p in range(2):
        # Also Makes players Purple when overlapping.
            for led in player_leds[p]:
                if p == 1 and np[led] == RED:
                    np[led] = PURPLE
                else:
                    np[led] = colours[p]


        np.write()


        # Makes everything go back to 0. Helps with debouncing the big and small button so you don't get million points
        # Chat gpt helped a lot for this one…
        now = time.ticks_ms()


        last_move = [now, now]
        last_yellow = now


        last_big = [big_buttons[0].value(), big_buttons[1].value()]
        last_small = [small_buttons[0].value(), small_buttons[1].value()]


        last_big_press = [now, now]
        last_small_press = [now, now]


        new_game = False
        new_round = False


    now = time.ticks_ms()
    update_sound()


    # Moving the players and penalty. The penalty is going slower and losing a streek.
    # \\\\/ This helps so you don't have to make code for both players
    for p in range(2):


        if locked[p]:
            if time.ticks_diff(now, lock_start[p]) >= penalty_time:
                locked[p] = False


        if time.ticks_diff(now, last_move[p]) >= speeds[p]:
            last_move[p] = now
            positions[p] = (positions[p] + 1) % 60


    # Just checks for the players position
    player_leds = [[], []]
    for p in range(2):
        for i in range(lengths[p]):
            led = (positions[p] - i) % 60
            player_leds[p].append(led)


    # Sees if any player is on the white points.
    hit_targets = [-1, -1]


    for p in range(2):
        for target in range(2):
            for i in player_leds[p]:
                if i in white_targets[target]:
                    hit_targets[p] = target
                    break
            if hit_targets[p] != -1:
                break


    # Makes Yellow random every 1 second 10% chance
    if time.ticks_diff(now, last_yellow) >= yellow_interval:
        last_yellow = now


        if yellow_position == -1:
            if random.randint(1, 100) <= yellow_chance:


                occupied = (white_targets[0] + white_targets[1] + player_leds[0] + player_leds[1])


                available = []
                for i in range(60):
                    if i not in occupied:
                        available.append(i)


                if available:
                    yellow_position = random.choice(available)


    # Checks the buttons if they are pressed or not.
    # Þetta er hægt líka\\\\/
    #   big = [
    #   big_buttons[0].value(),
    #   big_buttons[1].value()
    #   ]
    big = [big_buttons[0].value(), big_buttons[1].value()]
    small = [small_buttons[0].value(), small_buttons[1].value()]


    press_big = [False, False]
    press_small = [False, False]


    # Detects button presses
    for p in range(2):


        if (big[p] == 0 and last_big[p] == 1 and time.ticks_diff(now, last_big_press[p]) >= debounce):
            last_big_press[p] = now
            press_big[p] = True


        if (small[p] == 0 and last_small[p] == 1 and time.ticks_diff(now, last_small_press[p]) >= debounce):
            last_small_press[p] = now
            press_small[p] = True


    last_big = big
    last_small = small


    # Hvort þú náðir þeim eða ekki og gefur þér miss.
    points = [0, 0]
    misses = [False, False]


    collected_white = [False, False]
    collected_yellow = False


    # CHECK PLAYER HITS
    for p in range(2):


        if not locked[p]:


            # Big button
            if press_big[p]:


                if hit_targets[p] != -1:
                    points[p] = 1
                    collected_white[hit_targets[p]] = True
                    play(HIT_SONG)


                else:
                    misses[p] = True


            # Small button
            elif press_small[p]:


                if (yellow_position in player_leds[p]):
                    points[p] = 2
                    collected_yellow = True
                    play(HIT_SONG)
                else:
                    misses[p] = True


    # Makes yellow disappear.
    if collected_yellow:
        yellow_position = -1


    # If you hit the whites or miss.
    for p in range(2):
        if points[p] > 0:
    # Point to the player who got the white points.
            streaks[p] = streaks[p] + (1)


            speeds[p] = speeds[p] - speed_increase
            if speeds[p] < minimum_speed:
                speeds[p] = minimum_speed


            if streaks[p] >= streak_limit:
                lengths[p] = 1


        elif misses[p]:
            streaks[p] = 0
            speeds[p] = start_speed
            lengths[p] = 2


            locked[p] = True
            lock_start[p] = now


    # Recalculates the players LEDs place.
    player_leds = [[], []]
    for p in range(2):
        for i in range(lengths[p]):
            led = (positions[p] - i) % 60
            player_leds[p].append(led)


    # Makes whites come back at a random spot.
    for target in range(2):


        if collected_white[target]:


            other_target = white_targets[1 - target]


            occupied = (player_leds[0] + player_leds[1] + other_target + white_targets[target])


            if yellow_position != -1:
                occupied.append(yellow_position)


            for led in other_target:
                occupied.append((led - 1) % 60)
                occupied.append((led + 1) % 60)


            available = []
            for i in range(60):
                if i not in occupied and (i + 1) % 60 not in occupied:
                    available.append(i)


            if available:
                position = random.choice(available)
                white_targets[target] = [position, (position + 1) % 60]


    # Makes score go up.
    if points[0] > 0 or points[1] > 0:


        score = score + (points[0] - points[1])
        if score > maximum_score:
            score = maximum_score
        if score < 0:
            score = 0


        for i in range(maximum_score):
            if i < score:
                npscore[i] = RED
            else:
                npscore[i] = BLUE
        npscore[10] = OFF
        npscore.write()


    # This draws everything again and again in every round loop!!!
    np.fill(OFF)


    for target in white_targets[0] + white_targets[1]:
        np[target] = WHITE


    if yellow_position != -1:
        np[yellow_position] = YELLOW


    for p in range(2):
        for led in player_leds[p]:


            if p == 1 and np[led] == RED:
                np[led] = PURPLE


            else:
                np[led] = colours[p]
    np.write()


    # See if any player wins.
    if score == maximum_score or score == 0:


        if score == maximum_score:
            winner = 0
        else:
            winner = 1


        round_wins[winner] = round_wins[winner] + (1)
        # MUSIK: Play round victory sound here.


        # This code turns on the LEDs that show **how many rounds each player has won.**
        win_leds[winner][round_wins[winner] - 1].value(1)


        # Checks who wins
        if round_wins[winner] >= wins_required:
            play_and_wait(VICTORY_SONG)


            # Winner lights!!!
            for i in range(3):


                np.fill(colours[winner])
                np.write()
                time.sleep_ms(500)


                np.fill(OFF)
                np.write()
                time.sleep_ms(500)


            # Waits for the buttons to be released.
            while (big_buttons[0].value() == 0 or big_buttons[1].value() == 0):
                time.sleep_ms(10)


            while True:
                time.sleep_ms(10)


        # Start the next round!!!
        else:
            wait_ms(round_pause)
            new_round = True
    time.sleep_ms(1)
