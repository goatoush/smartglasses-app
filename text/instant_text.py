import cv2
import pytesseract
import os
import time
from pytesseract import Output
from picamera2 import Picamera2


#cap = cv2.VideoCapture(0)
#cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

def main() -> None:
    
    camera = Picamera2()
    camera.configure(camera.create_preview_configuration(main={"format": 'RGB888', "size": (640, 480)}))
    camera.start()
    
    # Variables to calculate FPS
    # Visualization parameters
    row_size = 20  # pixels
    left_margin = 24  # pixels
    text_color = (0, 0, 255)  # red
    font_size = 1
    font_thickness = 1
    counter, fps = 0, 0
    start_time = time.time()
    fps_avg_frame_count = 10
    last_ocr_time = 0
    
    while True:
        # Capture frame-by-frame
        #ret, frame = cap.read()
        
        counter += 1
        
        # Calculate the FPS
        if counter % fps_avg_frame_count == 0:
            end_time = time.time()
            fps = fps_avg_frame_count / (end_time - start_time)
            start_time = time.time()
        
        ret = camera.capture_array()
        frame = camera.capture_array()
        
        # Run OCR at most once every 5 seconds
        if time.time() - last_ocr_time >= 5:
            d = pytesseract.image_to_data(frame, output_type=Output.DICT)
            n_boxes = len(d['text'])
            for i in range(n_boxes):
                if int(d['conf'][i]) > 0:
                    (text, x, y, w, h) = (d['text'][i], d['left'][i], d['top'][i], d['width'][i], d['height'][i])
                    # don't show empty text
                    if text and text.strip() != "":
                        frame = cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                        frame = cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)
            
            text = ' '.join(' '.join(d['text']).split()).replace("|", "I")
            
            if text != '':
                os.system(f'flite -voice slt -t "{text}"')
                print(f'flite -voice slt -t "{text}"')
            
            last_ocr_time = time.time()

        # Show the FPS
        fps_text = 'FPS = {:.1f}'.format(fps)
        text_location = (left_margin, row_size)
        cv2.putText(frame, fps_text, text_location, cv2.FONT_HERSHEY_PLAIN,
                    font_size, text_color, font_thickness)
        
        # Display the resulting frame
        cv2.imshow('frame', frame)
        cv2.waitKey(1)
        
    # When everything done, release the capture
    #cap.release()
    cv2.destroyAllWindows()
main()
