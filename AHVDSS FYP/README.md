# Autonomous Human Violence Detection in Smart Surveillance

Real-time AI-powered public place surveillance using Roboflow `run_workflow` API + OpenCV.

---

## Project Structure

```
violence_detection_project/
│
├── main.py               ← ▶ RUN THIS FILE
├── config.py             ← All settings and API credentials
├── alert_manager.py      ← Sound + email alerts
├── video_recorder.py     ← Save MP4 evidence clips
├── display_manager.py    ← HUD overlay on monitoring screen
├── requirements.txt      ← Python dependencies
├── alert_sound.wav       ← ⚠ ADD YOUR ALARM SOUND FILE HERE
└── saved_videos/         ← Auto-created folder for recordings
```

---

## Roboflow API Details (v2.0)

| Setting | Value |
|---|---|
| API URL | `https://serverless.roboflow.com` |
| API Key | `p5Fr0gMJJSPWAcmJFO3L` |
| Workspace | `loki-ellz7` |
| Workflow ID | `general-segmentation-api-2` |
| Classes | `non_violence, violence` |
| Method | `client.run_workflow()` |

---

## Setup Steps

### 1. Install Dependencies
```bash
conda activate your_env_name
pip install -r requirements.txt
```

### 2. Set your Ultralytics API key
For training with the Ultralytics CLI, set the key in your shell:

```bash
export ULTRALYTICS_API_KEY="ul_017af9cae050084c1917e8bfae2efeaf7f6a514e"
```

On Windows PowerShell, use:

```powershell
$env:ULTRALYTICS_API_KEY="ul_017af9cae050084c1917e8bfae2efeaf7f6a514e"
```

### 2. Add Alert Sound
- Download any alarm `.wav` sound file
- Rename it to `alert_sound.wav`
- Place it in the project folder

### 3. Configure Settings (config.py)
```python
# Already set with your new API:
API_KEY     = "p5Fr0gMJJSPWAcmJFO3L"
WORKSPACE   = "loki-ellz7"
WORKFLOW_ID = "general-segmentation-api-2"
```

### 4. Run the Program
```bash
python main.py
```

---

## How the New API Works

```
Camera Frame → Save as temp .jpg → run_workflow() → Parse result → Classify → Alert
```

The system captures each frame from the webcam, sends it to Roboflow
using `client.run_workflow()`, parses the returned predictions, and
classifies the scene as **violence** or **normal**.

Inference runs every **5 frames** in a background thread so the
display stays smooth and responsive.

---

## Monitoring Screen Indicators

| Indicator | Meaning |
|---|---|
| GREEN bar — NORMAL SAFE | Normal activity detected |
| RED bar — VIOLENCE DETECTED | Violent activity detected |
| Flashing alert banner | Active violence alert |
| REC dot (bottom right) | Video is being saved |

---

## Controls

| Key | Action |
|---|---|
| `Q` | Quit the program cleanly |

---

## Enable Email Alerts (Optional)

In `config.py`:
```python
EMAIL_ALERTS_ENABLED = True
SENDER_EMAIL         = "youremail@gmail.com"
SENDER_APP_PASSWORD  = "your_16_digit_app_password"
RECEIVER_EMAIL       = "controlroom@gmail.com"
```

---

## Academic Info

**Project:** Autonomous Human Violence Detection in Smart Surveillance
**Degree:** B.Tech — Artificial Intelligence and Data Science
**College:** Sir Issac Newton College of Engineering and Technology
**University:** Anna University, Chennai — May 2026
**Team:** Dhanesh E · Viswanathan S · Bala S
**Guide:** Ms. Sindhuja M.E. | HOD: Mrs. K. Maheshwari M.E., (Ph.D)
