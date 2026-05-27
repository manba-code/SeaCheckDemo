from knowledge.intervention import get_intervention, INTERVENTION_KNOWLEDGE


class SuggestionEngine:
    def __init__(self):
        pass

    def generate(self, emotion_result, warning_result):
        psychology = emotion_result.get('psychology', 'relaxed')
        face_emotion = emotion_result.get('face_emotion', 'neutral')
        warning_level = warning_result.get('level', 0)

        if warning_level == 0:
            return {
                'status': 'normal',
                'message': '当前状态正常，无需特殊干预',
                'scripts': [],
                'actions': [],
                'self_regulation': [],
                'crisis_steps': [],
                'taboos': INTERVENTION_KNOWLEDGE['taboos'],
            }

        intervention = get_intervention(face_emotion, warning_level, psychology)

        result = {
            'status': 'warning',
            'message': self._generate_summary_message(psychology, warning_level),
            'scripts': intervention.get('scripts', []),
            'actions': intervention.get('actions', []),
            'self_regulation': intervention.get('self_regulation', []),
            'taboos': intervention.get('taboos', []),
        }

        if warning_level >= 4:
            result['crisis_steps'] = intervention.get('crisis_steps', [])
            result['message'] = '⚠️ 危机预警！请立即采取干预措施！'

        if warning_level >= 2 and 'group_activities' in intervention:
            result['group_activities'] = intervention.get('group_activities', [])

        return result

    def _generate_summary_message(self, psychology, warning_level):
        psychology_cn_map = {
            'anxiety': '焦虑',
            'fear': '恐惧',
            'anger': '愤怒',
            'depression': '低落',
            'concealment': '隐瞒/设防',
            'inferiority': '自卑',
            'relaxed': '放松',
        }

        psychology_cn = psychology_cn_map.get(psychology, '未知')

        if warning_level == 1:
            return f'检测到轻微{psychology_cn}信号，建议关注并适当调节'
        elif warning_level == 2:
            return f'检测到持续性{psychology_cn}信号，建议进行一对一疏导'
        elif warning_level == 3:
            return f'检测到严重{psychology_cn}信号，需要专业心理人员介入'
        elif warning_level == 4:
            return f'⚠️ 检测到危机级{psychology_cn}信号，请立即干预！'
        return '状态正常'
