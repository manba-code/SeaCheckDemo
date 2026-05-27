import sys
sys.path.insert(0, r'd:\javalearning\SeaCheckDemo')

print('=== Testing imports ===')

try:
    from knowledge.emotion_rules import EMOTION_RULES, EMOTION_LABELS, EMOTION_LABELS_CN
    print('[OK] emotion_rules imported')
    print('  Emotions:', list(EMOTION_LABELS_CN.values()))
except Exception as e:
    print('[FAIL] emotion_rules:', e)

try:
    from knowledge.pose_rules import POSE_RULES, PSYCHOLOGY_CATEGORIES
    print('[OK] pose_rules imported')
    print('  Categories:', list(PSYCHOLOGY_CATEGORIES.keys()))
except Exception as e:
    print('[FAIL] pose_rules:', e)

try:
    from knowledge.speech_rules import SPEED_CATEGORIES, WORD_CATEGORY_RULES, SPEECH_PSYCHOLOGY_MAP
    print('[OK] speech_rules imported')
except Exception as e:
    print('[FAIL] speech_rules:', e)

try:
    from knowledge.warning_rules import WARNING_LEVELS
    print('[OK] warning_rules imported')
    print('  Levels:', list(WARNING_LEVELS.keys()))
except Exception as e:
    print('[FAIL] warning_rules:', e)

try:
    from knowledge.intervention import INTERVENTION_KNOWLEDGE, get_intervention
    print('[OK] intervention imported')
    result = get_intervention('angry', 2)
    scripts_count = len(result.get('scripts', []))
    print('  Test intervention for angry/level2:', scripts_count, 'scripts')
except Exception as e:
    print('[FAIL] intervention:', e)

try:
    from core.speech_analyzer import SpeechAnalyzer
    sa = SpeechAnalyzer()
    result = sa.analyze_text_only('我可能大概也许不行吧，对不起，随便你，算了')
    print('[OK] SpeechAnalyzer works')
    print('  Psychology:', result['psychology_cn'], 'confidence:', result['confidence'])
except Exception as e:
    print('[FAIL] SpeechAnalyzer:', e)

try:
    from core.emotion_engine import EmotionEngine
    ee = EmotionEngine()
    face_result = {'detected': True, 'emotion': 'sad', 'emotion_cn': '悲伤', 'confidence': 0.7, 'all_scores': {'sad': 0.7, 'neutral': 0.3}}
    pose_result = {'detected': True, 'psychology': 'depression', 'psychology_cn': '低落/抑郁', 'confidence': 0.6, 'all_scores': {'depression': 0.6, 'anxiety': 0.4}}
    speech_result = {'detected': False, 'psychology': 'relaxed', 'confidence': 0, 'all_scores': {}}
    result = ee.fuse(face_result, pose_result, speech_result)
    print('[OK] EmotionEngine works')
    print('  Fused:', result['psychology_cn'], 'confidence:', result['confidence'])
except Exception as e:
    print('[FAIL] EmotionEngine:', e)

try:
    from core.warning_assessor import WarningAssessor
    wa = WarningAssessor()
    emotion_result = {'psychology': 'anger', 'confidence': 0.8, 'pose_signals': [{'key': 'hands_on_hips', 'name_cn': '叉腰'}]}
    result = wa.assess(emotion_result)
    print('[OK] WarningAssessor works')
    print('  Level:', result['level'], '-', result['name_cn'])
except Exception as e:
    print('[FAIL] WarningAssessor:', e)

try:
    from core.suggestion_engine import SuggestionEngine
    se = SuggestionEngine()
    emotion_result = {'psychology': 'anxiety', 'face_emotion': 'sad'}
    warning_result = {'level': 2}
    result = se.generate(emotion_result, warning_result)
    print('[OK] SuggestionEngine works')
    print('  Message:', result['message'])
except Exception as e:
    print('[FAIL] SuggestionEngine:', e)

try:
    from database.db_manager import DatabaseManager
    db = DatabaseManager(r'd:\javalearning\SeaCheckDemo\test_db.db')
    print('[OK] DatabaseManager works')
    import os
    os.remove(r'd:\javalearning\SeaCheckDemo\test_db.db')
except Exception as e:
    print('[FAIL] DatabaseManager:', e)

try:
    from core.face_analyzer import FaceAnalyzer
    fa = FaceAnalyzer()
    print('[OK] FaceAnalyzer initialized')
    fa.release()
except Exception as e:
    print('[FAIL] FaceAnalyzer:', e)

try:
    from core.pose_analyzer import PoseAnalyzer
    pa = PoseAnalyzer()
    print('[OK] PoseAnalyzer initialized')
    pa.release()
except Exception as e:
    print('[FAIL] PoseAnalyzer:', e)

print()
print('=== All core module tests completed ===')
