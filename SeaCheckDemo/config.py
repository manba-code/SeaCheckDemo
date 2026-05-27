import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sea-check-demo-secret-key')
    DATABASE_PATH = os.path.join(BASE_DIR, 'sea_check.db')

    CAMERA_INDEX = 0
    CAMERA_FPS = 15

    FACE_WEIGHT = 0.5
    POSE_WEIGHT = 0.3
    SPEECH_WEIGHT = 0.2

    WARNING_DURATION_LEVEL2 = 60
    WARNING_DURATION_LEVEL3 = 180

    SOCKETIO_ASYNC_MODE = 'threading'
