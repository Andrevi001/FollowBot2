#camera resolution
width = 680
height = 480

#Distance logger
distance_log_path = "./Distance/K_Shoulders.txt"

#Imprinting
imprinting_frame_num = 40

#ChromaticIdentifier init values
chromatic_id_portion = 0.4
chromatic_id_threshold = 0.78
chromatic_id_adaption_rate = 0.02

#FaceIdentifierLBPH
face_id_LBPH_threshold_4x4 = 0.8
face_id_LBPH_threshold_8x8 = 0.59
face_id_LBPH_size = 100

#FaceIdentifierMACE
face_id_MACE_size = 100

#FaceIdentifierSFace
face_id_SFace_max_distance = 1.128

#Serial config
serial_path = '/dev/ttyAMA0'
serial_baudrate = 115200

#Serial codes
sync_byte = 170
header_start = 83
header_found = 70
header_logging = 76
header_not_found = 78

#TargetSelector
TargetSelector_safety_range = 0.10