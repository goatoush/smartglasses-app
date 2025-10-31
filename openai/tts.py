import os
import time
from pathlib import Path
from openai import OpenAI

client = OpenAI(
  api_key="XXX"
) 

speech_file_path = Path(__file__).parent / "tts/current_speech.wav"

# Record the start time before sending the request
start_time = time.time()

response = client.audio.speech.create(
  model="tts-1",
  voice="echo",
  input="I just came to my senses (yeah) I stay in another dimension Fear is non-existent Suit up and swing through the city (ooh) (aye)"
)

# Record the end time after receiving the response but before playing the audio
end_time = time.time()

response.stream_to_file(speech_file_path)

os.system(f'afplay {speech_file_path}')

# Print the elapsed time
print(f"Time taken from request to playback: {end_time - start_time:.2f} seconds")
