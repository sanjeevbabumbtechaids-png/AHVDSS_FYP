# ============================================================
#        VIOLENCE DETECTION SYSTEM - ALERT MANAGER
# ============================================================

import time
import threading
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import config

class AlertManager:
    """
    Handles all alert operations:
    - Sound alert (beep / wav file)
    - Email alert (optional)
    - Alert cooldown to avoid spam
    """

    def __init__(self):
        self.last_alert_time = 0
        self.alert_active    = False
        self.alert_count     = 0
        self._sound_available = False
        self._load_sound()

    # ----------------------------------------------------------
    # SOUND SETUP
    # ----------------------------------------------------------
    def _load_sound(self):
        """Try to load pygame mixer for sound alerts."""
        try:
            import pygame
            pygame.mixer.init()
            if os.path.exists(config.ALERT_SOUND_FILE):
                pygame.mixer.music.load(config.ALERT_SOUND_FILE)
                self._sound_available = True
                print(f"[ALERT] Sound file loaded: {config.ALERT_SOUND_FILE}")
            else:
                print(f"[ALERT] Sound file not found: {config.ALERT_SOUND_FILE}")
                print("[ALERT] Will use system beep as fallback.")
        except ImportError:
            print("[ALERT] pygame not installed. Using system beep fallback.")
        except Exception as e:
            print(f"[ALERT] Sound init error: {e}")

    # ----------------------------------------------------------
    # TRIGGER ALERT
    # ----------------------------------------------------------
    def trigger(self, class_name: str, confidence: float):
        """
        Call this when violence is detected.
        Respects cooldown to avoid repeated alerts.
        """
        now = time.time()
        if now - self.last_alert_time < config.ALERT_COOLDOWN_SEC:
            return  # Still in cooldown

        self.last_alert_time = now
        self.alert_active    = True
        self.alert_count    += 1

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n🚨 [ALERT #{self.alert_count}] VIOLENCE DETECTED!")
        print(f"   Class      : {class_name}")
        print(f"   Confidence : {confidence:.1%}")
        print(f"   Time       : {timestamp}\n")

        # Run sound + email in background threads
        threading.Thread(target=self._play_sound,  daemon=True).start()
        if config.EMAIL_ALERTS_ENABLED:
            threading.Thread(
                target=self._send_email,
                args=(class_name, confidence, timestamp),
                daemon=True
            ).start()

    def reset(self):
        """Call when scene returns to normal."""
        self.alert_active = False

    # ----------------------------------------------------------
    # SOUND ALERT
    # ----------------------------------------------------------
    def _play_sound(self):
        try:
            if self._sound_available:
                import pygame
                pygame.mixer.music.play()
                time.sleep(3)
            else:
                # Fallback: system beep
                print("\a\a\a")  # Terminal bell
        except Exception as e:
            print(f"[ALERT] Sound play error: {e}")

    # ----------------------------------------------------------
    # EMAIL ALERT (Optional)
    # ----------------------------------------------------------
    def _send_email(self, class_name: str, confidence: float, timestamp: str):
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"🚨 VIOLENCE DETECTED - {timestamp}"
            msg["From"]    = config.SENDER_EMAIL
            msg["To"]      = config.RECEIVER_EMAIL

            html_body = f"""
            <html><body style="font-family:Arial; background:#1a1a1a; color:#fff; padding:20px;">
                <h2 style="color:#ff3333;">🚨 VIOLENCE DETECTED</h2>
                <table style="border-collapse:collapse; width:100%;">
                    <tr><td style="padding:8px; border:1px solid #444;"><b>Class</b></td>
                        <td style="padding:8px; border:1px solid #444; color:#ff6666;">{class_name}</td></tr>
                    <tr><td style="padding:8px; border:1px solid #444;"><b>Confidence</b></td>
                        <td style="padding:8px; border:1px solid #444;">{confidence:.1%}</td></tr>
                    <tr><td style="padding:8px; border:1px solid #444;"><b>Timestamp</b></td>
                        <td style="padding:8px; border:1px solid #444;">{timestamp}</td></tr>
                </table>
                <p style="color:#aaa; margin-top:20px;">Violence Detection System - Auto Alert</p>
            </body></html>
            """
            msg.attach(MIMEText(html_body, "html"))

            with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
                server.starttls()
                server.login(config.SENDER_EMAIL, config.SENDER_APP_PASSWORD)
                server.sendmail(config.SENDER_EMAIL, config.RECEIVER_EMAIL, msg.as_string())
            print(f"[EMAIL] Alert sent to {config.RECEIVER_EMAIL}")

        except Exception as e:
            print(f"[EMAIL] Failed to send: {e}")
