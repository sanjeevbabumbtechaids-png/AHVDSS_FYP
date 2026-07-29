# ============================================================
#        VIOLENCE DETECTION SYSTEM - VIDEO RECORDER
# ============================================================

import cv2
import os
from datetime import datetime
import config

class VideoRecorder:
    """
    Handles saving video clips to local drive.
    - Can record always OR only during violence events
    - Auto-names files with timestamp
    - Auto-creates output folder
    """

    def __init__(self):
        self.writer       = None
        self.is_recording = False
        self.current_file = None
        self.frame_count  = 0

        # Create output folder if missing
        os.makedirs(config.SAVED_VIDEOS_FOLDER, exist_ok=True)
        print(f"[RECORDER] Videos will be saved to: {os.path.abspath(config.SAVED_VIDEOS_FOLDER)}")

    # ----------------------------------------------------------
    # START RECORDING
    # ----------------------------------------------------------
    def start(self, frame_width: int, frame_height: int, label: str = "clip"):
        """Start a new video recording session."""
        if self.is_recording:
            return  # Already recording

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename  = f"{label}_{timestamp}.mp4"
        filepath  = os.path.join(config.SAVED_VIDEOS_FOLDER, filename)

        fourcc = cv2.VideoWriter_fourcc(*config.VIDEO_CODEC)
        self.writer = cv2.VideoWriter(
            filepath, fourcc, config.VIDEO_FPS,
            (frame_width, frame_height)
        )

        if self.writer.isOpened():
            self.is_recording = True
            self.current_file = filepath
            self.frame_count  = 0
            print(f"[RECORDER] ▶ Started recording: {filename}")
        else:
            print(f"[RECORDER] ❌ Failed to open writer for: {filepath}")
            self.writer = None

    # ----------------------------------------------------------
    # WRITE FRAME
    # ----------------------------------------------------------
    def write(self, frame):
        """Write a single frame to the current recording."""
        if self.is_recording and self.writer is not None:
            self.writer.write(frame)
            self.frame_count += 1

    # ----------------------------------------------------------
    # STOP RECORDING
    # ----------------------------------------------------------
    def stop(self):
        """Stop and finalize the current recording."""
        if self.is_recording and self.writer is not None:
            self.writer.release()
            self.writer       = None
            self.is_recording = False
            print(f"[RECORDER] ⏹ Stopped recording. Frames: {self.frame_count} | File: {self.current_file}")
            self.current_file = None
            self.frame_count  = 0

    # ----------------------------------------------------------
    # RELEASE
    # ----------------------------------------------------------
    def release(self):
        """Cleanup on program exit."""
        self.stop()
