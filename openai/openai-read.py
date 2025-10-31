import argparse
import sys
import time
import os
import base64
import requests
from picamera2 import Picamera2
import cv2

# Bombastic side-eye. Criminal offensive side-eye.

# Camera configuration
frame_width = 640*3
frame_height = 480*3

requestss = {
   'describe': "Briefly describe what you see"
}

def run(model: str, camera_id: int, width: int, height: int, num_threads: int,
        enable_edgetpu: bool) -> None:
  camera = Picamera2()
  camera.configure(camera.create_preview_configuration(main={"format": 'RGB888', "size": (frame_width, frame_height)}))
  camera.start()
  
  while True:
    image = camera.capture_array()
  
    # Stop the program if the ESC key is pressed.
    if cv2.waitKey(1) == 27:
        break
    # Process image if SPACE key is pressed (will be changed to button/other)
    elif cv2.waitKey(1) == 32:
        print('capture')
        process(image)
        break
    
    # Display the image
    cv2.imshow('camera', image)

 # cap.release()
 # cv2.destroyAllWindows()

def process(image):
    # Encode the image to base64
    _, buffer = cv2.imencode('.jpg', image)
    base64_image = base64.b64encode(buffer).decode('utf-8')

    # Preparing the base64 image to send to the API
    my_api_key = "XXX"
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
                        "text": "Read all the text that you can read. If you can't read a part, ignore it."
                        #"text": "Briefly describe what you see"
                    },
                    {
                        "type": "image_url", 
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}",
                            #"detail": "low",
                        }
                    }
                ]
            }
        ],
        "max_tokens": 3000
    }
    
    # Sending the image
    try:
        print("OK! Processing Request.")
        response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
        response_data = response.json()
        description = response_data['choices'][0]['message']['content']
        description = description.replace('"',"")
        print(description)
        
        os.system(f'flite -voice slt "{description}"')
    except Exception as ex:
        print("Exception:", ex)
    
    
# Argument Parser
def main():
  parser = argparse.ArgumentParser(
      formatter_class=argparse.ArgumentDefaultsHelpFormatter)
  parser.add_argument(
      '--model',
      help='Path of the object detection model.',
      required=False,
      default='efficientdet_lite0.tflite')
  parser.add_argument(
      '--cameraId', help='Id of camera.', required=False, type=int, default=0)
  parser.add_argument(
      '--frameWidth',
      help='Width of frame to capture from camera.',
      required=False,
      type=int,
      default=640)
  parser.add_argument(
      '--frameHeight',
      help='Height of frame to capture from camera.',
      required=False,
      type=int,
      default=480)
  parser.add_argument(
      '--numThreads',
      help='Number of CPU threads to run the model.',
      required=False,
      type=int,
      default=4)
  parser.add_argument(
      '--enableEdgeTPU',
      help='Whether to run the model on EdgeTPU.',
      action='store_true',
      required=False,
      default=False)
  args = parser.parse_args()

  run(args.model, int(args.cameraId), args.frameWidth, args.frameHeight,
      int(args.numThreads), bool(args.enableEdgeTPU))


if __name__ == '__main__':
  main()
 

