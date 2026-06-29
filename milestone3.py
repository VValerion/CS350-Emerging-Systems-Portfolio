import RPi.GPIO as GPIO
import time

RED_LED = 5
BLUE_LED = 6
BUTTON = 27

LCD_RS = 25
LCD_E = 24
LCD_D4 = 23
LCD_D5 = 17
LCD_D6 = 18
LCD_D7 = 22

DOT = 0.5
DASH = 1.5
SPACE = 0.5
LETTER_SPACE = 1.5

messages = [
    ("SOS", "... --- ..."),
    ("HI", ".... ..")
]

current_message = 0
switch_requested = False

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

GPIO.setup(RED_LED, GPIO.OUT)
GPIO.setup(BLUE_LED, GPIO.OUT)
GPIO.setup(BUTTON, GPIO.IN, pull_up_down=GPIO.PUD_UP)

for pin in [LCD_RS, LCD_E, LCD_D4, LCD_D5, LCD_D6, LCD_D7]:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

def lcd_pulse():
    time.sleep(0.001)
    GPIO.output(LCD_E, GPIO.HIGH)
    time.sleep(0.001)
    GPIO.output(LCD_E, GPIO.LOW)
    time.sleep(0.001)

def lcd_write4(bits):
    GPIO.output(LCD_D4, bits & 0x01)
    GPIO.output(LCD_D5, bits & 0x02)
    GPIO.output(LCD_D6, bits & 0x04)
    GPIO.output(LCD_D7, bits & 0x08)
    lcd_pulse()

def lcd_send(value, mode):
    GPIO.output(LCD_RS, mode)
    lcd_write4(value >> 4)
    lcd_write4(value & 0x0F)

def lcd_init():
    time.sleep(0.05)

    GPIO.output(LCD_RS, GPIO.LOW)
    lcd_write4(0x03)
    time.sleep(0.005)
    lcd_write4(0x03)
    time.sleep(0.005)
    lcd_write4(0x03)
    time.sleep(0.005)
    lcd_write4(0x02)

    lcd_send(0x28, GPIO.LOW)
    lcd_send(0x0C, GPIO.LOW)
    lcd_send(0x06, GPIO.LOW)
    lcd_send(0x01, GPIO.LOW)
    time.sleep(0.005)

def lcd_clear():
    lcd_send(0x01, GPIO.LOW)
    time.sleep(0.005)

def lcd_line(text, line):
    if line == 1:
        lcd_send(0x80, GPIO.LOW)
    else:
        lcd_send(0xC0, GPIO.LOW)

    text = text.ljust(16)

    for char in text[:16]:
        lcd_send(ord(char), GPIO.HIGH)

def button_callback(channel):
    global switch_requested
    switch_requested = True

GPIO.add_event_detect(BUTTON, GPIO.FALLING, callback=button_callback, bouncetime=300)

def blink_dot():
    GPIO.output(RED_LED, GPIO.HIGH)
    time.sleep(DOT)
    GPIO.output(RED_LED, GPIO.LOW)
    time.sleep(SPACE)

def blink_dash():
    GPIO.output(BLUE_LED, GPIO.HIGH)
    time.sleep(DASH)
    GPIO.output(BLUE_LED, GPIO.LOW)
    time.sleep(SPACE)

def play_morse(morse):
    for symbol in morse:
        if symbol == ".":
            blink_dot()
        elif symbol == "-":
            blink_dash()
        elif symbol == " ":
            time.sleep(LETTER_SPACE)

try:
    lcd_init()

    while True:
        name, morse = messages[current_message]

        lcd_clear()
        lcd_line("Message: " + name, 1)
        lcd_line(morse, 2)

        play_morse(morse)

        if switch_requested:
            switch_requested = False
            current_message = (current_message + 1) % len(messages)

except KeyboardInterrupt:
    pass

finally:
    GPIO.output(RED_LED, GPIO.LOW)
    GPIO.output(BLUE_LED, GPIO.LOW)
    lcd_clear()
    GPIO.cleanup()
