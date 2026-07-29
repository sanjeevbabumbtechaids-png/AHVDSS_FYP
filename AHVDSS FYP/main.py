# ============================================================
#  AUTONOMOUS HUMAN VIOLENCE DETECTION IN SMART SURVEILLANCE
#  Main Program — v2.0 (GUI-enabled)
#
#  Features:
#    - Live camera monitoring
#    - Open video files from file manager
#    - Open image files from file manager
#    - Real-time Roboflow analysis with overlay
# ============================================================

import cv2
import sys
import threading
import tempfile
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    from PIL import Image, ImageTk
except ImportError:
    print("[ERROR] Pillow is required for GUI display. Run: pip install pillow")
    sys.exit(1)

# --- Local Modules ---
import config
from alert_manager   import AlertManager
from video_recorder  import VideoRecorder
from display_manager import DisplayManager

# --- Roboflow SDK ---
try:
    from inference_sdk import InferenceHTTPClient
except ImportError:
    print("[ERROR] inference_sdk not installed!")
    print("        Run: pip install inference")
    sys.exit(1)


# ============================================================
#  GLOBAL STATE
# ============================================================
state = {
    "is_violence" : False,
    "top_class"   : "Unknown",
    "confidence"  : 0.0,
    "detections"  : [],
}
state_lock = threading.Lock()
client = None


def run_inference_on_frame(frame) -> dict:
    """
    Save the OpenCV frame as a temp JPEG and send it to Roboflow.
    """
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp_path = tmp.name
        cv2.imwrite(tmp_path, frame)

        result = client.run_workflow(
            workspace_name = config.WORKSPACE,
            workflow_id    = config.WORKFLOW_ID,
            images         = { config.IMAGE_INPUT: tmp_path },
            parameters     = { "classes": config.CLASSES_PARAM },
            use_cache      = config.USE_CACHE
        )
        return result

    except Exception as e:
        print(f"[INFERENCE] Error: {e}")
        return {}
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def parse_result(result) -> tuple:
    top_class  = "Unknown"
    confidence = 0.0
    detections = []
    is_violence = False

    try:
        if isinstance(result, list) and len(result) > 0:
            output = result[0]
        elif isinstance(result, dict):
            output = result
        else:
            return False, "Unknown", 0.0, []

        preds = output.get("predictions", [])
        if preds:
            best = max(preds, key=lambda p: p.get("confidence", 0.0), default=None)
            if best:
                top_class  = best.get("class", "Unknown")
                confidence = best.get("confidence", 0.0)
                detections = preds
        elif "class" in output:
            top_class  = output["class"]
            confidence = output.get("confidence", 0.0)
        elif "top" in output:
            top_class  = output["top"]
            confidence = output.get("confidence", 0.0)

        is_violence = any(
            top_class.lower() == vc.lower()
            for vc in config.VIOLENCE_CLASSES
        )

    except Exception as e:
        print(f"[PARSE] Error parsing result: {e}")
        print(f"[PARSE] Raw result: {result}")

    return is_violence, top_class, confidence, detections


class ViolenceDetectionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AHVDSS - Violence Detection Control Panel")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.alert_mgr   = AlertManager()
        self.recorder    = VideoRecorder()
        self.display_mgr = DisplayManager()

        self.capture           = None
        self.source_type       = None
        self.source_path       = ""
        self.frame_count       = 0
        self.inference_running = False
        self.current_frame     = None
        self.current_annotated = None
        self.photo_image       = None

        self.status_text    = tk.StringVar(value="Ready")
        self.source_text    = tk.StringVar(value="Source: None")
        self.result_text    = tk.StringVar(value="Class: Unknown | Conf: 0.0%")
        self.alert_text     = tk.StringVar(value="Alerts: 0")
        self.record_text    = tk.StringVar(value="Recording: OFF")

        self.build_gui()
        self.print_banner()
        self.init_roboflow()
        self.root.after(30, self.update_loop)

    def print_banner(self):
        print("\n" + "=" * 62)
        print("   AUTONOMOUS HUMAN VIOLENCE DETECTION")
        print("   IN SMART SURVEILLANCE — GUI MODE")
        print("=" * 62)
        print(f"   API URL    : {config.API_URL}")
        print(f"   Workspace  : {config.WORKSPACE}")
        print(f"   Workflow   : {config.WORKFLOW_ID}")
        print(f"   Classes    : {config.CLASSES_PARAM}")
        print(f"   Resolution : {config.RESOLUTION_W}x{config.RESOLUTION_H}")
        print(f"   Save Video : {'YES (violence only)' if config.SAVE_ON_VIOLENCE_ONLY else 'YES (always)' if config.SAVE_VIDEO else 'NO'}")
        print(f"   Email Alert: {'YES' if config.EMAIL_ALERTS_ENABLED else 'NO'}")
        print("   Use buttons to start live camera, open video, or open image.")
        print("=" * 62 + "\n")

    def init_roboflow(self):
        global client
        print("[SYSTEM] Connecting to Roboflow...")
        client = InferenceHTTPClient(
            api_url = config.API_URL,
            api_key = config.API_KEY
        )
        print("[SYSTEM] ✔ Roboflow client ready.")

    def build_gui(self):
        control_frame = ttk.Frame(self.root, padding=(12, 12, 8, 0))
        control_frame.grid(row=0, column=0, sticky="ew")

        ttk.Button(control_frame, text="Start Live Camera", command=self.start_live).grid(row=0, column=0, padx=4, pady=4)
        ttk.Button(control_frame, text="Open Video File", command=self.open_video_file).grid(row=0, column=1, padx=4, pady=4)
        ttk.Button(control_frame, text="Open Image File", command=self.open_image_file).grid(row=0, column=2, padx=4, pady=4)
        ttk.Button(control_frame, text="Stop", command=self.stop_source).grid(row=0, column=3, padx=4, pady=4)

        self.video_panel = ttk.Label(self.root)
        self.video_panel.grid(row=1, column=0, padx=12, pady=12)

        status_frame = ttk.Frame(self.root, padding=(12, 0, 12, 12))
        status_frame.grid(row=2, column=0, sticky="ew")
        status_frame.columnconfigure(0, weight=1)
        status_frame.columnconfigure(1, weight=1)

        ttk.Label(status_frame, textvariable=self.source_text).grid(row=0, column=0, sticky="w")
        ttk.Label(status_frame, textvariable=self.status_text).grid(row=0, column=1, sticky="w")
        ttk.Label(status_frame, textvariable=self.result_text).grid(row=1, column=0, sticky="w", pady=(4,0))
        ttk.Label(status_frame, textvariable=self.alert_text).grid(row=1, column=1, sticky="w", pady=(4,0))
        ttk.Label(status_frame, textvariable=self.record_text).grid(row=2, column=0, sticky="w", pady=(4,0))

        self.root.bind('<q>', lambda event: self.on_close())
        self.root.bind('<Q>', lambda event: self.on_close())

    def start_live(self):
        self.stop_source()
        self.capture = cv2.VideoCapture(config.CAMERA_INDEX)

        if not self.capture.isOpened():
            messagebox.showerror("Camera Error", "Cannot open camera. Check CAMERA_INDEX in config.py.")
            self.capture = None
            return

        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH,  config.RESOLUTION_W)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, config.RESOLUTION_H)

        self.source_type = "live"
        self.source_path = f"Camera #{config.CAMERA_INDEX}"
        self.frame_count = 0
        self.status_text.set("Live camera started")
        self.source_text.set(f"Source: {self.source_path}")
        print(f"[SYSTEM] Live camera started (index {config.CAMERA_INDEX}).")

    def open_video_file(self):
        path = filedialog.askopenfilename(
            title="Open video file",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv *.webm"), ("All files", "*")]
        )
        if not path:
            return

        self.stop_source()
        self.capture = cv2.VideoCapture(path)
        if not self.capture.isOpened():
            messagebox.showerror("Video Error", "Cannot open selected video file.")
            self.capture = None
            return

        self.source_type = "video"
        self.source_path = path
        self.frame_count = 0
        self.status_text.set("Video file opened")
        self.source_text.set(f"Source: {os.path.basename(path)}")
        print(f"[SYSTEM] Video file opened: {path}")

    def open_image_file(self):
        path = filedialog.askopenfilename(
            title="Open image file",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"), ("All files", "*")]
        )
        if not path:
            return

        frame = cv2.imread(path)
        if frame is None:
            messagebox.showerror("Image Error", "Cannot read selected image file.")
            return

        self.stop_source()
        self.source_type = "image"
        self.source_path = path
        self.frame_count = 0
        self.current_frame = frame
        self.status_text.set("Image loaded")
        self.source_text.set(f"Source: {os.path.basename(path)}")
        print(f"[SYSTEM] Image file opened: {path}")
        self.process_frame(frame, force_inference=True)

    def stop_source(self):
        if self.capture is not None:
            self.capture.release()
            self.capture = None

        if self.recorder.is_recording:
            self.recorder.stop()

        self.source_type = None
        self.source_path = ""
        self.frame_count = 0
        self.current_frame = None
        self.current_annotated = None
        self.status_text.set("Stopped")
        self.source_text.set("Source: None")
        self.record_text.set("Recording: OFF")
        print("[SYSTEM] Capture stopped.")

    def update_loop(self):
        if self.source_type in ("live", "video") and self.capture is not None:
            ret, frame = self.capture.read()
            if ret:
                self.process_frame(frame)
            else:
                if self.source_type == "video":
                    self.status_text.set("Video playback ended")
                    print("[SYSTEM] Video playback ended.")
                self.stop_source()

        elif self.source_type == "image" and self.current_annotated is not None:
            self.show_image(self.current_annotated)

        self.root.after(30, self.update_loop)

    def process_frame(self, frame, force_inference: bool = False):
        self.frame_count += 1

        with state_lock:
            is_violence = state["is_violence"]
            top_class   = state["top_class"]
            confidence  = state["confidence"]
            detections  = state["detections"]

        h, w = frame.shape[:2]
        if config.SAVE_VIDEO and self.source_type in ("live", "video"):
            if is_violence:
                if config.SAVE_ON_VIOLENCE_ONLY and not self.recorder.is_recording:
                    self.recorder.start(w, h, label="VIOLENCE")
            else:
                if config.SAVE_ON_VIOLENCE_ONLY and self.recorder.is_recording:
                    self.recorder.stop()
                if not config.SAVE_ON_VIOLENCE_ONLY and not self.recorder.is_recording:
                    self.recorder.start(w, h, label="continuous")

        annotated = self.display_mgr.draw(
            frame.copy(),
            is_violence  = is_violence,
            top_class    = top_class,
            confidence   = confidence,
            alert_count  = self.alert_mgr.alert_count,
            detections   = detections,
            is_recording = self.recorder.is_recording
        )

        if self.recorder.is_recording and self.source_type in ("live", "video"):
            self.recorder.write(annotated)

        self.current_annotated = annotated
        self.show_image(annotated)
        self.update_status_labels()

        if (force_inference or (self.source_type in ("live", "video") and self.frame_count % 5 == 0)) and not self.inference_running:
            self.start_inference(frame.copy())

    def show_image(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(rgb)
        max_width = 1000
        max_height = 600
        if image.width > max_width or image.height > max_height:
            scale = min(max_width / image.width, max_height / image.height)
            image = image.resize((int(image.width * scale), int(image.height * scale)), Image.Resampling.LANCZOS)

        self.photo_image = ImageTk.PhotoImage(image=image)
        self.video_panel.configure(image=self.photo_image)

    def start_inference(self, frame):
        self.inference_running = True
        threading.Thread(target=self.inference_worker, args=(frame,), daemon=True).start()

    def inference_worker(self, frame):
        try:
            result = run_inference_on_frame(frame)
            is_violence, top_class, confidence, detections = parse_result(result)

            with state_lock:
                state["is_violence"] = is_violence
                state["top_class"]   = top_class
                state["confidence"]  = confidence
                state["detections"]  = detections

            status = "VIOLENCE" if is_violence else "Normal"
            print(f"[RESULT] {status} | Class: {top_class} | Conf: {confidence:.1%}")

            if is_violence:
                self.alert_mgr.trigger(top_class, confidence)
            else:
                self.alert_mgr.reset()

        except Exception as e:
            print(f"[THREAD] Inference worker error: {e}")
        finally:
            self.inference_running = False

    def update_status_labels(self):
        with state_lock:
            self.result_text.set(f"Class: {state['top_class']} | Conf: {state['confidence']:.1%}")
        self.alert_text.set(f"Alerts: {self.alert_mgr.alert_count}")
        self.record_text.set("Recording: ON" if self.recorder.is_recording else "Recording: OFF")

    def on_close(self):
        self.stop_source()
        self.root.quit()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ViolenceDetectionApp(root)
    root.mainloop()
