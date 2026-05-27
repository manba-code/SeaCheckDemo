WARNING_LEVELS = {
    1: {
        'name_cn': '轻度预警',
        'color': '#4CAF50',
        'description': '偶发动作，无持续',
        'signals': ['偶尔抖腿', '搓手', '摸颈窝', '轻微抱胸'],
        'psychology': '短暂压力、轻微焦虑',
        'intervention': '自我调节 + 同伴轻提醒',
        'duration_threshold': 0,
        'signal_threshold': 1,
        'persistence': 'occasional',
    },
    2: {
        'name_cn': '中度预警',
        'color': '#FF9800',
        'description': '持续1小时以上或每日反复',
        'signals': ['持续抓后颈', '拉衣领', '脚踝紧锁', '肩膀长期紧绷'],
        'psychology': '慢性焦虑、压力累积',
        'intervention': '班组长一对一疏导',
        'duration_threshold': 60,
        'signal_threshold': 2,
        'persistence': 'repeated',
    },
    3: {
        'name_cn': '重度预警',
        'color': '#F44336',
        'description': '持续出现 + 作业分心',
        'signals': ['缩脖子', '夹臀', '身体僵硬', '长期含胸驼背', '拒绝交流'],
        'psychology': '恐惧、抑郁、应激、强烈逃离欲',
        'intervention': '船舶心理员、岸基心理师介入',
        'duration_threshold': 180,
        'signal_threshold': 3,
        'persistence': 'persistent',
    },
    4: {
        'name_cn': '危机预警',
        'color': '#9C27B0',
        'description': '冲突、自伤风险',
        'signals': ['叉腰对峙', '轻蔑挑衅', '握拳', '突然冻结不动'],
        'psychology': '愤怒爆发、冲动风险、急性应激',
        'intervention': '立即隔离风险、暂停作业、岸基紧急干预',
        'duration_threshold': 0,
        'signal_threshold': 4,
        'persistence': 'immediate',
    },
}

EMOTION_TO_WARNING_BOOST = {
    'happy': 0,
    'sad': 1,
    'angry': 3,
    'fear': 2,
    'disgust': 1,
    'surprise': 0,
    'contempt': 2,
    'neutral': 0,
}

PSYCHOLOGY_TO_WARNING_BOOST = {
    'anxiety': 1,
    'fear': 2,
    'anger': 3,
    'depression': 2,
    'concealment': 1,
    'inferiority': 1,
    'relaxed': 0,
}

CRISIS_SIGNALS = [
    'hands_on_hips',
    'fist_clenched',
    'shrink_neck',
    'head_up_nose',
    'legs_apart',
    'asymmetric_mouth',
]

SEVERE_SIGNALS = [
    'shoulder_droop',
    'chest_closed',
    'shoulder_hunched',
    'ankles_locked',
    'feet_still',
    'grab_back_neck',
]

MODERATE_SIGNALS = [
    'shoulder_tense',
    'arms_crossed',
    'leg_shaking',
    'pull_collar',
    'hand_mouth',
    'lean_back',
]

MILD_SIGNALS = [
    'touch_neck',
    'shrug_symmetric',
    'hands_in_pockets',
    'tilt_head',
]
