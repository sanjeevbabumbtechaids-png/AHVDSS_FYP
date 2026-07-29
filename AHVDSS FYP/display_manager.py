# ============================================================
#        VIOLENCE DETECTION SYSTEM - DISPLAY MANAGER
# ============================================================

import cv2
import numpy as np
from datetime import datetime
import config

class DisplayManager:
    """
    Draws all HUD elements on the video frame:
    - Status bar (GREEN = Safe / RED = Violence)
    - Detection boxes with labels
    - Timestamp & frame info
    - Alert banner when violence detected
    - Stats overlay (FPS, alert count, class)
    """

    def __init__(self):
        self.font       = cv2.FONT_HERSHEY_DUPLEX
        self.font_bold  = cv2.FONT_HERSHEY_SIMPLEX
        self.fps        = 0.0
        self._prev_tick = cv2.getTickCount()

    # ----------------------------------------------------------
    # UPDATE FPS
    # ----------------------------------------------------------
    def update_fps(self):
        now         = cv2.getTickCount()
        elapsed     = (now - self._prev_tick) / cv2.getTickFrequency()
        self.fps    = 1.0 / elapsed if elapsed > 0 else 0
        self._prev_tick = now

    # ----------------------------------------------------------
    # MAIN DRAW FUNCTION
    # ----------------------------------------------------------
    def draw(self, frame, is_violence: bool, top_class: str,
             confidence: float, alert_count: int,
             detections: list = None, motion_detected: bool = False,
             motion_boxes: list = None, is_recording: bool = False):
        """
        Draw complete HUD on the frame.
        Returns annotated frame.
        """
        h, w = frame.shape[:2]
        self.update_fps()

        # 1. Draw motion boxes (if any)
        if motion_detected and motion_boxes:
            self._draw_motion_boxes(frame, motion_boxes)

        # 2. Draw detection boxes (if any)
        if detections:
            self._draw_detections(frame, detections, is_violence)

        # 3. Top status bar
        self._draw_status_bar(frame, w, is_violence, top_class, confidence)

        # 4. Motion status overlay
        self._draw_motion_status(frame, motion_detected)

        # 5. Bottom info bar
        self._draw_bottom_bar(frame, w, h, alert_count, is_recording)

        # 6. Violence alert banner (flashing)
        if is_violence:
            self._draw_alert_banner(frame, w, h)

        # 7. Corner timestamp
        self._draw_timestamp(frame, w)

        return frame

    # ----------------------------------------------------------
    # STATUS BAR (TOP)
    # ----------------------------------------------------------
    def _draw_status_bar(self, frame, w, is_violence, top_class, confidence):
        color  = config.COLOR_VIOLENCE if is_violence else config.COLOR_SAFE
        status = "⚠ VIOLENCE DETECTED" if is_violence else "✔ NORMAL - SAFE"

        # Background bar
        cv2.rectangle(frame, (0, 0), (w, 55), (20, 20, 20), -1)
        cv2.rectangle(frame, (0, 0), (w, 55), color, 2)

        # Status dot
        dot_color = color
        cv2.circle(frame, (25, 27), 10, dot_color, -1)
        cv2.circle(frame, (25, 27), 10, (255,255,255), 1)

        # Status text
        cv2.putText(frame, status, (45, 37),
                    self.font, 0.85, color, 2)

        # Class + Confidence (right side)
        conf_text = f"Class: {top_class}  |  Conf: {confidence:.1%}"
        text_size = cv2.getTextSize(conf_text, self.font, 0.6, 1)[0]
        cv2.putText(frame, conf_text, (w - text_size[0] - 15, 35),
                    self.font, 0.6, (200, 200, 200), 1)

    # ----------------------------------------------------------
    # BOTTOM INFO BAR
    # ----------------------------------------------------------
    def _draw_bottom_bar(self, frame, w, h, alert_count, is_recording):
        bar_y = h - 40
        cv2.rectangle(frame, (0, bar_y), (w, h), (20, 20, 20), -1)
        cv2.rectangle(frame, (0, bar_y), (w, h), (60, 60, 60), 1)

        # FPS
        fps_text = f"FPS: {self.fps:.1f}"
        cv2.putText(frame, fps_text, (10, h - 12),
                    self.font, 0.55, (150, 255, 150), 1)

        # Alert count
        alert_text = f"Alerts: {alert_count}"
        alert_color = (0, 80, 255) if alert_count > 0 else (150, 150, 150)
        cv2.putText(frame, alert_text, (130, h - 12),
                    self.font, 0.55, alert_color, 1)

        # Recording indicator
        if is_recording:
            rec_x = w - 160
            cv2.circle(frame, (rec_x, h - 17), 7, (0, 0, 255), -1)
            cv2.putText(frame, "REC", (rec_x + 14, h - 12),
                        self.font, 0.55, (0, 0, 255), 1)

        # System name
        sys_text = "Violence Detection System v1.0"
        text_w = cv2.getTextSize(sys_text, self.font, 0.45, 1)[0][0]
        cv2.putText(frame, sys_text, (w // 2 - text_w // 2, h - 12),
                    self.font, 0.45, (100, 100, 100), 1)

    # ----------------------------------------------------------
    # VIOLENCE ALERT BANNER
    # ----------------------------------------------------------
    def _draw_alert_banner(self, frame, w, h):
        # Semi-transparent red overlay on edges
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 180), 6)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)

        # Flashing ALERT text (center)
        millis = cv2.getTickCount() / cv2.getTickFrequency() * 1000
        if int(millis / 400) % 2 == 0:  # Flash every 400ms
            banner_text = "!!! ALERT: VIOLENCE DETECTED !!!"
            text_size   = cv2.getTextSize(banner_text, self.font_bold, 1.1, 3)[0]
            x = w // 2 - text_size[0] // 2
            y = h // 2

            # Shadow
            cv2.putText(frame, banner_text, (x + 3, y + 3),
                        self.font_bold, 1.1, (0, 0, 0), 4)
            # Main text
            cv2.putText(frame, banner_text, (x, y),
                        self.font_bold, 1.1, (0, 0, 255), 3)

    # ----------------------------------------------------------
    # DETECTION BOXES
    # ----------------------------------------------------------
    def _draw_detections(self, frame, detections, is_violence):
        color = config.COLOR_VIOLENCE if is_violence else config.COLOR_SAFE
        for det in detections:
            try:
                x1 = int(det.get("x", 0) - det.get("width", 0)  / 2)
                y1 = int(det.get("y", 0) - det.get("height", 0) / 2)
                x2 = int(det.get("x", 0) + det.get("width", 0)  / 2)
                y2 = int(det.get("y", 0) + det.get("height", 0) / 2)

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, config.BOX_THICKNESS)

                label      = det.get("class", "")
                confidence = det.get("confidence", 0)
                label_text = f"{label} {confidence:.0%}"

                # Label background
                (lw, lh), _ = cv2.getTextSize(label_text, self.font, 0.55, 1)
                cv2.rectangle(frame, (x1, y1 - lh - 10), (x1 + lw + 6, y1), color, -1)
                cv2.putText(frame, label_text, (x1 + 3, y1 - 5),
                            self.font, 0.55, (255, 255, 255), 1)
            except Exception:
                continue

    # ----------------------------------------------------------
    # TIMESTAMP (TOP RIGHT CORNER)
    # ----------------------------------------------------------
    def _draw_timestamp(self, frame, w):
        ts = datetime.now().strftime("%d-%m-%Y  %H:%M:%S")
        text_w = cv2.getTextSize(ts, self.font, 0.5, 1)[0][0]
        cv2.putText(frame, ts, (w - text_w - 10, 80),
                    self.font, 0.5, (180, 180, 180), 1)

    # ----------------------------------------------------------
    # MOTION STATUS
    # ----------------------------------------------------------
    def _draw_motion_status(self, frame, motion_detected: bool):
        status = "MOTION DETECTED" if motion_detected else "NO MOTION"
        color  = config.COLOR_WARNING if motion_detected else config.COLOR_SAFE
        cv2.putText(frame, status, (10, 70), self.font, 0.75, color, 2)

    def _draw_motion_boxes(self, frame, motion_boxes: list):
        for x, y, w, h in motion_boxes:
            cv2.rectangle(frame, (x, y), (x + w, y + h), config.COLOR_WARNING, 2)
            cv2.putText(frame, "Motion", (x, y - 8),
                        self.font, 0.5, config.COLOR_WARNING, 1)
