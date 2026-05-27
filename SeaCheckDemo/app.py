import base64
import time
import threading

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import cv2
import numpy as np





from config import Config
from core.face_analyzer import FaceAnalyzer
from core.pose_analyzer import PoseAnalyzer
from core.speech_analyzer import SpeechAnalyzer
from core.emotion_engine import EmotionEngine
from core.warning_assessor import WarningAssessor
from core.suggestion_engine import SuggestionEngine
from database.db_manager import DatabaseManager

app = Flask(__name__)
app.config.from_object(Config)

socketio = SocketIO(app, async_mode='threading', cors_allowed_origins="*")

face_analyzer = FaceAnalyzer()
pose_analyzer = PoseAnalyzer()
speech_analyzer = SpeechAnalyzer()
emotion_engine = EmotionEngine(
    face_weight=Config.FACE_WEIGHT,
    pose_weight=Config.POSE_WEIGHT,
    speech_weight=Config.SPEECH_WEIGHT,
)
warning_assessor = WarningAssessor()
suggestion_engine = SuggestionEngine()
db_manager = DatabaseManager(Config.DATABASE_PATH)

camera_running = False
camera_lock = threading.Lock()
save_interval = 5.0
last_save_time = 0


def process_frame(frame):
    global last_save_time

    face_result = face_analyzer.analyze(frame)
    pose_result = pose_analyzer.analyze(frame)

    speech_result = {'detected': False, 'psychology': 'relaxed', 'confidence': 0.0, 'all_scores': {}}

    emotion_result = emotion_engine.fuse(face_result, pose_result, speech_result)
    warning_result = warning_assessor.assess(emotion_result)
    suggestion_result = suggestion_engine.generate(emotion_result, warning_result)

    annotated = frame.copy()
    if face_result.get('landmarks') is not None:
        annotated = face_analyzer.draw_landmarks(annotated, face_result['landmarks'])
    if pose_result.get('landmarks') is not None:
        annotated = pose_analyzer.draw_landmarks(annotated, pose_result['landmarks'])

    current_time = time.time()
    if current_time - last_save_time >= save_interval:
        if warning_result.get('level', 0) >= 1:
            try:
                db_manager.save_detection(
                    face_result, pose_result, speech_result,
                    emotion_result, warning_result, suggestion_result
                )
            except Exception:
                pass
        last_save_time = current_time

    return {
        'face': {
            'detected': face_result.get('detected', False),
            'emotion': face_result.get('emotion', 'neutral'),
            'emotion_cn': face_result.get('emotion_cn', '中性'),
            'confidence': face_result.get('confidence', 0),
            'all_scores': face_result.get('all_scores', {}),
        },
        'pose': {
            'detected': pose_result.get('detected', False),
            'psychology': pose_result.get('psychology', 'relaxed'),
            'psychology_cn': pose_result.get('psychology_cn', '放松/正常'),
            'confidence': pose_result.get('confidence', 0),
            'all_scores': pose_result.get('all_scores', {}),
            'signals': [s.get('name_cn', '') for s in pose_result.get('detected_signals', [])],
        },
        'speech': {
            'detected': speech_result.get('detected', False),
            'psychology': speech_result.get('psychology', 'relaxed'),
            'psychology_cn': speech_result.get('psychology_cn', '放松/正常'),
            'confidence': speech_result.get('confidence', 0),
        },
        'emotion': {
            'psychology': emotion_result.get('psychology', 'relaxed'),
            'psychology_cn': emotion_result.get('psychology_cn', '放松/正常'),
            'confidence': emotion_result.get('confidence', 0),
            'all_scores': emotion_result.get('all_scores', {}),
            'face_emotion_cn': emotion_result.get('face_emotion_cn', ''),
            'pose_psychology_cn': emotion_result.get('pose_psychology_cn', ''),
        },
        'warning': warning_result,
        'suggestion': suggestion_result,
    }, annotated


def camera_loop():
    global camera_running
    cap = cv2.VideoCapture(Config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, Config.CAMERA_FPS)

    while camera_running:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.1)
            continue

        try:
            results, annotated = process_frame(frame)
        except Exception as e:
            print(f"Process frame error: {e}")
            continue

        _, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 80])
        frame_base64 = base64.b64encode(buffer).decode('utf-8')

        socketio.emit('analysis_update', {
            'frame': frame_base64,
            'results': results,
        })

        time.sleep(1.0 / Config.CAMERA_FPS)

    cap.release()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/start_camera', methods=['POST'])
def start_camera():
    global camera_running
    with camera_lock:
        if not camera_running:
            camera_running = True
            thread = threading.Thread(target=camera_loop, daemon=True)
            thread.start()
    return jsonify({'status': 'started'})


@app.route('/api/stop_camera', methods=['POST'])
def stop_camera():
    global camera_running
    camera_running = False
    return jsonify({'status': 'stopped'})


@app.route('/api/analyze_text', methods=['POST'])
def analyze_text():
    data = request.get_json()
    text = data.get('text', '')
    if not text:
        return jsonify({'error': 'No text provided'}), 400

    speech_result = speech_analyzer.analyze_text_only(text)

    face_result = {'detected': False, 'psychology': 'relaxed', 'confidence': 0, 'all_scores': {}}
    pose_result = {'detected': False, 'psychology': 'relaxed', 'confidence': 0, 'all_scores': {}}

    emotion_result = emotion_engine.fuse(face_result, pose_result, speech_result)
    warning_result = warning_assessor.assess(emotion_result)
    suggestion_result = suggestion_engine.generate(emotion_result, warning_result)

    return jsonify({
        'speech': {
            'detected': speech_result.get('detected', False),
            'psychology': speech_result.get('psychology', 'relaxed'),
            'psychology_cn': speech_result.get('psychology_cn', '放松/正常'),
            'confidence': speech_result.get('confidence', 0),
            'all_scores': speech_result.get('all_scores', {}),
            'word_analysis': speech_result.get('word_analysis', {}),
            'sentence_analysis': speech_result.get('sentence_analysis', {}),
            'depression_signals': speech_result.get('depression_signals', []),
        },
        'emotion': {
            'psychology': emotion_result.get('psychology', 'relaxed'),
            'psychology_cn': emotion_result.get('psychology_cn', '放松/正常'),
            'confidence': emotion_result.get('confidence', 0),
            'all_scores': emotion_result.get('all_scores', {}),
        },
        'warning': warning_result,
        'suggestion': suggestion_result,
    })


@app.route('/api/history', methods=['GET'])
def get_history():
    limit = request.args.get('limit', 50, type=int)
    records = db_manager.get_recent_detections(limit)
    return jsonify(records)


@app.route('/api/warnings', methods=['GET'])
def get_warnings():
    warnings = db_manager.get_active_warnings()
    return jsonify(warnings)


@app.route('/api/warning_stats', methods=['GET'])
def get_warning_stats():
    stats = db_manager.get_warning_stats()
    return jsonify(stats)


@app.route('/api/resolve_warning/<int:warning_id>', methods=['POST'])
def resolve_warning(warning_id):
    db_manager.resolve_warning(warning_id)
    return jsonify({'status': 'resolved'})


@socketio.on('connect')
def handle_connect():
    emit('connected', {'data': 'Connected to SeaCheck system'})


@socketio.on('disconnect')
def handle_disconnect():
    pass


@socketio.on('start_camera')
def handle_start_camera():
    global camera_running
    with camera_lock:
        if not camera_running:
            camera_running = True
            thread = threading.Thread(target=camera_loop, daemon=True)
            thread.start()
    emit('status', {'camera': 'started'})


@socketio.on('stop_camera')
def handle_stop_camera():
    global camera_running
    camera_running = False
    emit('status', {'camera': 'stopped'})


@socketio.on('text_input')
def handle_text_input(data):
    text = data.get('text', '')
    if not text:
        return

    speech_result = speech_analyzer.analyze_text_only(text)
    face_result = {'detected': False, 'emotion': 'neutral', 'confidence': 0, 'all_scores': {}}
    pose_result = {'detected': False, 'psychology': 'relaxed', 'confidence': 0, 'all_scores': {}}

    emotion_result = emotion_engine.fuse(face_result, pose_result, speech_result)
    warning_result = warning_assessor.assess(emotion_result)
    suggestion_result = suggestion_engine.generate(emotion_result, warning_result)

    emit('text_analysis', {
        'speech': {
            'detected': speech_result.get('detected', False),
            'psychology': speech_result.get('psychology', 'relaxed'),
            'psychology_cn': speech_result.get('psychology_cn', '放松/正常'),
            'confidence': speech_result.get('confidence', 0),
            'all_scores': speech_result.get('all_scores', {}),
        },
        'emotion': {
            'psychology': emotion_result.get('psychology', 'relaxed'),
            'psychology_cn': emotion_result.get('psychology_cn', '放松/正常'),
            'confidence': emotion_result.get('confidence', 0),
        },
        'warning': warning_result,
        'suggestion': suggestion_result,
    })


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
