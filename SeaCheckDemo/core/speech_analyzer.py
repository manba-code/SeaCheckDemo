import re
import time
from knowledge.speech_rules import (
    SPEED_CATEGORIES, NEGATION_WORDS, ABSOLUTE_WORDS, VAGUE_WORDS,
    APOLOGY_WORDS, SUBMISSION_WORDS, WORD_CATEGORY_RULES,
    RHETORICAL_PATTERNS, QUESTION_PATTERNS, SENTENCE_RULES,
    DEPRESSION_LANGUAGE_SIGNALS, SPEECH_PSYCHOLOGY_MAP,
    EMOTION_VOCABULARY,
)


class SpeechAnalyzer:
    def __init__(self):
        self._text_buffer = []
        self._start_time = time.time()
        self._char_count = 0

    def reset(self):
        self._text_buffer = []
        self._start_time = time.time()
        self._char_count = 0

    def add_text(self, text):
        if not text or not text.strip():
            return
        self._text_buffer.append(text.strip())
        self._char_count += len(text.strip())

    def _analyze_speed(self):
        elapsed = time.time() - self._start_time
        if elapsed < 1 or self._char_count == 0:
            return {
            'category': 'normal',
            'name_cn': '语速正常',
            'chars_per_minute': 0,
            'psychology': 'relaxed',
            'confidence': 0.3,
        }

        cpm = (self._char_count / elapsed) * 60

        for cat_name, cat_info in SPEED_CATEGORIES.items():
            low, high = cat_info['range']
            if low <= cpm < high:
                return {
                    'category': cat_name,
                    'name_cn': cat_info['name_cn'],
                    'chars_per_minute': round(cpm, 1),
                    'psychology': cat_info['psychology'],
                    'confidence': cat_info['confidence'],
                }

        return {
            'category': 'normal',
            'name_cn': '语速正常',
            'chars_per_minute': round(cpm, 1),
            'psychology': 'relaxed',
            'confidence': 0.3,
        }

    def _analyze_word_usage(self, text):
        total_chars = len(text)
        if total_chars == 0:
            return {}

        word_counts = {
            'negation': sum(text.count(w) for w in NEGATION_WORDS),
            'absolute': sum(text.count(w) for w in ABSOLUTE_WORDS),
            'vague': sum(text.count(w) for w in VAGUE_WORDS),
            'apology': sum(text.count(w) for w in APOLOGY_WORDS),
            'submission': sum(text.count(w) for w in SUBMISSION_WORDS),
        }

        word_ratios = {k: v / total_chars for k, v in word_counts.items()}

        results = {}
        for cat_key, rule in WORD_CATEGORY_RULES.items():
            ratio_key = cat_key.replace('high_', '')
            if ratio_key in word_ratios:
                ratio = word_ratios[ratio_key]
                if ratio > rule['threshold']:
                    results[cat_key] = {
                        'name_cn': rule['name_cn'],
                        'ratio': round(ratio, 4),
                        'psychology': rule['psychology'],
                        'confidence': rule['confidence'],
                    }

        return results

    def _analyze_sentence_structure(self, text):
        if not text:
            return {}

        sentences = re.split(r'[。！？；\n]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        if not sentences:
            return {}

        total_sentences = len(sentences)

        rhetorical_count = 0
        for pattern in RHETORICAL_PATTERNS:
            rhetorical_count += len(re.findall(pattern, text))

        question_count = 0
        for pattern in QUESTION_PATTERNS:
            question_count += len(re.findall(pattern, text))

        seen = {}
        repetition_count = 0
        for s in sentences:
            s_clean = s.strip()
            if len(s_clean) > 3:
                if s_clean in seen:
                    repetition_count += 1
                seen[s_clean] = True

        incomplete_count = sum(1 for s in sentences if len(s.strip()) < 4 and s.strip())

        results = {}

        rhetorical_ratio = rhetorical_count / max(total_sentences, 1)
        if rhetorical_ratio > SENTENCE_RULES['high_rhetorical']['threshold']:
            results['high_rhetorical'] = {
                'name_cn': SENTENCE_RULES['high_rhetorical']['name_cn'],
                'ratio': round(rhetorical_ratio, 4),
                'psychology': SENTENCE_RULES['high_rhetorical']['psychology'],
                'confidence': SENTENCE_RULES['high_rhetorical']['confidence'],
            }

        question_ratio = question_count / max(total_sentences, 1)
        if question_ratio > SENTENCE_RULES['high_question']['threshold']:
            results['high_question'] = {
                'name_cn': SENTENCE_RULES['high_question']['name_cn'],
                'ratio': round(question_ratio, 4),
                'psychology': SENTENCE_RULES['high_question']['psychology'],
                'confidence': SENTENCE_RULES['high_question']['confidence'],
            }

        repetition_ratio = repetition_count / max(total_sentences, 1)
        if repetition_ratio > SENTENCE_RULES['high_repetition']['threshold']:
            results['high_repetition'] = {
                'name_cn': SENTENCE_RULES['high_repetition']['name_cn'],
                'ratio': round(repetition_ratio, 4),
                'psychology': SENTENCE_RULES['high_repetition']['psychology'],
                'confidence': SENTENCE_RULES['high_repetition']['confidence'],
            }

        incomplete_ratio = incomplete_count / max(total_sentences, 1)
        if incomplete_ratio > SENTENCE_RULES['incomplete_sentences']['threshold']:
            results['incomplete_sentences'] = {
                'name_cn': SENTENCE_RULES['incomplete_sentences']['name_cn'],
                'ratio': round(incomplete_ratio, 4),
                'psychology': SENTENCE_RULES['incomplete_sentences']['psychology'],
                'confidence': SENTENCE_RULES['incomplete_sentences']['confidence'],
            }

        return results

    def _detect_depression_signals(self, text):
        signals_found = []
        for category, phrases in DEPRESSION_LANGUAGE_SIGNALS.items():
            for phrase in phrases:
                if phrase in text:
                    signals_found.append({
                        'category': category,
                        'phrase': phrase,
                        'psychology': 'depression',
                    })
        return signals_found

    def _detect_emotion_vocabulary(self, text):
        emotion_scores = {}
        detected_words = {}

        for psychology, vocab_config in EMOTION_VOCABULARY.items():
            total_score = 0.0
            words_found = []
            word_count = 0

            for intensity in ['high', 'medium', 'low']:
                words = vocab_config.get(intensity, [])
                weight = vocab_config['weight'].get(intensity, 0.3)
                for word in words:
                    if word in text:
                        total_score += weight
                        word_count += 1
                        words_found.append({'word': word, 'intensity': intensity, 'weight': weight})

            if total_score > 0:
                density_bonus = min(0.5, word_count * 0.1)
                emotion_scores[psychology] = total_score + density_bonus
                detected_words[psychology] = words_found

        return emotion_scores, detected_words

    def _compute_psychology_scores(self, speed_result, word_results, sentence_results, depression_signals):
        scores = {cat: 0.0 for cat in SPEECH_PSYCHOLOGY_MAP}

        if speed_result:
            scores[speed_result['psychology']] += speed_result['confidence']

        for cat_key, result in word_results.items():
            scores[result['psychology']] += result['confidence']

        for cat_key, result in sentence_results.items():
            scores[result['psychology']] += result['confidence']

        for signal in depression_signals:
            scores[signal['psychology']] += 0.5

        total = sum(scores.values())
        if total > 0:
            normalized = {k: v / total for k, v in scores.items()}
        else:
            normalized = scores

        dominant = max(normalized, key=normalized.get)
        return dominant, normalized

    def analyze(self, text=None):
        if text:
            self.add_text(text)

        full_text = ''.join(self._text_buffer)

        if not full_text:
            return {
                'detected': False,
                'psychology': 'relaxed',
                'psychology_cn': '放松/正常',
                'confidence': 0.0,
                'all_scores': {},
                'speed': {},
                'word_analysis': {},
                'sentence_analysis': {},
                'depression_signals': [],
            }

        speed_result = self._analyze_speed()
        word_results = self._analyze_word_usage(full_text)
        sentence_results = self._analyze_sentence_structure(full_text)
        depression_signals = self._detect_depression_signals(full_text)

        dominant, all_scores = self._compute_psychology_scores(
            speed_result, word_results, sentence_results, depression_signals
        )

        return {
            'detected': True,
            'psychology': dominant,
            'psychology_cn': SPEECH_PSYCHOLOGY_MAP[dominant]['name_cn'],
            'confidence': round(all_scores[dominant], 3),
            'all_scores': {k: round(v, 3) for k, v in all_scores.items()},
            'speed': speed_result,
            'word_analysis': word_results,
            'sentence_analysis': sentence_results,
            'depression_signals': depression_signals,
            'text_length': len(full_text),
        }

    def analyze_text_only(self, text):
        if not text or not text.strip():
            return {
                'detected': False,
                'psychology': 'relaxed',
                'psychology_cn': '放松/正常',
                'confidence': 0.0,
                'all_scores': {},
            }

        word_results = self._analyze_word_usage(text)
        sentence_results = self._analyze_sentence_structure(text)
        depression_signals = self._detect_depression_signals(text)
        emotion_scores, detected_words = self._detect_emotion_vocabulary(text)

        scores = {cat: 0.0 for cat in SPEECH_PSYCHOLOGY_MAP}

        for cat_key, result in word_results.items():
            scores[result['psychology']] += result['confidence'] * 0.5
        for cat_key, result in sentence_results.items():
            scores[result['psychology']] += result['confidence'] * 0.5
        for signal in depression_signals:
            scores[signal['psychology']] += 0.3

        has_strong_emotion = False
        max_emotion_score = 0
        for psychology, score in emotion_scores.items():
            boosted_score = score * 2.5
            scores[psychology] += boosted_score
            if score > max_emotion_score:
                max_emotion_score = score
            if score >= 1.0:
                has_strong_emotion = True

        if has_strong_emotion:
            for psychology in scores:
                if psychology not in emotion_scores or emotion_scores.get(psychology, 0) < 0.3:
                    scores[psychology] *= 0.3

        total = sum(scores.values())
        if total > 0:
            normalized = {k: v / total for k, v in scores.items()}
        else:
            normalized = {k: 1.0 / len(scores) for k in scores}

        dominant = max(normalized, key=normalized.get)

        return {
            'detected': True,
            'psychology': dominant,
            'psychology_cn': SPEECH_PSYCHOLOGY_MAP[dominant]['name_cn'],
            'confidence': round(normalized[dominant], 3),
            'all_scores': {k: round(v, 3) for k, v in normalized.items()},
            'word_analysis': word_results,
            'sentence_analysis': sentence_results,
            'depression_signals': depression_signals,
            'emotion_vocabulary': detected_words,
        }
