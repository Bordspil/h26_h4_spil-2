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

for p in range(2):
    for i in range(3):
        win_leds[p][i].value(0)

# Start sound when the board is turned on
play_and_wait(START_SONG)


# MAIN GAME!
while True:

    # Byrjar nýt ROUND
    if new_round:
        positions = [0, 30]
        speeds = [start_speed, start_speed]
        lengths = [2, 2]
        streaks = [0, 0]

        
        locked = [False, False]
        lock_start = [0, 0]

        yellow_position = -1
        score = 5

        # Fer yfir hvar players eru
        player_leds = [[], []]
        for p in range(2):
            for i in range(lengths[p]):
                led = (positions[p] - i) % 60
                player_leds[p].append(led)

        # White points
        if new_game:
            for target in range(2):
                other_target = white_targets[1 - target]

                # Þetta sér hvort það er kveikt á ledinu eða ekki
                occupied = (player_leds[0] + player_leds[1] + other_target)

                # Ef það er á occupide þá fer hann annað hvort - eða + til að ekki vera ofaná hvort öðru
                for led in other_target:
                    occupied.append((led - 1) % 60)
                    occupied.append((led + 1) % 60)

                # Bír til lista til að fara yfir alla 60 leds og segja hvort það er opið.
                available = []
                for i in range(60):
                    if i not in occupied and (i + 1) % 60 not in occupied:
                        available.append(i)
                        
                position = random.choice(available)

                # Þetta leifir hvítu ledunum að vera tveir hvítir frekar en einn.
                white_targets[target] = [position, (position + 1) % 60]

        # Lætur alla 10 leds sem er notað í rounds að verða aftur 5 - 5
        for i in range(maximum_score):
            if i < score:
                npscore[i] = RED
            else:
                npscore[i] = BLUE

        npscore[10] = OFF
        npscore.write()

        # Smá sjó áður en leikurinn byrjar
        for i in range(3):
            np.fill(WHITE)
            np.write()
            sleep_ms(500)

            np.fill(OFF)
            np.write()
            sleep_ms(500)
            
        # bír til hvíta og players í leikinn
        np.fill(OFF)

        for target in white_targets[0] + white_targets[1]:
            np[target] = WHITE
        np.write()

        # Sér tíman NÚNA
        now = time.ticks_ms()

        # Setur inn tímana fyri hreifingu
        last_move = [now, now]
        last_yellow = now

        # Breitir öllum tökkum í .value()
        last_big = [big_buttons[0].value(), big_buttons[1].value()]
        last_small = [small_buttons[0].value(), small_buttons[1].value()]

        # Setur Debounce tímana þannig að þau vita klukkan hvað eða now = time.ticks_ms() sem er klukka fyrir allan tíman spilandi.
        last_big_press = [now, now]
        last_small_press = [now, now]

        # Segir að leikur eða round er byrjað
        new_game = False
        new_round = False

    now = time.ticks_ms()
    update_sound()

    # Fer yfir hvort einhver misti þannig maður verður hægari
    for p in range(2):
        if locked[p]:
            if time.ticks_diff(now, lock_start[p]) >= penalty_time:
                locked[p] = False

        if time.ticks_diff(now, last_move[p]) >= speeds[p]:
            last_move[p] = now
            positions[p] = (positions[p] + 1) % 60

    # Sér hvort einhver er á hvíta reitinum
    hit_targets = [-1, -1]

    for p in range(2):
        for target in range(2):
            for i in player_leds[p]:
                if i in white_targets[target]:
                    hit_targets[p] = target
                    break
            if hit_targets[p] != -1:
                break
                
    # Yellow kemur hvert 1 / 100 hvri secondu þannig 10% hverja secondu
    if time.ticks_diff(now, last_yellow) >= yellow_interval:
        last_yellow = now

        if yellow_position == -1:
            if random.randint(1, 100) <= yellow_chance:

                if available:
                    yellow_position = random.choice(available)

    # Fer yfir hvort er verið að ítta á taka eða ekki
    big = [big_buttons[0].value(), big_buttons[1].value()]
    small = [small_buttons[0].value(), small_buttons[1].value()]

    press_big = [False, False]
    press_small = [False, False]

    # Detecttion fyrir takka þannig maður fær ekki endalaus stig með DEBOUNCE
    for p in range(2):
        if (big[p] == 0 and last_big[p] == 1 and time.ticks_diff(now, last_big_press[p]) >= debounce):
            last_big_press[p] = now
            press_big[p] = True

        if (small[p] == 0 and last_small[p] == 1 and time.ticks_diff(now, last_small_press[p]) >= debounce):
            last_small_press[p] = now
            press_small[p] = True

    last_big = big
    last_small = small

    # Hvort þú náðir þeim eða ekki og gefur þér miss eða collect
    points = [0, 0]
    misses = [False, False]

    #Tekur litin burt og svo seina setur hann til baka
    collected_white = [False, False]
    collected_yellow = False


    # CHECK PLAYER HITS
    for p in range(2):
        # Locked er [False, False]
        if not locked[p]:
            
            # Stig fyrir að hita hvíta eða missa hann
            if press_big[p]:
                # -1 er notað fyrir allar reiti ekki með hvíta meðan 0 og 1 eru fyrsti og seinni hvíti.
                if hit_targets[p] != -1:
                    points[p] = 1
                    collected_white[hit_targets[p]] = True
                    play(HIT_SONG)
                    
                else:
                    misses[p] = True
            # Stig fyrir gula og hvort það er miss eða hit
            elif press_small[p]:

                if (yellow_position in player_leds[p]):
                    points[p] = 2
                    collected_yellow = True
                    play(HIT_SONG)
                else:
                    misses[p] = True


    # Yellow fer burt
    if collected_yellow:
        yellow_position = -1


    # Fer yfir stig og gefur auka hraða með streak +1
    for p in range(2):
        if points[p] > 0:
            streaks[p] = streaks[p] + (1)
            # Breytir hraða
            speeds[p] = speeds[p] - speed_increase
            if speeds[p] < minimum_speed:
                speeds[p] = minimum_speed
        # Player sem fer yfir streak_limit sem er 5 verður bara einn reitur
            if streaks[p] >= streak_limit:
                lengths[p] = 1
    # Ef það er ekki hit og maður nær engu verður streakið 0 og speed í starting_speed
        elif misses[p]:
            streaks[p] = 0
            speeds[p] = start_speed
            lengths[p] = 2

            locked[p] = True
            lock_start[p] = now


    # Recalculates hvar þeir eru
    player_leds = [[], []]
    for p in range(2):
        for i in range(lengths[p]):
            led = (positions[p] - i) % 60
            player_leds[p].append(led)

    # Hvíti kemur aftur á random stað
    for target in range(2):
        if collected_white[target]:

            other_target = white_targets[1 - target]
            if yellow_position != -1:
                occupied.append(yellow_position)

            for led in other_target:
                occupied.append((led - 1) % 60)
                occupied.append((led + 1) % 60)

            if available:
                position = random.choice(available)
                white_targets[target] = [position, (position + 1) % 60]

    # STIG
    if points[0] > 0 or points[1] > 0:
        score = score + (points[0] - points[1])
        
        # Passar að ef maður fer fram hjá 10 stig fer það bara í maxsið og player vinnur
        if score > maximum_score:
            score = maximum_score
            
        elif score < 0:
            score = 0
            
        for i in range(maximum_score):
            if i < score:
                npscore[i] = RED
            else:
                npscore[i] = BLUE
        npscore[10] = OFF
        npscore.write()

    # Passar að littirnir hverva ekki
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

    # tékar hver vinnur
    if score == maximum_score or score == 0:
        if score == maximum_score:
            winner = 0
        else:
            winner = 1
        round_wins[winner] = round_wins[winner] + (1)
        # MUSIK: Play round victory sound here.

        # Kveikir á ROUND leds sem eru 3
        win_leds[winner][round_wins[winner] - 1].value(1)

        # Sér hver vinnur alveg
        if round_wins[winner] >= wins_required:
            play_and_wait(VICTORY_SONG)

            # Sigur ljós!!
            for i in range(3):
                np.fill(colours[winner])
                np.write()
                time.sleep_ms(500)

                np.fill(OFF)
                np.write()
                time.sleep_ms(500)

            # Passar að leikur heldur ekki áfram
            while True:
                time.sleep_ms(10)
                
        # Start the next round!!!
        else:
            sleep_ms(round_pause)
            new_round = True
    time.sleep_ms(1)
