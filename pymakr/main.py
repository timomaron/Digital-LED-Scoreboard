import network
import espnow
import time
from machine import I2C, Pin
from lcd_i2c.lcd_i2c import LCD

############################################################################################################
# A WLAN interface must be active to send()/recv()
sta = network.WLAN(network.WLAN.IF_STA)  # Or network.WLAN.IF_AP
sta.active(True)
sta.disconnect()      # For ESP8266

e = espnow.ESPNow()
e.active(True)
peer = b'\\\x01;\x98:\xcc'   # MAC address of peer's wifi interface

# Add the peer to the list of peers   
try:
    e.add_peer(peer)  # Attempt to add a peer
except OSError as err:
    e.del_peer(peer) # Remove the peer if it's already in the list
    e.add_peer(peer) # Must add_peer() before send() 
############################################################################################################

# PCF8574 on 0x50
I2C_ADDR = 0x27     # Die I2C-Adresse des PCF8574/LCD display
NUM_ROWS = 2 # Zeilenanzahl
NUM_COLS = 16 # Spaltenanzahl
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=800000)
lcd = LCD(addr=I2C_ADDR, cols=NUM_COLS, rows=NUM_ROWS, i2c=i2c)

#Button Configuration
button_A1 = Pin(12, Pin.IN, Pin.PULL_UP)
button_A2 = Pin(14, Pin.IN, Pin.PULL_UP)
button_B1 = Pin(27, Pin.IN, Pin.PULL_UP)
button_B2 = Pin(26, Pin.IN, Pin.PULL_UP)
led = Pin(2, Pin.OUT)
led.value(1)

#Start LCD
lcd.begin()

#Start Values
score_p1 = 0
score_p2 = 0
current_score = ""

#Function to update the score
def currentScore(score1, score2):
    global current_score
    current_score = str(score1) + ":" + str(score2)

#Function to update Score on LCD
def lcd_update(score):
    lcd.clear()
    lcd.set_cursor(0,0)
    lcd.print("Score:")
    lcd.print(score)

# Function to Wait for Button Release (Debounce)
def wait_for_release(button):
    time.sleep(0.1)
    while button.value() == 0:
        time.sleep(0.1)

while True:
    if button_A1.value() == 0:
            score_p1 += 1
            currentScore(score_p1, score_p2)#
            lcd_update(current_score)
            e.send(peer, current_score, True)
            wait_for_release(button_A1)
    if button_A2.value() == 0:
        if score_p1 > 0:
            score_p1 -= 1
            currentScore(score_p1, score_p2)
            lcd_update(current_score)
            e.send(peer, current_score, True)
            wait_for_release(button_A2)
    if button_B1.value() == 0:
        score_p2 += 1
        currentScore(score_p1, score_p2)
        lcd_update(current_score)
        e.send(peer, current_score, True)
        wait_for_release(button_B1)
    if button_B2.value() == 0:
        if score_p2 > 0:
            score_p2 -= 1
            currentScore(score_p1, score_p2)
            lcd_update(current_score)
            e.send(peer, current_score, True)
            wait_for_release(button_B2)