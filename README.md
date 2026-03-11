# 🦯 Blind Navigation Assistant

Blind Navigation Assistant is a real-time computer vision application designed to help visually impaired users navigate their surroundings.  
The system detects objects through a webcam, estimates their distance, determines their direction, and provides spoken alerts.

All processing runs locally on the device without requiring internet connectivity.

---

# 🚀 Features

- Real-time object detection using **YOLOv8**
- Distance estimation using a **pinhole camera model**
- Direction detection (**left / center / right**)
- Voice alerts using **offline text-to-speech (pyttsx3)**
- Visual display with bounding boxes and object information
- Screenshot capture functionality
- Configurable parameters using **config.py**

---

# 🧠 How It Works

Pipeline:

Webcam Frame  
↓  
YOLOv8 Object Detection  
↓  
Bounding Box Measurement  
↓  
Distance Estimation  
↓  
Direction Classification  
↓  
Voice Alert Generation  
↓  
Visual Display with HUD

Distance estimation uses the pinhole camera model:

distance = (real_object_height × focal_length) / bounding_box_height

---

# 📦 Requirements

- Python **3.10+**
- Webcam

Required Python libraries:

- opencv-python
- numpy
- ultralytics
- pyttsx3

All dependencies are listed in `requirements.txt`.

---

# ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/Madhu2312/blind_nav_assistant.git
cd blind_nav_assistant
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment (Windows):

```bash
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# ▶️ Run the Application

Start the program:

```bash
python detect_with_distance.py
```

The webcam will open and the system will begin detecting objects.

---

# 🎮 Keyboard Controls

| Key | Action |
|----|----|
| Q | Quit application |
| P | Pause / Resume detection |
| C | Capture screenshot |

Screenshots are saved in the **captures/** folder.

---

# ⚙️ Configuration

All configurable parameters are located in:

```
config.py
```

Examples of configurable settings:

- Model path
- Detection confidence threshold
- Camera index
- Danger distance threshold
- Voice settings

---

# 📁 Project Structure

```
blind_nav_assistant/

config.py
detect_with_distance.py
utils.py
requirements.txt
README.md
.gitignore

captures/
```

---

## 🚧 Future Improvements

Possible enhancements for future development:

* **GPS-based navigation support** to guide users toward destinations.
* **Improved distance estimation** using stereo cameras or depth sensors.
* **Mobile application version** so the system can run directly on smartphones.
* **Custom object training** for important obstacles such as stairs, potholes, and traffic signs.

# 📜 License

This project is provided for educational and experimental use.

