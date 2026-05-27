import cv2
import mediapipe as mp
import numpy as np
from collections import deque
from knowledge.pose_rules import POSE_LANDMARK_IDS, POSE_RULES, PSYCHOLOGY_CATEGORIES


class PoseAnalyzer:
    def __init__(self, history_length=30):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

        self._ankle_history = deque(maxlen=history_length)
        self._knee_history = deque(maxlen=history_length)
        self._shoulder_history = deque(maxlen=history_length)
        self._wrist_history = deque(maxlen=history_length)

    def _get_landmark(self, landmarks, idx, w, h):
        lm = landmarks[idx]
        return np.array([lm.x * w, lm.y * h, lm.z])

    def _angle_between(self, a, b, c):
        ba = a - b
        bc = c - b
        cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-6)
        angle = np.arccos(np.clip(cosine, -1.0, 1.0))
        return np.degrees(angle)

    def _detect_head_neck_features(self, landmarks, w, h):
        features = {}
        nose = self._get_landmark(landmarks, POSE_LANDMARK_IDS['nose'], w, h)
        left_ear = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_ear'], w, h)
        right_ear = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_ear'], w, h)
        left_shoulder = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_shoulder'], w, h)
        right_shoulder = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_shoulder'], w, h)

        shoulder_center = (left_shoulder + right_shoulder) / 2
        shoulder_width = np.linalg.norm(left_shoulder - right_shoulder)
        if shoulder_width < 1e-6:
            shoulder_width = 1.0

        ear_mid = (left_ear + right_ear) / 2
        head_tilt = (left_ear[1] - right_ear[1]) / shoulder_width
        features['head_tilt'] = head_tilt

        head_forward = (shoulder_center[1] - nose[1]) / shoulder_width
        features['head_forward'] = head_forward

        neck_shrink = max(0, (shoulder_center[1] - ear_mid[1])) / shoulder_width
        features['neck_shrink'] = neck_shrink

        head_up_angle = (nose[1] - shoulder_center[1]) / shoulder_width
        features['head_up'] = max(0, head_up_angle - 0.3)

        if abs(head_tilt) > 0.15:
            features['tilt_head'] = True
        if neck_shrink > 0.05:
            features['shrink_neck'] = True
        if features['head_up'] > 0.1:
            features['head_up_nose'] = True

        return features

    def _detect_shoulder_features(self, landmarks, w, h):
        features = {}
        left_shoulder = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_shoulder'], w, h)
        right_shoulder = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_shoulder'], w, h)
        left_hip = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_hip'], w, h)
        right_hip = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_hip'], w, h)

        shoulder_width = np.linalg.norm(left_shoulder - right_shoulder)
        hip_width = np.linalg.norm(left_hip - right_hip)
        if hip_width < 1e-6:
            hip_width = 1.0

        shoulder_raise = (left_shoulder[1] + right_shoulder[1]) / 2
        hip_center_y = (left_hip[1] + right_hip[1]) / 2
        shoulder_hip_ratio = (hip_center_y - shoulder_raise) / hip_width

        self._shoulder_history.append(shoulder_hip_ratio)
        avg_shoulder_raise = np.mean(list(self._shoulder_history))

        features['shoulder_tense'] = avg_shoulder_raise < 0.8

        shoulder_asymmetry = abs(left_shoulder[1] - right_shoulder[1]) / shoulder_width
        features['shoulder_asymmetry'] = shoulder_asymmetry
        if shoulder_asymmetry > 0.08:
            features['shrug_asymmetric'] = True

        left_ear = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_ear'], w, h)
        right_ear = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_ear'], w, h)
        ear_shoulder_diff_l = left_shoulder[1] - left_ear[1]
        ear_shoulder_diff_r = right_shoulder[1] - right_ear[1]
        avg_ear_shoulder = (ear_shoulder_diff_l + ear_shoulder_diff_r) / 2

        if avg_ear_shoulder < shoulder_width * 0.1:
            features['shoulder_hunched'] = True
        elif avg_ear_shoulder > shoulder_width * 0.3:
            features['shoulder_back'] = True

        if avg_shoulder_raise > 1.0:
            features['shoulder_droop'] = True

        return features

    def _detect_arm_features(self, landmarks, w, h):
        features = {}
        left_shoulder = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_shoulder'], w, h)
        right_shoulder = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_shoulder'], w, h)
        left_elbow = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_elbow'], w, h)
        right_elbow = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_elbow'], w, h)
        left_wrist = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_wrist'], w, h)
        right_wrist = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_wrist'], w, h)
        left_hip = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_hip'], w, h)
        right_hip = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_hip'], w, h)

        shoulder_width = np.linalg.norm(left_shoulder - right_shoulder)

        left_wrist_y = left_wrist[1]
        right_wrist_y = right_wrist[1]
        chest_y = (left_shoulder[1] + right_shoulder[1]) / 2

        if left_wrist_y < chest_y and right_wrist_y < chest_y:
            left_elbow_x = left_elbow[0]
            right_elbow_x = right_elbow[0]
            if left_elbow_x > right_elbow_x:
                features['arms_crossed'] = True

        left_wrist_hip_dist = np.linalg.norm(left_wrist - left_hip)
        right_wrist_hip_dist = np.linalg.norm(right_wrist - right_hip)
        left_elbow_angle = self._angle_between(left_shoulder, left_elbow, left_wrist)
        right_elbow_angle = self._angle_between(right_shoulder, right_elbow, right_wrist)

        if left_wrist_hip_dist < shoulder_width * 0.5 and left_elbow_angle > 120:
            features['hands_on_hips_left'] = True
        if right_wrist_hip_dist < shoulder_width * 0.5 and right_elbow_angle > 120:
            features['hands_on_hips_right'] = True
        if features.get('hands_on_hips_left') and features.get('hands_on_hips_right'):
            features['hands_on_hips'] = True

        self._wrist_history.append((left_wrist.copy(), right_wrist.copy()))

        nose = self._get_landmark(landmarks, POSE_LANDMARK_IDS['nose'], w, h)
        if len(self._wrist_history) >= 5:
            recent_wrists = list(self._wrist_history)[-5:]
            for lw, rw in recent_wrists:
                if np.linalg.norm(lw - nose) < shoulder_width * 0.3 or np.linalg.norm(rw - nose) < shoulder_width * 0.3:
                    features['hand_mouth'] = True
                    break

        if left_wrist_y > chest_y + shoulder_width * 0.5 and right_wrist_y > chest_y + shoulder_width * 0.5:
            features['hands_in_pockets'] = True

        if left_wrist_y < left_shoulder[1] - shoulder_width * 0.3 and right_wrist_y < right_shoulder[1] - shoulder_width * 0.3:
            features['hands_behind_head'] = True

        return features

    def _detect_torso_features(self, landmarks, w, h):
        features = {}
        left_shoulder = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_shoulder'], w, h)
        right_shoulder = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_shoulder'], w, h)
        left_hip = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_hip'], w, h)
        right_hip = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_hip'], w, h)
        nose = self._get_landmark(landmarks, POSE_LANDMARK_IDS['nose'], w, h)

        shoulder_center = (left_shoulder + right_shoulder) / 2
        hip_center = (left_hip + right_hip) / 2

        torso_angle = shoulder_center[0] - hip_center[0]
        shoulder_width = np.linalg.norm(left_shoulder - right_shoulder)
        if shoulder_width < 1e-6:
            shoulder_width = 1.0

        lean_ratio = torso_angle / shoulder_width

        if lean_ratio < -0.1:
            features['lean_forward'] = True
        elif lean_ratio > 0.1:
            features['lean_back'] = True

        shoulder_depth_diff = abs(left_shoulder[2] - right_shoulder[2])
        if shoulder_depth_diff > 0.05:
            if left_shoulder[2] > right_shoulder[2]:
                features['chest_closed'] = True
            else:
                features['chest_open'] = True

        if nose[1] > shoulder_center[1] + shoulder_width * 0.1:
            features['waist_bent'] = True

        return features

    def _detect_leg_features(self, landmarks, w, h):
        features = {}
        left_hip = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_hip'], w, h)
        right_hip = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_hip'], w, h)
        left_knee = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_knee'], w, h)
        right_knee = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_knee'], w, h)
        left_ankle = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_ankle'], w, h)
        right_ankle = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_ankle'], w, h)
        left_foot = self._get_landmark(landmarks, POSE_LANDMARK_IDS['left_foot_index'], w, h)
        right_foot = self._get_landmark(landmarks, POSE_LANDMARK_IDS['right_foot_index'], w, h)

        hip_width = np.linalg.norm(left_hip - right_hip)
        if hip_width < 1e-6:
            hip_width = 1.0

        self._ankle_history.append((left_ankle.copy(), right_ankle.copy()))
        self._knee_history.append((left_knee.copy(), right_knee.copy()))

        if len(self._ankle_history) >= 10:
            ankle_positions = list(self._ankle_history)
            left_ankle_ys = [a[0][1] for a in ankle_positions]
            right_ankle_ys = [a[1][1] for a in ankle_positions]
            left_variance = np.var(left_ankle_ys)
            right_variance = np.var(right_ankle_ys)

            if left_variance > 50 or right_variance > 50:
                features['leg_shaking'] = True

        knee_distance = np.linalg.norm(left_knee - right_knee)
        if knee_distance > hip_width * 1.5:
            features['legs_apart'] = True

        ankle_distance = np.linalg.norm(left_ankle - right_ankle)
        if ankle_distance < hip_width * 0.3:
            features['ankles_locked'] = True

        if len(self._knee_history) >= 10:
            knee_positions = list(self._knee_history)
            left_knee_ys = [k[0][1] for k in knee_positions]
            right_knee_ys = [k[1][1] for k in knee_positions]
            left_knee_var = np.var(left_knee_ys)
            right_knee_var = np.var(right_knee_ys)

            if left_knee_var < 1.0 and right_knee_var < 1.0:
                features['feet_still'] = True

        frame_width = w
        left_foot_x_ratio = left_foot[0] / frame_width
        right_foot_x_ratio = right_foot[0] / frame_width

        if left_foot_x_ratio < 0.15 or right_foot_x_ratio > 0.85:
            features['feet_point_door'] = True

        return features

    def _map_features_to_psychology(self, all_features):
        psychology_scores = {cat: 0.0 for cat in PSYCHOLOGY_CATEGORIES}
        detected_signals = []

        for body_part, rules in POSE_RULES.items():
            for signal_key, rule in rules.items():
                if all_features.get(signal_key, False):
                    psychology = rule['psychology']
                    confidence = rule['confidence']
                    psychology_scores[psychology] += confidence
                    detected_signals.append({
                        'key': signal_key,
                        'name_cn': rule['name_cn'],
                        'description': rule['description'],
                        'psychology': psychology,
                        'psychology_cn': PSYCHOLOGY_CATEGORIES[psychology]['name_cn'],
                        'confidence': confidence,
                    })

        total = sum(psychology_scores.values())
        if total > 0:
            normalized = {k: v / total for k, v in psychology_scores.items()}
        else:
            normalized = psychology_scores

        dominant = max(normalized, key=normalized.get)
        dominant_score = normalized[dominant]

        return {
            'psychology': dominant,
            'psychology_cn': PSYCHOLOGY_CATEGORIES[dominant]['name_cn'],
            'confidence': round(dominant_score, 3),
            'all_scores': {k: round(v, 3) for k, v in normalized.items()},
            'detected_signals': detected_signals,
        }

    def analyze(self, frame):
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)

        if not results.pose_landmarks:
            return {
                'detected': False,
                'psychology': 'relaxed',
                'psychology_cn': '放松/正常',
                'confidence': 0.0,
                'all_scores': {},
                'detected_signals': [],
                'landmarks': None,
            }

        landmarks = results.pose_landmarks.landmark

        head_features = self._detect_head_neck_features(landmarks, w, h)
        shoulder_features = self._detect_shoulder_features(landmarks, w, h)
        arm_features = self._detect_arm_features(landmarks, w, h)
        torso_features = self._detect_torso_features(landmarks, w, h)
        leg_features = self._detect_leg_features(landmarks, w, h)

        all_features = {}
        all_features.update(head_features)
        all_features.update(shoulder_features)
        all_features.update(arm_features)
        all_features.update(torso_features)
        all_features.update(leg_features)

        psychology_result = self._map_features_to_psychology(all_features)

        return {
            'detected': True,
            **psychology_result,
            'landmarks': results.pose_landmarks,
            'features': {k: v for k, v in all_features.items() if isinstance(v, bool) and v},
        }

    def draw_landmarks(self, frame, pose_landmarks):
        if pose_landmarks is None:
            return frame
        annotated = frame.copy()
        self.mp_drawing.draw_landmarks(
            annotated,
            pose_landmarks,
            self.mp_pose.POSE_CONNECTIONS,
            landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style(),
        )
        return annotated

    def release(self):
        self.pose.close()
