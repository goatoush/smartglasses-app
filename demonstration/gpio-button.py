import RPi.GPIO as GPIO
from signal import pause
from gpiozero import Button
#GPIO.setwarnings(False)
#GPIO.setmode(GPIO.BOARD)
#GPIO.setup(2, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

#while True:
#    if GPIO.input(2) == GPIO.HIGH:
#        print("Button 2 was pushed")

button2 = Button(24)

def button2_pressed():
    print("Button 2 pressed.")


def button2_released():
    print("Button 2 released.")

button2.when_pressed = button2_pressed
button2.when_released = button2_released

button17 = Button(25)

def button17_pressed():
    print("Button 17 pressed.")

def button17_released():
    print("Button 17 released.")

button17.when_pressed = button17_pressed
button17.when_released = button17_released
print("hello")
pause()

