import RPi.GPIO as GPIO
from signal import pause
from gpiozero import Button
import os
import sys
from subprocess import Popen
import time
import importlib.util
import json

# Button setup
button1 = Button(25)  # Select
button2 = Button(24)  # Previous
button3 = Button(23)  # Next
button4 = Button(22)  # Status

# Program list
PROGRAMS = [
    "explore",
    "find",
    "instant text",
    "describe",
    "currency detection",
    "read",
    #"read",
    "face detection",
    "shutdown"
]

# Status dictionary
status = {
    "selected_program": 0,  # Index of currently selected program
    "battery": None,     # Placeholder for battery status
    "wifi": None,    # Placeholder for wifi status
    "find_submenu": {
        "active": False,
        "current_index": 0,
        "selected_items": [],
        "items": []
    }
}

# Global variable to store the current running process
current_process = None

def say(text):
    print(f'Saying "{text}"')
    os.system(f'flite -voice slt -t "{text}"')

def load_find_items():
    """Load and sort all valid items for find.py"""
    object_detection_path = os.path.join("/home/pi/smartglasses/object_detection")
    list_path = os.path.join(object_detection_path, "list.json")
    
    with open(list_path, 'r') as f:
        data = json.load(f)
    
    # Create separate sets for supercategories and items
    supercategories = set()
    items = set()
    
    for item in data:
        supercategories.add(item['supercategory'])
        items.add(item['name'])
    
    # Convert to sorted lists and combine
    return sorted(list(supercategories)) + sorted(list(items))

def stop_current_program():
    """Stop the currently running program"""
    global current_process
    if current_process:
        current_process.terminate()
        current_process = None
        say("Returning to main menu")

def run_program():
    """Run the currently selected program or handle submenu selection"""
    global current_process
    
    # If a program is already running, stop it
    if current_process:
        stop_current_program()
        return
    
    # If in find submenu, add current item to selection
    if status["find_submenu"]["active"]:
        select_item()
        return
        
    program = PROGRAMS[status["selected_program"]]
    say(f"Running {program}")
    
    # Map program names to their functions
    program_functions = {
        "explore": run_explore,
        "find": run_find_submenu,
        "instant text": run_instant_text,
        "describe": run_describe,
        "currency detection": run_currency_detection,
        "read": run_read,
        "face detection": run_face_detection,
        "shutdown": run_shutdown
    }
    
    # Call the appropriate function
    if program in program_functions:
        program_functions[program]()
    else:
        say("Program not implemented yet")

def run_find_submenu():
    """Start the find submenu"""
    status["find_submenu"]["active"] = True
    status["find_submenu"]["items"] = load_find_items()
    status["find_submenu"]["current_index"] = 0
    status["find_submenu"]["selected_items"] = []
    say(f"Find submenu. Current item: {status['find_submenu']['items'][0]}")

def run_find():
    """Run the find program with selected items"""
    global current_process
    if not status["find_submenu"]["selected_items"]:
        say("No items selected")
        return
        
    object_detection_path = os.path.join("/home/pi/smartglasses/object_detection")
    find_script = os.path.join(object_detection_path, "find.py")
    
    # Create a temporary file with the selected items
    temp_input = os.path.join(object_detection_path, "temp_input.txt")
    with open(temp_input, 'w') as f:
        f.write(' '.join(status["find_submenu"]["selected_items"]))
    
    try:
        # Run find.py with the input file
        current_process = Popen(["python", find_script, "--input", temp_input], cwd=object_detection_path)
        current_process.wait()  # Wait for the process to finish
    finally:
        # Clean up the temporary file
        if os.path.exists(temp_input):
            os.remove(temp_input)
    
    # Reset submenu state
    status["find_submenu"]["active"] = False
    status["find_submenu"]["selected_items"] = []

def run_explore():
    """Run the explore program"""
    global current_process
    object_detection_path = os.path.join("/home/pi/smartglasses/object_detection")
    explore_script = os.path.join(object_detection_path, "explore.py")
    current_process = Popen(["python", explore_script, "--enableEdgeTPU"], cwd=object_detection_path)

def run_instant_text():
    """Run the instant text program"""
    global current_process
    text_path = os.path.join("/home/pi/smartglasses/text")
    instant_text_script = os.path.join(text_path, "instant_text.py")
    current_process = Popen(["python", instant_text_script], cwd=text_path)

def run_read():
    """Run the read program (openai-text.py)"""
    global current_process
    openai_path = os.path.join("/home/pi/smartglasses/openai")
    script = os.path.join(openai_path, "openai-text.py")
    current_process = Popen(["python", script], cwd=openai_path)


def run_describe():
    """Run the describe program (openai/camera.py)"""
    global current_process
    openai_path = os.path.join("/home/pi/smartglasses/openai")
    script = os.path.join(openai_path, "camera.py")
    current_process = Popen(["python", script], cwd=openai_path)


def run_currency_detection():
    """Run the currency detection program (openai/cash.py)"""
    global current_process
    openai_path = os.path.join("/home/pi/smartglasses/openai")
    script = os.path.join(openai_path, "cash.py")
    current_process = Popen(["python", script], cwd=openai_path)

def run_face_detection():
    """Run the face detection program"""
    global current_process
    face_recognition_path = os.path.join("/home/pi/smartglasses/face-recognition")
    face_detection_script = os.path.join(face_recognition_path, "face_detection.py")
    current_process = Popen(["python", face_detection_script], cwd=face_recognition_path)

def run_shutdown():
    """Run the shutdown program"""
    os.system("sudo shutdown now")

def previous_program():
    """Select the previous program in the list or stop current program"""
    if current_process:
        stop_current_program()
    elif status["find_submenu"]["active"]:
        # Previous item in find submenu
        status["find_submenu"]["current_index"] = (status["find_submenu"]["current_index"] - 1) % len(status["find_submenu"]["items"])
        say(f"{status['find_submenu']['items'][status['find_submenu']['current_index']]}")
    else:
        status["selected_program"] = (status["selected_program"] - 1) % len(PROGRAMS)
        say(f"Selected {PROGRAMS[status['selected_program']]}")

def next_program():
    """Select the next program in the list or stop current program"""
    if current_process:
        stop_current_program()
    elif status["find_submenu"]["active"]:
        # Next item in find submenu
        status["find_submenu"]["current_index"] = (status["find_submenu"]["current_index"] + 1) % len(status["find_submenu"]["items"])
        say(f"{status['find_submenu']['items'][status['find_submenu']['current_index']]}")
    else:
        status["selected_program"] = (status["selected_program"] + 1) % len(PROGRAMS)
        say(f"Selected {PROGRAMS[status['selected_program']]}")

def select_item():
    """Add current item to selected items in find submenu"""
    if status["find_submenu"]["active"]:
        current_item = status["find_submenu"]["items"][status["find_submenu"]["current_index"]]
        if current_item not in status["find_submenu"]["selected_items"]:
            status["find_submenu"]["selected_items"].append(current_item)
            say(f"Added {current_item} to selection")

def long_press_select():
    """Run find program with selected items"""
    if status["find_submenu"]["active"]:
        run_find()


def show_status():
    """Display current status information"""
    if status["find_submenu"]["active"]:
        # Show find submenu status
        current_item = status["find_submenu"]["items"][status["find_submenu"]["current_index"]]
        status_parts = [f"Current item: {current_item}"]
        
        if status["find_submenu"]["selected_items"]:
            status_parts.append("Selected items: " + ", ".join(status["find_submenu"]["selected_items"]))
        
        status_text = ". ".join(status_parts)
        say(status_text)
    else:
        # Show main menu status
        program = PROGRAMS[status["selected_program"]]
        status_parts = [f"Current program: {program}"]
        
        # Add all non-null status items
        for key, value in status.items():
            if key not in ["selected_program", "find_submenu"] and value is not None:
                status_parts.append(f"{key}: {value}")
        
        status_text = ". ".join(status_parts)
        say(status_text)

# Button assignments
button1.when_pressed = run_program
button1.when_held = long_press_select
button2.when_pressed = previous_program
button3.when_pressed = next_program
button4.when_pressed = show_status

# Initial program announcement
say(f"Menu started. Selected program: {PROGRAMS[status['selected_program']]}")

pause()
