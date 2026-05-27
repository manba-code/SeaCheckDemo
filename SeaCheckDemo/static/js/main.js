const socket = io();

let cameraActive = false;

socket.on('connect', function() {
    document.getElementById('connection-status').className = 'status-dot connected';
    document.getElementById('connection-text').textContent = '已连接';
});

socket.on('disconnect', function() {
    document.getElementById('connection-status').className = 'status-dot disconnected';
    document.getElementById('connection-text').textContent = '未连接';
});

socket.on('analysis_update', function(data) {
    if (data.frame) {
        const img = document.getElementById('video-feed');
        img.src = 'data:image/jpeg;base64,' + data.frame;
        img.style.display = 'block';
        document.getElementById('video-placeholder').style.display = 'none';
    }

    if (data.results) {
        updateEmotionPanel(data.results);
        updateWarningPanel(data.results.warning);
        updateSuggestionPanel(data.results.suggestion);
    }
});

socket.on('text_analysis', function(data) {
    updateSpeechResult(data.speech);
    updateEmotionPanel({
        face: { detected: false, emotion: 'neutral', emotion_cn: '中性', confidence: 0, all_scores: {} },
        pose: { detected: false, psychology: 'relaxed', psychology_cn: '放松/正常', confidence: 0, all_scores: {} },
        speech: data.speech,
        emotion: data.emotion,
    });
    updateWarningPanel(data.warning);
    updateSuggestionPanel(data.suggestion);
});

function startCamera() {
    socket.emit('start_camera');
    cameraActive = true;
    document.getElementById('btn-start').disabled = true;
    document.getElementById('btn-stop').disabled = false;
}

function stopCamera() {
    socket.emit('stop_camera');
    cameraActive = false;
    document.getElementById('btn-start').disabled = false;
    document.getElementById('btn-stop').disabled = true;
    document.getElementById('video-feed').style.display = 'none';
    document.getElementById('video-placeholder').style.display = 'flex';
}

function analyzeText() {
    const text = document.getElementById('text-input').value.trim();
    if (!text) return;
    socket.emit('text_input', { text: text });
}

function updateEmotionPanel(data) {
    const emotion = data.emotion || {};
    const face = data.face || {};
    const pose = data.pose || {};
    const speech = data.speech || {};

    document.getElementById('primary-emotion-label').textContent = emotion.psychology_cn || '--';
    document.getElementById('primary-emotion-value').textContent = emotion.psychology || '--';
    document.getElementById('primary-emotion-confidence').textContent =
        emotion.confidence ? '置信度: ' + (emotion.confidence * 100).toFixed(1) + '%' : '';

    if (face.detected) {
        document.getElementById('face-emotion').textContent = face.emotion_cn || '--';
        document.getElementById('face-progress').style.width = (face.confidence * 100) + '%';
    } else {
        document.getElementById('face-emotion').textContent = '未检测';
        document.getElementById('face-progress').style.width = '0%';
    }

    if (pose.detected) {
        document.getElementById('pose-emotion').textContent = pose.psychology_cn || '--';
        document.getElementById('pose-progress').style.width = (pose.confidence * 100) + '%';
    } else {
        document.getElementById('pose-emotion').textContent = '未检测';
        document.getElementById('pose-progress').style.width = '0%';
    }

    if (speech.detected) {
        document.getElementById('speech-emotion').textContent = speech.psychology_cn || '--';
        document.getElementById('speech-progress').style.width = (speech.confidence * 100) + '%';
    } else {
        document.getElementById('speech-emotion').textContent = '未检测';
        document.getElementById('speech-progress').style.width = '0%';
    }

    const scoresContainer = document.getElementById('emotion-scores');
    const allScores = emotion.all_scores || {};
    const nameMap = {
        'anxiety': '焦虑', 'fear': '恐惧', 'anger': '愤怒',
        'depression': '低落', 'concealment': '隐瞒', 'inferiority': '自卑',
        'relaxed': '放松',
    };
    let html = '';
    for (const [key, value] of Object.entries(allScores)) {
        const name = nameMap[key] || key;
        html += '<div class="score-item"><span class="score-name">' + name +
            '</span><span class="score-value">' + (value * 100).toFixed(1) + '%</span></div>';
    }
    scoresContainer.innerHTML = html;
}

function updateWarningPanel(warning) {
    if (!warning) return;

    const level = warning.level || 0;
    document.getElementById('level-number').textContent = level;

    const levelTextMap = {
        0: '正常', 1: '轻度预警', 2: '中度预警', 3: '重度预警', 4: '危机预警'
    };
    document.getElementById('level-text').textContent = levelTextMap[level] || '正常';

    const colorMap = {
        0: '#ccd6f6', 1: '#4CAF50', 2: '#FF9800', 3: '#F44336', 4: '#9C27B0'
    };
    document.getElementById('level-number').style.color = colorMap[level] || '#ccd6f6';

    document.querySelectorAll('.level-segment').forEach(function(seg) {
        seg.className = 'level-segment';
        const segLevel = parseInt(seg.dataset.level);
        if (segLevel <= level) {
            seg.classList.add('active-' + segLevel);
        }
    });

    document.getElementById('warning-duration').textContent =
        warning.duration_minutes ? warning.duration_minutes.toFixed(1) + ' 分钟' : '--';

    const signals = warning.signals_detected || [];
    document.getElementById('warning-signals').textContent =
        signals.length > 0 ? signals.join('、') : '无异常信号';

    document.getElementById('warning-intervention').textContent =
        warning.intervention || '无需干预';
}

function updateSuggestionPanel(suggestion) {
    if (!suggestion) return;

    document.getElementById('suggestion-message').textContent = suggestion.message || '等待检测结果...';

    const details = document.getElementById('suggestion-details');
    details.style.display = 'none';

    if (suggestion.status === 'normal') return;

    details.style.display = 'block';

    const scriptsSection = document.getElementById('scripts-section');
    const actionsSection = document.getElementById('actions-section');
    const selfRegSection = document.getElementById('self-reg-section');
    const crisisSection = document.getElementById('crisis-section');

    scriptsSection.style.display = 'none';
    actionsSection.style.display = 'none';
    selfRegSection.style.display = 'none';
    crisisSection.style.display = 'none';

    if (suggestion.scripts && suggestion.scripts.length > 0) {
        scriptsSection.style.display = 'block';
        document.getElementById('suggestion-scripts').innerHTML =
            suggestion.scripts.map(function(s) { return '<li>' + s + '</li>'; }).join('');
    }

    if (suggestion.actions && suggestion.actions.length > 0) {
        actionsSection.style.display = 'block';
        document.getElementById('suggestion-actions').innerHTML =
            suggestion.actions.map(function(a) { return '<li>' + a + '</li>'; }).join('');
    }

    if (suggestion.self_regulation && suggestion.self_regulation.length > 0) {
        selfRegSection.style.display = 'block';
        document.getElementById('suggestion-self-reg').innerHTML =
            suggestion.self_regulation.map(function(s) { return '<li>' + s + '</li>'; }).join('');
    }

    if (suggestion.crisis_steps && suggestion.crisis_steps.length > 0) {
        crisisSection.style.display = 'block';
        document.getElementById('suggestion-crisis').innerHTML =
            suggestion.crisis_steps.map(function(s) {
                return '<li><strong>' + s.action + '：</strong>' + s.detail + '</li>';
            }).join('');
    }
}

function updateSpeechResult(speech) {
    const resultDiv = document.getElementById('speech-result');
    if (speech && speech.detected) {
        resultDiv.style.display = 'block';
        document.getElementById('speech-psychology').textContent = speech.psychology_cn || '--';
        document.getElementById('speech-confidence').textContent =
            speech.confidence ? (speech.confidence * 100).toFixed(1) + '%' : '--';
    } else {
        resultDiv.style.display = 'none';
    }
}

function loadHistory() {
    fetch('/api/history?limit=20')
        .then(function(response) { return response.json(); })
        .then(function(data) {
            const tbody = document.getElementById('history-body');
            if (!data || data.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6" class="empty-row">暂无记录</td></tr>';
                return;
            }

            const psychologyCnMap = {
                'anxiety': '焦虑', 'fear': '恐惧', 'anger': '愤怒',
                'depression': '低落', 'concealment': '隐瞒', 'inferiority': '自卑',
                'relaxed': '放松', 'unknown': '未知',
            };

            tbody.innerHTML = data.map(function(row) {
                const ts = row.timestamp ? new Date(row.timestamp).toLocaleString('zh-CN') : '--';
                const faceEm = row.face_emotion || '--';
                const posePs = psychologyCnMap[row.pose_psychology] || row.pose_psychology || '--';
                const combPs = psychologyCnMap[row.combined_psychology] || row.combined_psychology || '--';
                const wl = row.warning_level || 0;
                const badge = '<span class="warning-badge level-' + wl + '">' + wl + '级</span>';
                const sug = row.suggestion ? row.suggestion.substring(0, 30) + (row.suggestion.length > 30 ? '...' : '') : '--';

                return '<tr><td>' + ts + '</td><td>' + faceEm + '</td><td>' + posePs +
                    '</td><td>' + combPs + '</td><td>' + badge + '</td><td>' + sug + '</td></tr>';
            }).join('');
        })
        .catch(function(err) {
            console.error('Load history error:', err);
        });
}

loadHistory();
