#! /usr/bin/env python
from subprocess import call
import sys

#call("cd /home/pi/smartglasses && git pull", shell=True) # Sync with GitHub
call("python /home/pi/smartglasses/main.py", shell=True) # Call main.py
quit()
