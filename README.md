# FollowBot2

**FollowBot2** is the second version of [FollowBot](https://github.com/Andrevi001/FollowBot). It is a 2WD rover capable of following a specific person and executing simple commands through gestures.

Images are captured by a camera connected to a **Raspberry Pi 5** and processed locally using **Python** scripts that employ dedicated, ultra-lightweight **AI** models. The tracking and movement data calculated by the Pi 5 are sent via **UART** to an **ESP32** board, which handles the robot's kinematics and motor control.

---

## Technologies and Components

- **Raspberry Pi 5** for image capture and processing
- **ESP32** for movement control
- **2× 180° servos** for the pan/tilt mechanism
- **1× TB6612FNG** for motor control
- **2× DC gear motors** for the 2WD drivetrain
- **1× VL53L0X** distance sensor for measuring the distance to the target
- **1× LM2596** to power the "body"
- **1× 5V 10A DC-DC converter** to power the Pi 5 and ESP32
- **4× 18650 batteries** to power the system
- **Software & Tools**: Python, C++, PlatformIO

---

## Upgrades over FollowBot

FollowBot is a rover that follows a face while moving around and maintaining a distance of 120–170 cm from the target.

Image processing is performed by a server that receives the images captured by the rover and returns movement data.

### Other Limitations of FollowBot:

- Unpredictable behavior when multiple faces are present in the frame.
- Permanent loss of tracking when the subject leaves the field of view.
- Jerky chassis movement to center the target when the pan servo reaches its travel limit, resulting in a sudden 90° turn.

### Improvements Introduced in FollowBot2:

- **Hardware**: Integrating the Raspberry Pi 5 onboard eliminates dependence on an external server and Wi-Fi network, enabling local processing. The new gear motors provide smoother movement.
- **Software**: Optimized kinematic control.

### New Features:

- Facial recognition
- Tracking people from behind
- Gesture control

---

## Versions

The proposed features are being developed across multiple versions.

### Version 1.0:

In this release, the robot follows a face detected within the frame.

As with FollowBot, this version behaves unpredictably when multiple faces are present.

The original rover used YuNet for face detection. In this version, I decided to try an alternative model: MediaPipe/BlazeFace. Comparing the two models showed better performance in the benchmarks after tuning the *confidence* threshold.

#### Model Performance Comparison (YuNet vs BlazeFace)

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/face_tracking/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/face_tracking/RAM.png) |

| Inference Latency | FPS |
| :---: | :---: |
| ![Inference_Latency_ms](Eye/ModelPerformance/Graphs/face_tracking/Inference.png) | ![fps](Eye/ModelPerformance/Graphs/face_tracking/fps.png) |

#### Practical and Empirical Observations:

Despite favorable benchmark metrics, field tests revealed some limitations compared to YuNet:

- Lowering the *confidence* threshold introduced false positives, such as shadows or background elements mistaken for faces.
- At medium distances (2–3 meters), the model is less accurate than at close range (< 1 meter).
- The distance estimation constant was calibrated using YuNet's bounding box, making it less accurate with the proportions returned by BlazeFace.

### Version 2.0:

In this version, the rover follows a pose detected within the frame rather than a face.

The pose selected for tracking is the one closest to the center of the frame.

Pose detection is handled by a specialized AI model. To select the model, I compared three models: MediaPipe Pose, YOLOv8 Pose, and RTMPose. As the comparison below shows, prioritizing FPS, MediaPipe Pose is the most suitable choice.

This version introduces **multithreading**. The threads are the main thread, a dedicated image capture thread, and a dedicated MediaPipe Pose inference thread. As shown in the comparison, integrating **multithreading** provides a slight improvement (approximately 5%, or +1 FPS) over the non-threaded version, at the cost of higher CPU usage.

#### Model Performance Comparison (MediaPipe Pose vs YOLOv8 Pose vs RTMPose)

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/pose_tracking/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/pose_tracking/RAM.png) |

| Inference Latency | FPS |
| :---: | :---: |
| ![Inference_Latency_ms](Eye/ModelPerformance/Graphs/pose_tracking/Inference.png) | ![fps](Eye/ModelPerformance/Graphs/pose_tracking/fps.png) |

#### Threaded vs Non-Threaded Performance Comparison

| CPU Usage | RAM Usage |
| :---: | :---: |
| ![CPU_Percent](Eye/ModelPerformance/Graphs/thread_vs_non_thread/CPU.png) | ![RAM_MB](Eye/ModelPerformance/Graphs/thread_vs_non_thread/RAM.png) |

| FPS |
| :---: |
| ![fps](Eye/ModelPerformance/Graphs/thread_vs_non_thread/fps.png) |

#### Practical and Empirical Observations:

Distance estimation is based on measurements taken from multiple people at the same distance of **100 cm**. The measurement used is the distance between the shoulders. Using this measurement causes estimation errors when the target rotates. Furthermore, this measurement cannot be used when the target is viewed from the side. To avoid these issues, the rover discards all measurements below a predefined stability threshold.

The pose selected for tracking is the one closest to the center. However, this means that if a different person passes in front of the target, that person becomes the new target.

### Version 3.0:

This version introduces target identification to confirm the tracked subject, as well as a dedicated sensor to determine the distance to the target.

Identification takes place in three layers: spatial continuity, color identification, and finally facial identification.

Identification introduces an imprinting phase during which the rover detects and stores the relevant characteristics of the person closest to the center of the frame. During this phase, the subject must remain still and must not be partially occluded.

The stored characteristics are the average color of the shirt and facial features.

Spatial continuity is the first layer and allows the rover to recognize the target by tracking its position in the frame based on the last successful identification.

Spatial continuity eliminates the need to select the pose closest to the center for tracking. Instead, the pose closest to the previously detected position is selected.

The second layer, color identification, reduces the number of candidates by discarding those whose shirts are not a similar color to the one stored. This reduces the processing load in the third identification stage.

The third layer is facial identification. In this phase, each pose is compared with the stored facial data. If a match is found, the target's position is updated and the process returns to the first layer. If no match is found, the process starts again from the second layer and repeats until a match is found.

Distance measurement no longer relies on empirical measurements to estimate the distance to the target. Instead, it uses a dedicated **VL53L0X** sensor.

Since distance measurement operations are blocking in this implementation, FreeRTOS has been introduced to separate distance acquisition from the rover's control activities. Three tasks are currently defined: movement data updates, distance sensor readings, and movement control.

#### Face Identifier Performance Comparison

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
| Accuracy | Percentage of correct classifications over the total number of samples. |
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

In the OpenCV (`cv2`) implementation of this algorithm, the threshold cannot be modified.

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
- Average TP Score and Average FP Score values must be interpreted according to the scoring system used by each algorithm.

#### Empirical Observations

An initial implementation performed identification on every frame. This solution resulted in a reduction in FPS and worsened the rover's behavior: movement remained suspended until an identification was successfully completed, alternating between short periods of movement and prolonged periods of inactivity.

The introduction of spatial continuity solves this problem by confirming the target only when pose overlap occurs.

---

## Usage

1. Turn on the robot.
2. Wait for the imprinting phase to finish. Slightly moving your face is recommended to obtain a better identification.
3. The robot will begin detecting the body and moving autonomously, attempting to maintain a distance of **100–160 cm** from the target.

---

## REPO

- `/Body`: C++ / PlatformIO code for motor control (ESP32).
- `/Body/src/MotionState`: Code defining the rover's states.
- `/Body/src/Motors`: Code related to wheel control.
- `/Body/src/Pan_Tilt`: Code related to pan/tilt mechanism control.
- `/Body/src/ToF`: Code related to the **VL53L0X** sensor.
- `/Body/src/utils`: Utility code that brings the various modules together.
- `/Eye`: Python code for computer vision and camera management (Raspberry Pi 5).
- `/Eye/Distance`: Measurements taken at **100 cm**, used to estimate the distance to the target.
- `/Eye/ModelPerformance`: Model performance benchmarks and graphs.
- `/Eye/Models`: AI models used for inference.
- `/Eye/Identifier`: Code related to the identification systems.
- `/Eye/TargetDetection`: Code related to pose detection in frames.
- `/Eye/TargetSelection`: Code related to target selection.
- `/Eye/TargetTracking`: Code related to target tracking.

---

## License

Distributed under the **MIT** license. See the [`LICENSE`](LICENSE) file for details.