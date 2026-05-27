INTERVENTION_KNOWLEDGE = {
    'one_on_one': {
        'anxiety': {
            'scripts': [
                '看你有点紧张，慢慢说，不着急。',
                '深呼吸，放松一下，我在这里陪你。',
                '有什么压力可以说出来，我们一起想办法。',
            ],
            'actions': [
                '放缓语速',
                '身体微前倾',
                '掌心向上摊开',
                '不紧盯压迫',
            ],
        },
        'depression': {
            'scripts': [
                '最近辛苦你了，有困难咱们一起解决。',
                '你不是一个人在扛，大家都在。',
                '今天感觉怎么样？想聊聊吗？',
            ],
            'actions': [
                '保持平视',
                '肩膀放松',
                '鼓励挺直腰背',
                '给予肯定和认可',
            ],
        },
        'concealment': {
            'scripts': [
                '我没有指责你，只是想了解情况。',
                '你可以信任我，这里说的不会传出去。',
                '不管什么事，说出来会好受一些。',
            ],
            'actions': [
                '后退半步保持安全距离',
                '不直视紧盯',
                '语气柔和',
                '不追问细节',
            ],
        },
        'fear': {
            'scripts': [
                '这里很安全，我们会保护你。',
                '不用害怕，慢慢来。',
                '你现在安全了，可以放松了。',
            ],
            'actions': [
                '降低姿态',
                '不突然靠近',
                '引导放松脚踝',
                '提供安全感',
            ],
        },
        'anger': {
            'scripts': [
                '我理解你心情不好，先冷静一下。',
                '你的感受我理解，我们一起看看怎么解决。',
                '先喝口水，休息一下再说。',
            ],
            'actions': [
                '保持中立',
                '不挑衅',
                '引导松开拳头',
                '放松肩膀',
            ],
        },
        'inferiority': {
            'scripts': [
                '你做得很好，不用太在意别人的看法。',
                '你的想法很重要，大胆说出来。',
                '每个人都有不擅长的事，这很正常。',
            ],
            'actions': [
                '给予积极反馈',
                '鼓励挺胸抬头',
                '认真倾听',
                '避免居高临下',
            ],
        },
    },
    'group': {
        'relaxation': {
            'name_cn': '放松训练',
            'steps': [
                '引导肩膀下沉',
                '手腕放松',
                '打开胸腔',
                '深呼吸三次',
            ],
        },
        'breathing': {
            'name_cn': '呼吸调节',
            'steps': [
                '平复呼吸急促',
                '4-7-8呼吸法：吸气4秒-屏息7秒-呼气8秒',
                '胸口起伏大的焦虑或愤怒者优先',
            ],
        },
        'ice_breaking': {
            'name_cn': '肢体破冰',
            'steps': [
                '鼓励歪头倾听',
                '掌心向上交流',
                '降低防御',
                '互相拍肩鼓励',
            ],
        },
        'space_release': {
            'name_cn': '空间释放',
            'steps': [
                '引导舒展腰部',
                '活动下肢',
                '减少僵坐抑郁',
                '简单拉伸运动',
            ],
        },
    },
    'crisis': {
        'steps': [
            {'order': 1, 'action': '立即隔离', 'detail': '带离人群，避免二次刺激'},
            {'order': 2, 'action': '安全安抚', 'detail': '引导颈部放松、松开拳头、脚踝解锁、缓慢呼吸'},
            {'order': 3, 'action': '禁止刺激', 'detail': '不直视挑衅、不逼迫对话、不批评指责'},
            {'order': 4, 'action': '岸基联动', 'detail': '上报情况、远程心理支持、必要时靠岸就医'},
        ],
    },
    'self_regulation': {
        'anxiety': {
            'name_cn': '焦虑时自我调节',
            'steps': [
                '停止摸颈、搓手',
                '掌心向上、肩膀下沉',
                '深呼吸三次',
                '闭眼放松30秒',
            ],
        },
        'depression': {
            'name_cn': '低落时自我调节',
            'steps': [
                '挺直腰板',
                '打开胸腔',
                '抬头平视',
                '激活自信体态',
            ],
        },
        'fear': {
            'name_cn': '紧张时自我调节',
            'steps': [
                '放松手腕',
                '活动脚踝',
                '轻轻抖肩',
                '释放压力',
            ],
        },
        'concealment': {
            'name_cn': '设防时自我调节',
            'steps': [
                '身体微前倾',
                '歪头倾听',
                '主动降低心理防线',
                '尝试表达真实想法',
            ],
        },
    },
    'taboos': [
        '禁止当面说"你在说谎"或"你有心理问题"（触发防御）',
        '禁止紧盯眼睛、逼近身体、居高临下（加剧恐惧、愤怒）',
        '禁止公开点评他人肢体动作（侵犯隐私、引发抵触）',
        '禁止忽视轻度信号（小焦虑易累积成大危机）',
    ],
}

def get_intervention(emotion_type, warning_level, psychology=None):
    result = {
        'scripts': [],
        'actions': [],
        'self_regulation': [],
        'taboos': INTERVENTION_KNOWLEDGE['taboos'],
    }

    target = psychology if psychology else emotion_type
    target_map = {
        'happy': 'relaxed',
        'sad': 'depression',
        'angry': 'anger',
        'fear': 'fear',
        'disgust': 'concealment',
        'surprise': 'relaxed',
        'contempt': 'anger',
        'neutral': 'relaxed',
    }

    if target in target_map:
        target = target_map[target]

    if target in INTERVENTION_KNOWLEDGE['one_on_one']:
        one_on_one = INTERVENTION_KNOWLEDGE['one_on_one'][target]
        result['scripts'] = one_on_one.get('scripts', [])
        result['actions'] = one_on_one.get('actions', [])

    if target in INTERVENTION_KNOWLEDGE['self_regulation']:
        result['self_regulation'] = INTERVENTION_KNOWLEDGE['self_regulation'][target]['steps']

    if warning_level >= 4:
        result['crisis_steps'] = INTERVENTION_KNOWLEDGE['crisis']['steps']
    elif warning_level >= 2:
        result['group_activities'] = list(INTERVENTION_KNOWLEDGE['group'].keys())

    return result
