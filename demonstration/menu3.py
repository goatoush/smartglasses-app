import RPi.GPIO as GPIO
from signal import pause
from gpiozero import Button
import os
import sys
import time
from subprocess import call

button1 = Button(25)
button2 = Button(24)
button3 = Button(23)
button4 = Button(22)


def say(text):
    print(f'Saying "{text}"')
    os.system(f'flite -voice slt "{text}"')

def button1_pressed():
    say("Button 9 pressed.")
    time.sleep(3)
    
def button2_pressed():
    say("Button 10 pressed.")
    time.sleep(3)
    quit()

    
def button3_pressed():
    say("Button 11 pressed.")
    time.sleep(3)
    call("sudo shutdown -h now", shell=True)
    quit()

def button4_pressed():
    say("Button 12 pressed.")
    time.sleep(3)
    call("python /home/pi/smartglasses/demonstration/menu.py", shell=True)
    quit()
    
    
button1.when_pressed = button1_pressed
button2.when_pressed = button2_pressed
button3.when_pressed = button3_pressed
button4.when_pressed = button4_pressed


pause()
