from knowledge.emotion_rules import EMOTION_LABELS_CN
from knowledge.pose_rules import PSYCHOLOGY_CATEGORIES


EMOTION_TO_PSYCHOLOGY = {
    'happy': 'relaxed',
    'sad': 'depression',
    'angry': 'anger',
    'fear': 'fear',
    'disgust': 'concealment',
    'surprise': 'relaxed',
    'contempt': 'anger',
    'neutral': 'relaxed',
}

PSYCHOLOGY_LABELS_CN = {k: v['name_cn'] for k, v in PSYCHOLOGY_CATEGORIES.items()}


class EmotionEngine:
    def __init__(self, face_weight=0.5, pose_weight=0.3, speech_weight=0.2):
        self.face_weight = face_weight
        self.pose_weight = pose_weight
        self.speech_weight = speech_weight

    def _normalize_weights(self, face_available, pose_available, speech_available):
        weights = {}
        if face_available:
            weights['face'] = self.face_weight
        if pose_available:
            weights['pose'] = self.pose_weight
        if speech_available:
            weights['speech'] = self.speech_weight

        total = sum(weights.values())
        if total == 0:
            return {'face': 0.5, 'pose': 0.5}
        return {k: v / total for k, v in weights.items()}

    def _unify_psychology_scores(self, face_result, pose_result, speech_result, weights):
        all_categories = list(PSYCHOLOGY_CATEGORIES.keys())
        unified = {cat: 0.0 for cat in all_categories}

        if face_result.get('detected'):
            all_scores = face_result.get('all_scores', {})
            face_weight = weights.get('face', 0)
            for emo, score in all_scores.items():
                psych = EMOTION_TO_PSYCHOLOGY.get(emo, 'relaxed')
                unified[psych] += score * face_weight

        if pose_result.get('detected'):
            all_scores = pose_result.get('all_scores', {})
            pose_weight = weights.get('pose', 0)
            for psych, score in all_scores.items():
                if psych in unified:
                    unified[psych] += score * pose_weight

        if speech_result.get('detected'):
            all_scores = speech_result.get('all_scores', {})
            speech_weight = weights.get('speech', 0)
            for psych, score in all_scores.items():
                if psych in unified:
                    unified[psych] += score * speech_weight

        return unified

    def fuse(self, face_result, pose_result, speech_result):
        face_available = face_result.get('detected', False)
        pose_available = pose_result.get('detected', False)
        speech_available = speech_result.get('detected', False)

        weights = self._normalize_weights(face_available, pose_available, speech_available)

        unified_scores = self._unify_psychology_scores(face_result, pose_result, speech_result, weights)

        total = sum(unified_scores.values())
        if total > 0:
            normalized = {k: v / total for k, v in unified_scores.items()}
        else:
            normalized = {k: 1.0 / len(unified_scores) for k in unified_scores}

        dominant = max(normalized, key=normalized.get)
        confidence = normalized[dominant]

        face_emotion = face_result.get('emotion', 'neutral') if face_available else None
        face_emotion_cn = face_result.get('emotion_cn', '中性') if face_available else None
        pose_psychology = pose_result.get('psychology', 'relaxed') if pose_available else None
        pose_psychology_cn = pose_result.get('psychology_cn', '放松/正常') if pose_available else None
        speech_psychology = speech_result.get('psychology', 'relaxed') if speech_available else None
        speech_psychology_cn = speech_result.get('psychology_cn', '放松/正常') if speech_available else None

        return {
            'psychology': dominant,
            'psychology_cn': PSYCHOLOGY_LABELS_CN.get(dominant, '未知'),
            'confidence': round(confidence, 3),
            'all_scores': {k: round(v, 3) for k, v in normalized.items()},
            'face_emotion': face_emotion,
            'face_emotion_cn': face_emotion_cn,
            'face_confidence': face_result.get('confidence', 0) if face_available else 0,
            'pose_psychology': pose_psychology,
            'pose_psychology_cn': pose_psychology_cn,
            'pose_confidence': pose_result.get('confidence', 0) if pose_available else 0,
            'speech_psychology': speech_psychology,
            'speech_psychology_cn': speech_psychology_cn,
            'speech_confidence': speech_result.get('confidence', 0) if speech_available else 0,
            'weights_used': weights,
            'pose_signals': pose_result.get('detected_signals', []) if pose_available else [],
        }
