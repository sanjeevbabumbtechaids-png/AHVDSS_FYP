import os
from config import ULTRALYTICS_API_KEY


def build_command():
    return (
        'yolo train '
        'model="ul://ultralytics/yolo26/yolo26n" '
        'data="ul://sanjeev-babu-mbtech-aids/datasets/violence-detection" '
        'task="detect" '
        'epochs=100 '
        'batch=-1 '
        'imgsz=640 '
        'project="sanjeev-babu-mbtech-aids/example-project"'
    )


if __name__ == "__main__":
    os.environ["ULTRALYTICS_API_KEY"] = ULTRALYTICS_API_KEY
    print("[TRAIN] Using Ultralytics API key from config.py")
    print("[TRAIN] Command:")
    print(build_command())
