SPEED_CATEGORIES = {
    'very_fast': {
        'name_cn': '语速极快',
        'range': (250, float('inf')),
        'psychology': 'anxiety',
        'confidence': 0.6,
        'description': '紧张、焦虑、急于辩解、想掩饰、兴奋',
    },
    'fast': {
        'name_cn': '语速偏快',
        'range': (200, 250),
        'psychology': 'anxiety',
        'confidence': 0.4,
        'description': '轻微紧张或兴奋',
    },
    'normal': {
        'name_cn': '语速正常',
        'range': (120, 200),
        'psychology': 'relaxed',
        'confidence': 0.3,
        'description': '正常状态',
    },
    'slow': {
        'name_cn': '语速偏慢',
        'range': (80, 120),
        'psychology': 'depression',
        'confidence': 0.4,
        'description': '认真、严肃、犹豫、思考措辞',
    },
    'very_slow': {
        'name_cn': '语速极慢',
        'range': (0, 80),
        'psychology': 'depression',
        'confidence': 0.6,
        'description': '压抑、极度犹豫、可能撒谎',
    },
}

NEGATION_WORDS = ['不', '没', '没有', '别', '不用', '不是', '不对', '无', '未', '勿', '莫']
ABSOLUTE_WORDS = ['一定', '肯定', '绝对', '必须', '从来', '总是', '永远', '绝不']
VAGUE_WORDS = ['可能', '大概', '也许', '应该', '或许', '差不多', '好像', '似乎']
APOLOGY_WORDS = ['对不起', '抱歉', '不好意思', '抱歉了', '劳驾', '麻烦了']
SUBMISSION_WORDS = ['随便', '都行', '无所谓', '看你', '听你的', '都可以']

WORD_CATEGORY_RULES = {
    'high_negation': {
        'name_cn': '频繁否定词',
        'threshold': 0.08,
        'psychology': 'concealment',
        'confidence': 0.6,
        'description': '防御心强、习惯性反驳、抗拒',
    },
    'high_absolute': {
        'name_cn': '频繁绝对词',
        'threshold': 0.05,
        'psychology': 'anger',
        'confidence': 0.5,
        'description': '固执、偏执、控制欲',
    },
    'high_vague': {
        'name_cn': '频繁模糊词',
        'threshold': 0.06,
        'psychology': 'concealment',
        'confidence': 0.55,
        'description': '不自信、犹豫、不想承担后果',
    },
    'high_apology': {
        'name_cn': '频繁道歉',
        'threshold': 0.04,
        'psychology': 'inferiority',
        'confidence': 0.65,
        'description': '讨好型人格、自卑、怕麻烦别人',
    },
    'high_submission': {
        'name_cn': '频繁顺从词',
        'threshold': 0.05,
        'psychology': 'inferiority',
        'confidence': 0.6,
        'description': '敷衍、逃避选择、内心不满但不想冲突',
    },
}

RHETORICAL_PATTERNS = ['难道', '不然呢', '你觉得呢', '不是吗', '怎么不', '何不']
QUESTION_PATTERNS = ['吗', '呢', '吧', '是不是', '对不对', '可以吗']
REPETITION_THRESHOLD = 0.15

SENTENCE_RULES = {
    'high_rhetorical': {
        'name_cn': '反问句多',
        'threshold': 0.1,
        'psychology': 'anger',
        'confidence': 0.6,
        'description': '攻击性、挑衅、不服气',
    },
    'high_question': {
        'name_cn': '疑问句多',
        'threshold': 0.2,
        'psychology': 'inferiority',
        'confidence': 0.5,
        'description': '不自信、缺乏安全感、需要他人肯定',
    },
    'high_repetition': {
        'name_cn': '重复句多',
        'threshold': REPETITION_THRESHOLD,
        'psychology': 'anxiety',
        'confidence': 0.6,
        'description': '焦虑、强调、怕对方没听进去',
    },
    'incomplete_sentences': {
        'name_cn': '话只说一半',
        'threshold': 0.15,
        'psychology': 'concealment',
        'confidence': 0.55,
        'description': '有所隐瞒、欲言又止、试探',
    },
}

DEPRESSION_LANGUAGE_SIGNALS = {
    'cutoff_phrases': ['算了', '就这样吧', '说了你也不懂', '无所谓', '没意思'],
    'hopeless_phrases': ['所有人都这样', '从来没好事', '没用的', '不可能', '完了'],
    'minimal_response': ['嗯', '哦', '好', '行', '对'],
}

EMOTION_VOCABULARY = {
    'anxiety': {
        'high': ['惶恐', '惊恐', '极度焦虑', '极度紧张', '极度不安', '心悸', '坐立不安', '焦躁', '烦躁不安', '提心吊胆', '忐忑不安', '惊慌失措', '手足无措', '不知所措', '六神无主', '心神不宁', '寝食难安', '如坐针毡'],
        'medium': ['焦虑', '紧张', '不安', '心慌', '着急', '急躁', '忧虑', '担忧', '担心', '不踏实', '心里没底', '悬着心', '放不下心', '忐忑', '慌张', '慌乱'],
        'low': ['有点担心', '稍微紧张', '有点不安', '有点焦虑'],
        'weight': {'high': 0.9, 'medium': 0.6, 'low': 0.3},
    },
    'fear': {
        'high': ['极度恐惧', '非常恐惧', '极度害怕', '非常害怕', '惊骇', '惊惧', '战栗', '颤抖不止', '毛骨悚然', '不寒而栗', '胆战心惊', '心惊胆战', '魂飞魄散', '吓得', '吓死', '吓坏', '吓傻', '惊魂未定', '惊弓之鸟', '草木皆兵', '风声鹤唳', '惊恐万状'],
        'medium': ['恐惧', '害怕', '畏惧', '惧怕', '胆怯', '怯懦', '畏缩', '退缩', '不敢', '可怕', '吓人', '心惊', '胆寒'],
        'low': ['有点怕', '有些害怕', '有点恐惧'],
        'weight': {'high': 0.9, 'medium': 0.6, 'low': 0.3},
    },
    'depression': {
        'high': ['极度抑郁', '非常抑郁', '绝望', '彻底绝望', '生无可恋', '想死', '不想活', '活着没意思', '极度压抑', '非常压抑', '窒息', '透不过气', '喘不过气', '极度沉重', '崩溃', '彻底崩溃', '绝望无助', '万念俱灰', '心如死灰', '心灰意冷', '颓废', '萎靡不振', '痛不欲生'],
        'medium': ['抑郁', '压抑', '低落', '消沉', '沮丧', '失落', '灰心', '气馁', '颓丧', '郁闷', '烦闷', '苦闷', '沉重', '压抑感', '无力感', '无助', '孤独', '寂寞', '孤单', '凄凉', '凄惨', '悲惨', '痛苦', '煎熬', '折磨', '挣扎', '心累', '疲惫', '心力交瘁'],
        'low': ['有点低落', '有点郁闷', '心情不好', '不太开心', '有点失落', '有点沮丧'],
        'weight': {'high': 0.9, 'medium': 0.6, 'low': 0.3},
    },
    'anger': {
        'high': ['暴怒', '狂怒', '震怒', '极其愤怒', '非常愤怒', '气死', '气炸了', '气疯了', '火冒三丈', '怒火中烧', '怒不可遏', '怒发冲冠', '暴跳如雷', '大发雷霆', '怒气冲冲', '愤恨', '憎恨', '仇恨', '怨恨', '恼羞成怒', '怒火冲天'],
        'medium': ['愤怒', '气愤', '生气', '恼火', '烦躁', '厌烦', '讨厌', '厌恶', '反感', '不满', '抱怨', '埋怨', '责怪', '指责', '批评', '抗议', '反对', '恼怒', '激怒'],
        'low': ['有点生气', '有点烦', '不太满意', '有点不满'],
        'weight': {'high': 0.9, 'medium': 0.6, 'low': 0.3},
    },
    'inferiority': {
        'high': ['极度自卑', '非常自卑', '一无是处', '毫无价值', '废物', '没用的人', '失败者', '彻底失败', '什么都做不好', '什么都做不了', '累赘', '负担', '拖累', '多余的人', '活该', '自作自受'],
        'medium': ['自卑', '不如人', '比不上', '差劲', '糟糕', '没用', '无能', '懦弱', '软弱', '脆弱', '不行', '做不到', '没信心', '没自信', '不自信', '怀疑自己', '自责', '内疚', '愧疚'],
        'low': ['有点自卑', '不太自信', '信心不足', '有点不自信'],
        'weight': {'high': 0.9, 'medium': 0.6, 'low': 0.3},
    },
    'concealment': {
        'high': ['隐瞒', '欺骗', '撒谎', '说谎', '骗人', '不告诉你', '不想说', '不能说', '保密', '隐藏', '掩盖', '掩饰', '伪装', '假装', '编造', '虚构'],
        'medium': ['算了', '没什么', '没事', '不说', '不想提', '别问了', '不知道', '不清楚', '忘了', '记不清', '不想谈', '无可奉告'],
        'low': ['可能吧', '也许', '大概', '不太清楚'],
        'weight': {'high': 0.8, 'medium': 0.5, 'low': 0.2},
    },
    'relaxed': {
        'high': ['非常开心', '特别开心', '超级开心', '开心极了', '高兴极了', '快乐极了', '幸福极了', '心花怒放', '欣喜若狂', '喜出望外', '喜不自胜', '欢天喜地', '兴高采烈', '手舞足蹈', '眉开眼笑', '笑逐颜开', '喜笑颜开', '心满意足', '非常满足', '特别满足', '无比幸福', '非常幸福', '特别幸福', '心情超好', '状态超好', '感觉超棒'],
        'medium': ['开心', '高兴', '快乐', '幸福', '满足', '愉快', '舒畅', '轻松', '放松', '惬意', '舒服', '舒适', '安心', '踏实', '平静', '宁静', '心情好', '心情不错', '心情挺好', '感觉不错', '感觉很好', '挺好的', '还不错', '很顺利', '一切顺利'],
        'low': ['还行', '还可以', '还好', '正常', '一般', '没什么问题', '没什么事', '没问题'],
        'weight': {'high': 0.9, 'medium': 0.6, 'low': 0.3},
    },
}

LYING_LANGUAGE_SIGNALS = {
    'over_detail': '异常详细的细节',
    'pronoun_vague': '代词模糊，用"我们"代替"我"',
    'scripted': '说话像背稿，没有自然停顿',
    'deflection': '反问对方转移话题',
    'over_emphasis': '语气突然过于坚定',
}

SPEECH_PSYCHOLOGY_MAP = {
    'anxiety': {
        'name_cn': '焦虑/紧张',
        'indicators': ['语速快', '填充词过量', '自我打断修正', '灾难化用词', '反复确认'],
    },
    'fear': {
        'name_cn': '恐惧/应激',
        'indicators': ['声音变小含糊', '很久才回应', '习惯性沉默', '语速忽快忽慢'],
    },
    'anger': {
        'name_cn': '愤怒/冲突',
        'indicators': ['声音变大拔高', '祈使句', '打断对方', '反问审判', '否定式关心'],
    },
    'depression': {
        'name_cn': '低落/抑郁',
        'indicators': ['语言极简', '阻断交流', '失去修饰词', '对未来无望', '截断话题'],
    },
    'concealment': {
        'name_cn': '隐瞒/设防',
        'indicators': ['语言碎片化', '反问式回避', '模糊限制语', '拖延语气词', '过度解释'],
    },
    'inferiority': {
        'name_cn': '自卑/讨好',
        'indicators': ['句尾上扬求认可', '大量解释', '不敢直接提需求', '自贬铺垫', '过度礼貌'],
    },
    'relaxed': {
        'name_cn': '放松/正常',
        'indicators': ['语气平稳', '语速适中', '直接表达', '不频繁道歉', '敢于停顿'],
    },
}
