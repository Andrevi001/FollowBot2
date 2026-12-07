import config
import cv2
import serial
from Camera import Camera
from TargetTracking.TargetTracker import TargetTracker
from TargetDetection.TargetDetectorMediaPipePose import TargetDetectorMediaPipePose
from Distance.DistanceLogger import DistanceLogger
from Identifier.ChromaticIdentifier import ChromaticIdentifier
from Identifier.FaceIdentifiers.FaceIdentifierLBPH import FaceIdentifierLBPH
from TargetSelection.TargetSelector import TargetSelector

cam = Camera()
target_detector = TargetDetectorMediaPipePose() 
shoulders_log = DistanceLogger(config.distance_log_path)
chromatic_id = ChromaticIdentifier(config.chromatic_id_threshold, config.chromatic_id_portion, config.chromatic_id_adaption_rate)
face_id = FaceIdentifierLBPH(config.face_id_LBPH_size)
target_selector = TargetSelector(chromatic_id, face_id)
target_tracker = TargetTracker()
log_body_measurements = False
show_frame = False
serial0 = None

def imprint(num_frames):
    """
    Used to capture and store identification data.
    
    Args:
        num_frames: number of frames used to extract the identification data.
    """
    
    print("Imprinting...")
    samples = []
    cnt = 0
    while cnt < num_frames:
        new_frame = cam.get_frame()
        
        if new_frame is not None:
            target_detector.detect_async(new_frame)
            
            detections, detection_frame,  new_data = target_detector.get_targets()
            
            if detections and new_data:
                samples.append((detections, detection_frame))
                cnt = cnt + 1
    
    target_selector.enroll(samples)
    print("imprinting completed")

def main_loop():
    """main Loop that coordinates the image capture, target detection/processing and movement data transmission."""
    
    old_frame = None
    trackingPoint = None
    while True:
                
        new_frame = cam.get_frame()
        
        if new_frame is not None:
            old_frame = new_frame
            target_detector.detect_async(new_frame)
        
        detections, detection_frame,  new_data = target_detector.get_targets()

        if detections and new_data and old_frame is not None :
        
            target = target_selector.select(detections, detection_frame)
            trackingInfo, secondaryInfo = target_tracker.processTarget(target)

            if trackingInfo and secondaryInfo:
                pan, tilt = trackingInfo
                center, shoulder_r, shoulder_l = secondaryInfo
                trackingPoint = center

                if log_body_measurements:
                    #Warning: verify that the target is at 100 cm from the rover and that they don't move
                    shoulders_log.add_distance(shoulder_r, shoulder_l)
                else:
                    pan_byte = pan & 0xFF
                    tilt_byte = tilt & 0xFF
                    checksum = ((config.header_found + pan_byte + tilt_byte) % 256) & 0xFF
                    serial0.write(bytes([config.sync_byte, config.header_found, pan_byte, tilt_byte, checksum]))
            else:
                serial0.write(bytes([config.sync_byte, config.header_not_found, 0, 0, config.header_not_found]))
                
                
        if trackingPoint is not None and old_frame is not None and show_frame:
            cv2.circle(old_frame, (trackingPoint[0], trackingPoint[1]), 3, (0, 255, 0), -1)
            cv2.imshow("camera", old_frame)
        
        if cv2.waitKey(1) == 27:
            break

try :
    cam.begin()
    serial0 = serial.Serial(config.serial_path, config.serial_baudrate, timeout=1)
    serial0.write(bytes([config.sync_byte, config.header_start, 0, 0, config.header_start]))
    print("Initialized")
    imprint(config.imprinting_frame_num)
    main_loop()

except KeyboardInterrupt:
    print("\nTerminating program...")

finally:
    cam.close()
    target_detector.close()
    if serial0 is not None and serial0.is_open:
        serial0.write(bytes([config.sync_byte, config.header_not_found, 0, 0, config.header_not_found]))
        serial0.close()
    shoulders_log.writeToFile()
    cv2.destroyAllWindows()