# Copyright 2021 The TensorFlow Authors. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Mister Bombastic, bomba fantastic

"""Main script to run the object detection routine."""
import argparse
import sys
import time
import os
import cv2
from tflite_support.task import core
from tflite_support.task import processor
from tflite_support.task import vision
import utils
import json

frame_width = 640
frame_height = 480

from picamera2 import  Picamera2


import inflect
p = inflect.engine()

class detections:
    def __init__(self, text, count, position):
        self.text = text
        self.count = count
        self.position = position

def run(model: str, camera_id: int, width: int, height: int, num_threads: int,
        enable_edgetpu: bool, input_file: str = None) -> None:
  
  camera = Picamera2()
  camera.configure(camera.create_preview_configuration(main={"format": 'RGB888', "size": (frame_width, frame_height)}))
  camera.start()
  
  """Continuously run inference on images acquired from the camera.

  Args:
    model: Name of the TFLite object detection model.
    camera_id: The camera id to be passed to OpenCV.
    width: The width of the frame captured from the camera.
    height: The height of the frame captured from the camera.
    num_threads: The number of CPU threads to run the model.
    enable_edgetpu: True/False whether the model is a EdgeTPU model.
    input_file: Path to input file containing search terms.
  """

    
  # Loading the categories list
  categories = []
  with open('list.json', 'r') as openfile:
      categories = json.load(openfile)
  
  # Get user input from file or command line
  if input_file:
      with open(input_file, 'r') as f:
          user_input = f.read().strip()
  else:
      user_input = input('What are you trying to find?\n')
  
  selected_categories = []
  
  for category in categories:
      if category['name'] in user_input or category['supercategory'] in user_input or p.plural(category['name']) in user_input or p.plural(category['supercategory']) in user_input:
          selected_categories.append(category['name'])
  
  if selected_categories == []:
      os.system(f"flite -voice slt 'I was unable to find {user_input} in my list of objects.'")
      return False
  else:
      os.system(f"flite -voice slt 'searching for {user_input}'")
  
  # Variables to calculate FPS
  counter, fps = 0, 0
  start_time = time.time()

  # Start capturing video input from the camera
  # cap = cv2.VideoCapture(camera_id)
  # cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
  # cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

  # Visualization parameters
  row_size = 20  # pixels
  left_margin = 24  # pixels
  text_color = (0, 0, 255)  # red
  font_size = 1
  font_thickness = 1
  fps_avg_frame_count = 10

  # Initialize the object detection model
  base_options = core.BaseOptions(
      file_name=model, use_coral=enable_edgetpu, num_threads=num_threads)
  detection_options = processor.DetectionOptions(
      max_results=10, score_threshold=0.3)
  options = vision.ObjectDetectorOptions(
      base_options=base_options, detection_options=detection_options)
  detector = vision.ObjectDetector.create_from_options(options)

  # Continuously capture images from the camera and run inference
 # while cap.isOpened():
 #   success, image = cap.read()
  
  found_counter = -1
  found_text = ''
  
  while True:
    image = camera.capture_array()
    
  # if not success:
  #    sys.exit(
  #        'ERROR: Unable to read from webcam. Please verify your webcam settings.'
  #    )

    counter += 1
    image = cv2.flip(image, 1)

    # Convert the image from BGR to RGB as required by the TFLite model.
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Create a TensorImage object from the RGB image.
    input_tensor = vision.TensorImage.create_from_array(rgb_image)

    # Run object detection estimation using the model.
    detection_result = detector.detect(input_tensor)

    # Draw keypoints and edges on input image
    image = utils.visualize(image, detection_result)

    # Calculate the FPS
    if counter % fps_avg_frame_count == 0:
      end_time = time.time()
      fps = fps_avg_frame_count / (end_time - start_time)
      start_time = time.time() 
      
    # if counter % 10 == 0 or counter == 10:
    #     print(detection_result)
        

    # Show the FPS
    fps_text = 'FPS = {:.1f}'.format(fps)
    text_location = (left_margin, row_size)
    cv2.putText(image, fps_text, text_location, cv2.FONT_HERSHEY_PLAIN,
                font_size, text_color, font_thickness)
    
    words = ''
    object_detections = []
    
    if len(detection_result.detections) > 0:
    
        for result in detection_result.detections:
            box = result.bounding_box
            center_x = box.origin_x + box.width/2
            center_y = box.origin_y + box.height/2
            position = ''
            category_name = result.categories[0].category_name
            
            if center_x < frame_width/3:
                position = ' to the right'
            elif center_x >= frame_width*2/3:
                position = ' to the left'
            else:
                position = ' in front'
            
            new_category = True
            
            for detection in object_detections:
                if detection.text == category_name and detection.position == position:
                    detection.count += 1
                    new_category = False
            if new_category:
                object_detections.append(detections(category_name,  1, position))
            
    if counter > found_counter+10:
        found_text = ''
    
    
    if len(object_detections) > 0 and (counter > found_counter+10 or found_counter == -1):
        found_counter = counter
        text = 'I found '
        categories = []
        for detection in object_detections:
            if detection.text in selected_categories:
                categories.append(p.no(detection.text, detection.count) + detection.position)
        
        first_detection = object_detections[0]
        
        if len(object_detections) == 1 and first_detection.count == 1 and first_detection.text in selected_categories:
            text += p.an(first_detection.text) + first_detection.position
        else:
            text += p.join(categories)
        
        if text != "I found ":
            found_text = text
            os.system(f'flite -voice slt "{found_text}"')
        
        
        
    cv2.putText(image, found_text, (left_margin, row_size*3), cv2.FONT_HERSHEY_PLAIN,
                font_size, (0,255,0), font_thickness)
    

    # Stop the program if the ESC key is pressed.
    if cv2.waitKey(1) == 27:
      break
    cv2.imshow('object_detector', image)

 # cap.release()
  cv2.destroyAllWindows()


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
      default=True)
  parser.add_argument(
      '--input',
      help='Path to input file containing search terms.',
      required=False,
      type=str,
      default=None)
  args = parser.parse_args()

  run(args.model, int(args.cameraId), args.frameWidth, args.frameHeight,
      int(args.numThreads), bool(args.enableEdgeTPU), args.input)


if __name__ == '__main__':
  main()
 