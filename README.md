# FollowBot2

**FollowBot2** is the second version of [FollowBot](https://github.com/Andrevi001/FollowBot). It is a 2WD rover capable of following a specific person and executing simple commands through gestures. 

Images are captured by a camera connected to a **Raspberry Pi 5** and processed locally through **Python** scripts that use dedicated ultra-lightweight **AI** models. The tracking and movement data calculated by the Pi 5 are sent via **UART** to an **ESP32** board, which manages the robot's kinematics and motor control.

---

## Technologies and components

- **Raspberry Pi 5** for image capture and processing
- **ESP32** for movement management
- **2x 180° Servos** for the pan/tilt mechanism
- **1x TB6612FNG** for motor control
- **2x Geared DC Motors** for 2WD traction
- **1x VL53L0X** sensor to measure the distance from the target
- **1x LM2596** for powering the "body"
- **1x 5V 10A DC-DC Converter** for powering the PI 5 and ESP32
- **4x 18650 Batteries** for powering the system
- **Software & Tools**: Python, C++, PlatformIO

---

## Upgrades compared to FollowBot

FollowBot is a rover that follows a face by moving through space and maintaining a distance between 120 cm and 170 cm from the target. 
Image processing is performed by a server that receives the images captured by the rover and returns the movement data. 

### Other weaknesses of FollowBot:
- Unpredictable behavior in the presence of multiple faces in the frame.
- Permanent loss of tracking when the subject moved out of the field of view.
- Jerky chassis movement to center the target when the Pan servo reached its travel limit (sudden 90° rotation).

### Improvements introduced in FollowBot2:
- **Hardware**: The integration of the Raspberry Pi 5 onboard eliminates dependence on the external server and Wi-Fi network, enabling local processing. The new geared motors ensure smoother movement.
- **Software**: Optimization of kinematic control.

### New features:
- Facial recognition
- Shoulder tracking
- Gesture control

---

## Versions

The proposed features are developed across multiple versions.

### Version 1.0:

In this release, the robot follows a face detected within the frame. 
As in FollowBot, this version exhibits unpredictable behavior when multiple faces are present. 

In the original rover, YuNet was used for face detection. In this version, an alternative model was tested: MediaPipe/BlazeFace. Comparing the two models, the benchmarks show that, after tuning the *confidence* score, better performance is achieved. 

#### Model performance comparison (YuNet vs BlazeFace)

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/face_tracking/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/face_tracking/RAM.png) |

| Inference Latency | FPS |
| :---: | :---: |
| ![Inference_Latency_ms](Eye/ModelPerformance/Graphs/face_tracking/Inference.png) | ![fps](Eye/ModelPerformance/Graphs/face_tracking/fps.png) |

#### Practical and empirical considerations:
Despite the favorable benchmark metrics, field tests reveal some limitations compared to YuNet:
- Lowering the *confidence* threshold introduced false positives (shadows or background elements mistaken for faces).
- At medium distances (2-3 meters), the model shows lower accuracy compared to close-range detection (< 1 meter).
- The distance estimation constant was calibrated using YuNet's bounding box, making it less accurate with the proportions returned by BlazeFace.

### Version 2.0:
In this version, the rover no longer follows a face but a pose detected within the frame. 
The pose that will be tracked is the one closest to the center.

Pose detection is delegated to a specialized AI model. To select this model, a comparison between 3 models was carried out:
MediaPipePose, YoLov8Pose and RTMPose. As will be seen from the comparison, prioritizing fps, MediaPipe pose is the most suitable choice.

This version integrates the use of **multithreading**. The threads are: the main thread, the thread dedicated to image capture and the thread dedicated to MediaPipePose inference. The integration of **multithreading**, as shown in the comparison, leads to a slight improvement (approximately 5%, approximately +1fps) compared to the non-threaded version, at the cost of higher CPU usage. 

#### Model performance comparison (MediaPipePose vs YoLov8Pose vs RTMPose)

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/pose_tracking/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/pose_tracking/RAM.png) |

| Inference Latency | FPS |
| :---: | :---: |
| ![Inference_Latency_ms](Eye/ModelPerformance/Graphs/pose_tracking/Inference.png) | ![fps](Eye/ModelPerformance/Graphs/pose_tracking/fps.png) |

#### Threaded and non-threaded performance comparison

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/thread_vs_non_thread/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/thread_vs_non_thread/RAM.png) |

| FPS |
| :---: |
| ![fps](Eye/ModelPerformance/Graphs/thread_vs_non_thread/fps.png) |

#### Practical and empirical considerations:
Distance estimation is based on measurements taken on multiple people at the same distance of **100 cm**. The measurement used is the distance between the shoulders. Using this distance leads to estimation problems due to the rotation of the target. Furthermore, this measurement cannot be used when the target is viewed in profile. To avoid these problems, the rover discards all measurements that fall below a stability threshold.

The pose that will be tracked is the one closest to the center. However, this means that if a subject other than the target passes in front of the target, that subject becomes the new target.

### Version 3.0:
This version integrates identification to confirm the target and the use of a dedicated sensor to determine the target's distance.

Identification takes place across 3 layers: spatial continuity, color-based identification and finally facial identification.
Identification introduces an imprinting phase in which the rover detects and stores the relevant characteristics of the person closest to the center of the frame. During this phase, the subject must remain still and free from even partial occlusions.
The stored characteristics are the average color of the shirt and facial features.

Spatial continuity constitutes the first layer and allows the target to be recognized by tracking its position within the frame starting from the last successful identification.
Spatial continuity eliminates the need to select the pose closest to the center for tracking, instead selecting the one closest to the previous position.

The second layer, color-based identification, serves to reduce the number of targets by eliminating those whose shirts are not similar in color to the stored one. This serves to reduce the workload in the third identification phase.

The third layer is facial identification. In this phase, each pose is compared with the stored facial data. If a match is obtained, the position is updated and the process returns to the first layer. If no match is obtained, the process restarts from the second layer until a match is obtained.

Distance estimation no longer relies on empirical measurements to estimate the target's distance, but instead uses a **VL53L0X** sensor dedicated to this purpose.

Since distance measurement operations are blocking in this implementation, FreeRTOS was introduced to separate distance acquisition from rover control activities. Three tasks are currently defined: updating movement data, reading the distance sensor and movement control.

#### Face Identifiers performance comparison

The following tests compare three facial recognition algorithms:

- **LBPH** (Local Binary Patterns Histograms)
- **MACE** (Minimum Average Correlation Energy)
- **SFace** (Specialized AI model)

The tests were performed using two different image resolutions: `680×480` and `1024×768`.

The following metrics were collected:

| Metric | Description |
|---|---|
| True Positive Rate (TPR) | Percentage of positive samples correctly identified. |
| False Positive Rate (FPR) | Percentage of negative samples incorrectly classified as positive. |
| Accuracy | Percentage of correct classifications across all samples. |
| Precision | Percentage of positive identifications that are correct. |
| Average TP Score | Average score obtained on correctly identified positive samples. |
| Average FP Score | Average score obtained on negative samples incorrectly classified as positive. |

---

##### 1. LBPH

LBPH was evaluated using two grid configurations (`4×4` and `8×8`) and two different image resolutions.
The results for the `8×8` grid were collected using a custom threshold.

| Configuration | TPR | FPR | Accuracy | Precision | Avg. TP Score | Avg. FP Score |
|---|---:|---:|---:|---:|---:|---:|
| 4×4 – 680×480 | 0.184 | 0.709 | 0.228 | 0.273 | 0.8171 | 0.8064 |
| 4×4 – 1024×768 | 0.978 | 0.560 | 0.738 | 0.684 | 0.8676 | 0.8097 |
| 8×8 – 680×480 | 0.990 | 0.000 | **0.995** | **1.000** | 0.7241 | N/A |
| 8×8 – 1024×768 | 1.000 | 0.081 | 0.959 | 0.923 | 0.7363 | 0.6576 |

---

##### 2. MACE

This algorithm, in its implementation within the **cv2** library, does not allow the threshold to be modified.

| Resolution | TPR | FPR | Accuracy | Precision | Avg. TP Score | Avg. FP Score |
|---|---:|---:|---:|---:|---:|---:|
| 680×480 | 0.670 | 0.000 | 0.849 | 1.000 | N/A | N/A |
| 1024×768 | 0.562 | 0.027 | 0.776 | 0.950 | N/A | N/A |

---

##### 3. SFace

| Resolution | TPR | FPR | Accuracy | Precision | Avg. TP Score | Avg. FP Score |
|---|---:|---:|---:|---:|---:|---:|
| 680×480 | 0.995 | 0.870 | 0.584 | 0.559 | 0.6820 | 0.9305 |
| 1024×768 | 1.000 | 0.960 | 0.477 | 0.466 | 0.6252 | 0.9143 |

---

##### Notes

- `N/A` indicates that the value is unavailable or could not be calculated.
- The reported scores correspond to the results returned by the evaluation script.
- The Average TP Score and Average FP Score values must be interpreted according to the scoring system used by each algorithm.

#### Empirical considerations

An initial implementation involved performing identification on every frame. This solution led to a reduction in FPS and a deterioration in the rover's behavior: movement remained suspended until identification was successfully completed, alternating brief periods of movement with prolonged periods of inactivity.

The introduction of spatial continuity solves this problem by confirming the target only when a pose collision occurs.

---

## Usage
1. Turn on the rover.
2. Wait for the imprinting phase to complete. It is recommended to move your face slightly for better identification
3. The robot will begin detecting the body and moving autonomously, attempting to maintain a distance between **100 cm and 160 cm** from the target.

---

## REPO
- `/Body`: C++ / PlatformIO code for motor control (ESP32).
- `/Body/src/MotionState`: Code defining the rover's states.
- `/Body/src/Motors`: Code related to wheel control.
- `/Body/src/Pan_Tilt`: Code related to the control of the Pan_Tilt mechanism.
- `/Body/src/ToF`: Code related to the **VL53L0X** sensor.
- `/Body/src/utils`: Utility code that connects the various modules.
- `/Eye`: Python code for computer vision and camera management (Raspberry Pi 5).
- `/Eye/Distance`: Measurements at **100 cm** used to estimate the distance from the target.
- `/Eye/ModelPerformance`: Benchmarks and graphs on model performance.
- `/Eye/Models`: AI models used for inference.
- `/Eye/Identifier`: Code related to identification systems
- `/Eye/TargetDetection`: Code related to pose detection within frames.
- `/Eye/TargetSelection`: Code related to target selection.
- `/Eye/TargetTracking`: Code related to target tracking.

---

## License
Distributed under the **MIT** license. See the [`LICENSE`](LICENSE) file for details.