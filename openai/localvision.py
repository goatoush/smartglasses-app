import os
import time
# This code is for v1 of the openai package: openai · PyPI 75
# pip install openai
# pip install requests
from openai import OpenAI
from pathlib import Path
import base64
import requests

my_api_key = "XXX"

client = OpenAI(
    api_key=my_api_key
) 

# Record the start time before sending the request
start_time = time.time()

# Function to encode the image
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

# Function to say the text
def say(text):
    speech_file_path = Path(__file__).parent / "tts/current_speech.wav"

    response = client.audio.speech.create(
        model="tts-1",
        voice="echo",
        input=text
    )

    response.stream_to_file(speech_file_path)

    # Record the end time after receiving the response but before playing the audio
    end_time = time.time()
    os.system(f'afplay {speech_file_path}')
    return

# Path to your image
image_path = "capture_1720396430.jpg"


# Getting the base64 string
base64_image = encode_image(image_path)

# Loads a local image file and OCRs it.
# https://platform.openai.com/docs/guides/vision 604
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {my_api_key}"
}

payload = {
    "model": "gpt-4o",
    "messages": [
        {
        "role": "user",
        "content": [
                {
                    "type": "text",
                    #"text": "Read the text"
                    "text": "Locate all computers using clock face directions. Be very brief"
                    #"text": "In 1 sentence, explain where the window is to a blind person?"
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{base64_image}",
                        "detail": "low",
                    }
                }
            ]
        }
    ],
    "max_tokens": 300
}

try:
    print("ok!")
    response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
    response_data = response.json()
    description = response_data['choices'][0]['message']['content']

    mid_time = time.time()
    print(f"Vision time: {mid_time - start_time:.2f} seconds")
    
    speech_file_path = Path(__file__).parent / "tts/current_speech.wav"

    response = client.audio.speech.create(
        model="tts-1",
        voice="echo",
        input=description
    )

    response.stream_to_file(speech_file_path)

    # Record the end time after receiving the response but before playing the audio
    end_time = time.time()
    print(f"TTS time: {end_time - mid_time:.2f} seconds")
    print(f"Total time: {end_time - start_time:.2f} seconds")
    os.system(f'afplay {speech_file_path}')
except Exception as ex:
    print("Exception:", ex)