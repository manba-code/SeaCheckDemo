EMOTION_LABELS = ['happy', 'sad', 'angry', 'fear', 'disgust', 'surprise', 'contempt', 'neutral']

EMOTION_LABELS_CN = {
    'happy': '高兴',
    'sad': '悲伤',
    'angry': '愤怒',
    'fear': '恐惧',
    'disgust': '厌恶',
    'surprise': '惊讶',
    'contempt': '轻蔑',
    'neutral': '中性',
}

FACE_LANDMARK_IDS = {
    'left_mouth_corner': 61,
    'right_mouth_corner': 291,
    'upper_lip_top': 13,
    'lower_lip_bottom': 17,
    'left_inner_brow': 55,
    'right_inner_brow': 285,
    'left_outer_brow': 46,
    'right_outer_brow': 276,
    'left_upper_eyelid': 159,
    'right_upper_eyelid': 386,
    'left_lower_eyelid': 145,
    'right_lower_eyelid': 374,
    'nose_tip': 1,
    'left_nose_wing': 48,
    'right_nose_wing': 278,
    'left_eye_inner': 133,
    'right_eye_inner': 362,
    'left_eye_outer': 33,
    'right_eye_outer': 263,
    'chin': 152,
    'forehead': 10,
    'left_cheek': 234,
    'right_cheek': 454,
}

EMOTION_RULES = {
    'happy': {
        'name_cn': '高兴',
        'description': '眼角出现皱纹，面颊上提，嘴角自然上扬',
        'conditions': [
            {'metric': 'mouth_openness', 'threshold': 0.02, 'operator': '>', 'weight': 0.3},
            {'metric': 'mouth_corner_up', 'threshold': 0.005, 'operator': '>', 'weight': 0.4},
            {'metric': 'cheek_raise', 'threshold': 0.003, 'operator': '>', 'weight': 0.2},
            {'metric': 'eye_squeeze', 'threshold': 0.002, 'operator': '>', 'weight': 0.1},
        ],
        'risk_level': 'low',
        'risk_category': None,
    },
    'sad': {
        'name_cn': '悲伤',
        'description': '眉头内侧上抬，眼睑下垂，嘴角下撇',
        'conditions': [
            {'metric': 'inner_brow_raise', 'threshold': 0.008, 'operator': '>', 'weight': 0.35},
            {'metric': 'mouth_corner_down', 'threshold': 0.003, 'operator': '>', 'weight': 0.35},
            {'metric': 'eyelid_droop', 'threshold': 0.003, 'operator': '>', 'weight': 0.2},
            {'metric': 'mouth_openness', 'threshold': 0.01, 'operator': '<', 'weight': 0.1},
        ],
        'risk_level': 'medium',
        'risk_category': 'depression',
    },
    'angry': {
        'name_cn': '愤怒',
        'description': '眉头下压聚拢，眼神紧绷，鼻翼微张，嘴唇紧闭',
        'conditions': [
            {'metric': 'brow_lower', 'threshold': 0.008, 'operator': '>', 'weight': 0.35},
            {'metric': 'brow_furrow', 'threshold': 0.005, 'operator': '<', 'weight': 0.25},
            {'metric': 'nose_wing_flare', 'threshold': 0.003, 'operator': '>', 'weight': 0.2},
            {'metric': 'mouth_openness', 'threshold': 0.01, 'operator': '<', 'weight': 0.2},
        ],
        'risk_level': 'high',
        'risk_category': 'anger',
    },
    'fear': {
        'name_cn': '恐惧',
        'description': '眉毛上扬聚拢，眼睛睁大，嘴唇横向拉伸',
        'conditions': [
            {'metric': 'brow_raise', 'threshold': 0.01, 'operator': '>', 'weight': 0.3},
            {'metric': 'eye_widen', 'threshold': 0.005, 'operator': '>', 'weight': 0.3},
            {'metric': 'mouth_stretch', 'threshold': 0.005, 'operator': '>', 'weight': 0.25},
            {'metric': 'inner_brow_raise', 'threshold': 0.006, 'operator': '>', 'weight': 0.15},
        ],
        'risk_level': 'high',
        'risk_category': 'fear',
    },
    'disgust': {
        'name_cn': '厌恶',
        'description': '鼻部皱起，上唇提升，眼神回避',
        'conditions': [
            {'metric': 'nose_wrinkle', 'threshold': 0.005, 'operator': '>', 'weight': 0.35},
            {'metric': 'upper_lip_raise', 'threshold': 0.005, 'operator': '>', 'weight': 0.35},
            {'metric': 'mouth_corner_down', 'threshold': 0.002, 'operator': '>', 'weight': 0.15},
            {'metric': 'brow_lower', 'threshold': 0.003, 'operator': '>', 'weight': 0.15},
        ],
        'risk_level': 'medium',
        'risk_category': 'concealment',
    },
    'surprise': {
        'name_cn': '惊讶',
        'description': '眉毛上挑，眼口微张，表情转瞬即逝',
        'conditions': [
            {'metric': 'brow_raise', 'threshold': 0.012, 'operator': '>', 'weight': 0.3},
            {'metric': 'eye_widen', 'threshold': 0.006, 'operator': '>', 'weight': 0.25},
            {'metric': 'mouth_openness', 'threshold': 0.03, 'operator': '>', 'weight': 0.35},
            {'metric': 'jaw_drop', 'threshold': 0.01, 'operator': '>', 'weight': 0.1},
        ],
        'risk_level': 'low',
        'risk_category': None,
    },
    'contempt': {
        'name_cn': '轻蔑',
        'description': '单侧嘴角上扬，眼神斜视',
        'conditions': [
            {'metric': 'asymmetric_mouth', 'threshold': 0.005, 'operator': '>', 'weight': 0.5},
            {'metric': 'one_side_mouth_up', 'threshold': 0.004, 'operator': '>', 'weight': 0.3},
            {'metric': 'brow_lower', 'threshold': 0.002, 'operator': '>', 'weight': 0.2},
        ],
        'risk_level': 'high',
        'risk_category': 'anger',
    },
}
