import cv2
import mediapipe as mp
import numpy as np
from knowledge.emotion_rules import EMOTION_RULES, EMOTION_LABELS, EMOTION_LABELS_CN, FACE_LANDMARK_IDS


class FaceAnalyzer:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

    def _get_landmark(self, landmarks, idx, w, h):
        lm = landmarks[idx]
        return np.array([lm.x * w, lm.y * h, lm.z])

    def _compute_metrics(self, landmarks, w, h):
        metrics = {}

        nose_tip = self._get_landmark(landmarks, FACE_LANDMARK_IDS['nose_tip'], w, h)
        forehead = self._get_landmark(landmarks, FACE_LANDMARK_IDS['forehead'], w, h)
        chin = self._get_landmark(landmarks, FACE_LANDMARK_IDS['chin'], w, h)
        face_height = np.linalg.norm(forehead - chin)
        if face_height < 1e-6:
            face_height = 1.0

        left_mouth = self._get_landmark(landmarks, FACE_LANDMARK_IDS['left_mouth_corner'], w, h)
        right_mouth = self._get_landmark(landmarks, FACE_LANDMARK_IDS['right_mouth_corner'], w, h)
        upper_lip = self._get_landmark(landmarks, FACE_LANDMARK_IDS['upper_lip_top'], w, h)
        lower_lip = self._get_landmark(landmarks, FACE_LANDMARK_IDS['lower_lip_bottom'], w, h)

        mouth_center = (left_mouth + right_mouth) / 2
        metrics['mouth_openness'] = np.linalg.norm(upper_lip - lower_lip) / face_height

        mouth_mid_y = mouth_center[1]
        metrics['mouth_corner_up'] = max(0, (mouth_mid_y - left_mouth[1])) / face_height + max(0, (mouth_mid_y - right_mouth[1])) / face_height
        metrics['mouth_corner_down'] = max(0, (left_mouth[1] - mouth_mid_y)) / face_height + max(0, (right_mouth[1] - mouth_mid_y)) / face_height

        mouth_width = np.linalg.norm(left_mouth - right_mouth)
        metrics['mouth_stretch'] = mouth_width / face_height

        metrics['asymmetric_mouth'] = abs(left_mouth[1] - right_mouth[1]) / face_height

        left_corner_up = max(0, mouth_mid_y - left_mouth[1]) / face_height
        right_corner_up = max(0, mouth_mid_y - right_mouth[1]) / face_height
        metrics['one_side_mouth_up'] = abs(left_corner_up - right_corner_up)

        left_inner_brow = self._get_landmark(landmarks, FACE_LANDMARK_IDS['left_inner_brow'], w, h)
        right_inner_brow = self._get_landmark(landmarks, FACE_LANDMARK_IDS['right_inner_brow'], w, h)
        left_outer_brow = self._get_landmark(landmarks, FACE_LANDMARK_IDS['left_outer_brow'], w, h)
        right_outer_brow = self._get_landmark(landmarks, FACE_LANDMARK_IDS['right_outer_brow'], w, h)

        left_eye = self._get_landmark(landmarks, FACE_LANDMARK_IDS['left_eye_inner'], w, h)
        right_eye = self._get_landmark(landmarks, FACE_LANDMARK_IDS['right_eye_inner'], w, h)
        eye_mid_y = (left_eye[1] + right_eye[1]) / 2

        metrics['inner_brow_raise'] = max(0, eye_mid_y - (left_inner_brow[1] + right_inner_brow[1]) / 2) / face_height
        metrics['brow_raise'] = max(0, eye_mid_y - (left_outer_brow[1] + right_outer_brow[1]) / 2) / face_height
        metrics['brow_lower'] = max(0, (left_inner_brow[1] + right_inner_brow[1]) / 2 - eye_mid_y) / face_height

        brow_distance = np.linalg.norm(left_inner_brow - right_inner_brow)
        metrics['brow_furrow'] = brow_distance / face_height

        left_upper_eyelid = self._get_landmark(landmarks, FACE_LANDMARK_IDS['left_upper_eyelid'], w, h)
        right_upper_eyelid = self._get_landmark(landmarks, FACE_LANDMARK_IDS['right_upper_eyelid'], w, h)
        left_lower_eyelid = self._get_landmark(landmarks, FACE_LANDMARK_IDS['left_lower_eyelid'], w, h)
        right_lower_eyelid = self._get_landmark(landmarks, FACE_LANDMARK_IDS['right_lower_eyelid'], w, h)

        left_eye_open = np.linalg.norm(left_upper_eyelid - left_lower_eyelid) / face_height
        right_eye_open = np.linalg.norm(right_upper_eyelid - right_lower_eyelid) / face_height
        avg_eye_open = (left_eye_open + right_eye_open) / 2

        metrics['eye_widen'] = max(0, avg_eye_open - 0.03)
        metrics['eye_squeeze'] = max(0, 0.03 - avg_eye_open)
        metrics['eyelid_droop'] = max(0, 0.03 - avg_eye_open)

        left_cheek = self._get_landmark(landmarks, FACE_LANDMARK_IDS['left_cheek'], w, h)
        right_cheek = self._get_landmark(landmarks, FACE_LANDMARK_IDS['right_cheek'], w, h)
        cheek_avg_y = (left_cheek[1] + right_cheek[1]) / 2
        mouth_avg_y = (left_mouth[1] + right_mouth[1]) / 2
        metrics['cheek_raise'] = max(0, mouth_avg_y - cheek_avg_y - 0.05) / face_height

        left_nose_wing = self._get_landmark(landmarks, FACE_LANDMARK_IDS['left_nose_wing'], w, h)
        right_nose_wing = self._get_landmark(landmarks, FACE_LANDMARK_IDS['right_nose_wing'], w, h)
        nose_width = np.linalg.norm(left_nose_wing - right_nose_wing)
        metrics['nose_wing_flare'] = nose_width / face_height
        metrics['nose_wrinkle'] = max(0, (left_nose_wing[1] + right_nose_wing[1]) / 2 - nose_tip[1]) / face_height

        metrics['upper_lip_raise'] = max(0, nose_tip[1] - upper_lip[1]) / face_height

        metrics['jaw_drop'] = max(0, lower_lip[1] - chin[1]) / face_height

        return metrics

    def _evaluate_emotion(self, metrics):
        emotion_scores = {}

        for emotion, rule in EMOTION_RULES.items():
            score = 0.0
            total_weight = 0.0
            for condition in rule['conditions']:
                metric_name = condition['metric']
                threshold = condition['threshold']
                operator = condition['operator']
                weight = condition['weight']

                if metric_name not in metrics:
                    continue

                value = metrics[metric_name]
                total_weight += weight

                if operator == '>' and value > threshold:
                    match_ratio = min(1.0, (value - threshold) / max(threshold, 1e-6))
                    score += weight * (0.5 + 0.5 * match_ratio)
                elif operator == '<' and value < threshold:
                    match_ratio = min(1.0, (threshold - value) / max(threshold, 1e-6))
                    score += weight * (0.5 + 0.5 * match_ratio)
                elif operator == '>' and value <= threshold:
                    score += weight * max(0, value / max(threshold, 1e-6)) * 0.3
                elif operator == '<' and value >= threshold:
                    score += weight * max(0, 1 - (value - threshold) / max(threshold, 1e-6)) * 0.3

            if total_weight > 0:
                emotion_scores[emotion] = score / total_weight
            else:
                emotion_scores[emotion] = 0.0

        return emotion_scores

    def analyze(self, frame):
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        if not results.multi_face_landmarks:
            return {
                'detected': False,
                'emotion': 'neutral',
                'emotion_cn': '中性',
                'confidence': 0.0,
                'all_scores': {},
                'landmarks': None,
            }

        face_landmarks = results.multi_face_landmarks[0]
        landmarks = face_landmarks.landmark

        metrics = self._compute_metrics(landmarks, w, h)
        emotion_scores = self._evaluate_emotion(metrics)

        neutral_score = 1.0 - max(emotion_scores.values()) if emotion_scores else 1.0
        emotion_scores['neutral'] = max(0.1, neutral_score * 0.5)

        total = sum(emotion_scores.values())
        if total > 0:
            normalized = {k: v / total for k, v in emotion_scores.items()}
        else:
            normalized = emotion_scores

        dominant_emotion = max(normalized, key=normalized.get)
        confidence = normalized[dominant_emotion]

        return {
            'detected': True,
            'emotion': dominant_emotion,
            'emotion_cn': EMOTION_LABELS_CN.get(dominant_emotion, '未知'),
            'confidence': round(confidence, 3),
            'all_scores': {k: round(v, 3) for k, v in normalized.items()},
            'landmarks': face_landmarks,
            'metrics': {k: round(v, 4) for k, v in metrics.items()},
        }

    def draw_landmarks(self, frame, face_landmarks):
        if face_landmarks is None:
            return frame
        annotated = frame.copy()
        self.mp_drawing.draw_landmarks(
            image=annotated,
            landmark_list=face_landmarks,
            connections=self.mp_face_mesh.FACEMESH_TESSELATION,
            landmark_drawing_spec=None,
            connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style(),
        )
        self.mp_drawing.draw_landmarks(
            image=annotated,
            landmark_list=face_landmarks,
            connections=self.mp_face_mesh.FACEMESH_CONTOURS,
            landmark_drawing_spec=None,
            connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_contours_style(),
        )
        return annotated

    def release(self):
        self.face_mesh.close()
