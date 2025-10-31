import RPi.GPIO as GPIO
from signal import pause
from gpiozero import Button
import os
import sys
from subprocess import call
import time

button1 = Button(25)
button2 = Button(24)
button3 = Button(23)
button4 = Button(22)


def say(text):
    print(f'Saying "{text}"')
    os.system(f'flite -voice slt "{text}"')

def button1_pressed():
    say("Button 1 pressed.")
    call("python /home/pi/smartglasses/object_detection/explore.py", shell=True, cwd="/home/pi/smartglasses/object_detection")
    time.sleep(3)
    
def button2_pressed():
    say("Button 2 pressed.")
    time.sleep(3)
    call("python /home/pi/smartglasses/face-recognition/face_detection.py", shell=True, cwd="/home/pi/smartglasses/face-recognition")

    
def button3_pressed():
    say("Button 3 pressed.")
    time.sleep(3)
    call("python /home/pi/smartglasses/text/instant_text.py", shell=True, cwd="/home/pi/smartglasses/text")

def button4_pressed():
    say("Button 4 pressed.")
    time.sleep(3)
    call("python /home/pi/smartglasses/demonstration/menu2.py", shell=True)
    quit()
    
    
button1.when_pressed = button1_pressed
button2.when_pressed = button2_pressed
button3.when_pressed = button3_pressed
button4.when_pressed = button4_pressed


pause()
