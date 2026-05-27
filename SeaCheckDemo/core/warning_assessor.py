import time
from knowledge.warning_rules import (
    WARNING_LEVELS, EMOTION_TO_WARNING_BOOST, PSYCHOLOGY_TO_WARNING_BOOST,
    CRISIS_SIGNALS, SEVERE_SIGNALS, MODERATE_SIGNALS, MILD_SIGNALS,
)


class WarningAssessor:
    def __init__(self):
        self._emotion_start_time = None
        self._current_psychology = None
        self._signal_history = []

    def reset(self):
        self._emotion_start_time = None
        self._current_psychology = None
        self._signal_history = []

    def _get_duration_minutes(self):
        if self._emotion_start_time is None:
            return 0
        return (time.time() - self._emotion_start_time) / 60

    def _count_signal_levels(self, pose_signals):
        crisis_count = 0
        severe_count = 0
        moderate_count = 0
        mild_count = 0

        for signal in pose_signals:
            key = signal.get('key', '')
            if key in CRISIS_SIGNALS:
                crisis_count += 1
            elif key in SEVERE_SIGNALS:
                severe_count += 1
            elif key in MODERATE_SIGNALS:
                moderate_count += 1
            elif key in MILD_SIGNALS:
                mild_count += 1

        return {
            'crisis': crisis_count,
            'severe': severe_count,
            'moderate': moderate_count,
            'mild': mild_count,
        }

    def assess(self, emotion_result, duration_override=None):
        psychology = emotion_result.get('psychology', 'relaxed')
        confidence = emotion_result.get('confidence', 0.0)
        pose_signals = emotion_result.get('pose_signals', [])

        if psychology == 'relaxed':
            self._emotion_start_time = None
            self._current_psychology = None
            signal_levels = self._count_signal_levels(pose_signals)
            if confidence >= 0.5:
                return {
                    'level': 0,
                    'name_cn': '正常',
                    'color': '#2196F3',
                    'description': '状态正常，情绪放松',
                    'duration_minutes': 0,
                    'signals_detected': [s.get('name_cn', '') for s in pose_signals],
                    'signal_levels': signal_levels,
                    'intervention': '无需干预',
                }
            else:
                base_level = 0
                if signal_levels['crisis'] >= 1:
                    base_level = 1
                elif signal_levels['severe'] >= 1:
                    base_level = 1
                elif signal_levels['moderate'] >= 1:
                    base_level = 1
                elif signal_levels['mild'] >= 1:
                    base_level = 1
                return {
                    'level': base_level,
                    'name_cn': WARNING_LEVELS.get(base_level, {}).get('name_cn', '正常'),
                    'color': WARNING_LEVELS.get(base_level, {}).get('color', '#2196F3'),
                    'description': '情绪放松但检测到轻微姿态信号' if base_level > 0 else '状态正常',
                    'duration_minutes': 0,
                    'signals_detected': [s.get('name_cn', '') for s in pose_signals],
                    'signal_levels': signal_levels,
                    'intervention': '观察' if base_level > 0 else '无需干预',
                }

        if self._current_psychology != psychology:
            self._emotion_start_time = time.time()
            self._current_psychology = psychology

        duration = duration_override if duration_override is not None else self._get_duration_minutes()

        signal_levels = self._count_signal_levels(pose_signals)

        base_level = 0

        psychology_boost = PSYCHOLOGY_TO_WARNING_BOOST.get(psychology, 0)
        if psychology_boost >= 3:
            base_level = 3
        elif psychology_boost >= 2:
            base_level = 2
        elif psychology_boost >= 1:
            base_level = 1

        if signal_levels['crisis'] >= 1:
            base_level = max(base_level, 4)
        elif signal_levels['severe'] >= 1:
            base_level = max(base_level, 3)
        elif signal_levels['moderate'] >= 1:
            base_level = max(base_level, 2)
        elif signal_levels['mild'] >= 1:
            base_level = max(base_level, 1)

        if duration > 180 and base_level >= 2:
            base_level = min(4, base_level + 1)
        elif duration > 60 and base_level >= 1:
            base_level = min(4, base_level + 1)

        if confidence > 0.6 and base_level >= 1:
            base_level = min(4, base_level + 0)
        elif confidence > 0.8 and base_level >= 2:
            base_level = min(4, base_level + 1)

        level = int(min(4, max(0, base_level)))

        if level == 0:
            return {
                'level': 0,
                'name_cn': '正常',
                'color': '#2196F3',
                'description': '状态正常',
                'duration_minutes': round(duration, 1),
                'signals_detected': [s.get('name_cn', '') for s in pose_signals],
                'intervention': '无需干预',
            }

        warning_info = WARNING_LEVELS.get(level, WARNING_LEVELS[1])

        return {
            'level': level,
            'name_cn': warning_info['name_cn'],
            'color': warning_info['color'],
            'description': warning_info['description'],
            'duration_minutes': round(duration, 1),
            'signals_detected': [s.get('name_cn', '') for s in pose_signals],
            'signal_levels': signal_levels,
            'psychology': psychology,
            'intervention': warning_info['intervention'],
        }
