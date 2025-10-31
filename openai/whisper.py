import time
from openai import OpenAI

client = OpenAI(
    api_key="XXX"
)

audio_file=open("tts/chinese.mp3", "rb")

# Record the start time before sending the request
start_time = time.time()

transcription = client.audio.transcriptions.create(
  model="whisper-1", 
  file=audio_file
)

end_time = time.time()
print(f"\nTime taken: {end_time - start_time:.2f} seconds\n")

print(transcription.text)