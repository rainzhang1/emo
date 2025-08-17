from flask import Flask, request, jsonify
from nlp_models import NLPModels

app = Flask(__name__)
nlp = NLPModels()  # 初始化NLP模型

@app.route('/')
def index():
    return '''
<!DOCTYPE html>
<html>
<head>
    <title>AI 反向 PUA 工作沟通与决策参谋</title>
    <meta charset="UTF-8">
    <style>
        body { 
            font-family: 'Segoe UI', Arial, sans-serif; 
            margin: 0; 
            padding: 0; 
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            color: #333;
        }
        .container { 
            max-width: 800px; 
            margin: 0 auto; 
            padding: 30px;
            background-color: rgba(255, 255, 255, 0.9);
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            margin-top: 20px;
            margin-bottom: 20px;
        }
        h1 {
            color: #2c3e50;
            text-align: center;
            margin-bottom: 30px;
            border-bottom: 2px solid #4CAF50;
            padding-bottom: 10px;
        }
        h2 {
            color: #3498db;
            margin-top: 25px;
        }
        textarea { 
            width: 100%; 
            height: 150px; 
            margin-bottom: 15px; 
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-family: inherit;
            resize: vertical;
            transition: border 0.3s ease;
        }
        textarea:focus {
            border-color: #4CAF50;
            outline: none;
            box-shadow: 0 0 5px rgba(76, 175, 80, 0.3);
        }
        select {
            padding: 10px;
            border-radius: 5px;
            border: 1px solid #ddd;
            margin-bottom: 15px;
            background-color: white;
        }
        button { 
            padding: 12px 20px; 
            background: #4CAF50; 
            color: white; 
            border: none; 
            cursor: pointer; 
            border-radius: 5px;
            font-weight: bold;
            transition: background 0.3s ease;
            margin-right: 10px;
            margin-bottom: 10px;
        }
        button:hover {
            background: #45a049;
        }
        .result { 
            margin-top: 20px; 
            padding: 20px; 
            background: #fff; 
            border-left: 4px solid #4CAF50; 
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05);
        }
        #options input {
            width: 100%;
            padding: 10px;
            margin-bottom: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>AI 反向 PUA 工作沟通与决策参谋</h1>
        
        <h2>沟通分析</h2>
        <textarea id="analyze-text" placeholder="输入需要分析的文本..."></textarea>
        <select id="analysis-type">
            <option value="tone_sentiment">语气与情感分析</option>
            <option value="pua_detection">PUA话术检测</option>
            <option value="intent_extraction">意图提取</option>
        </select>
        <button onclick="analyze()">分析</button>
        <div id="analyze-result" class="result" style="display:none;"></div>
        
        <h2>文本摘要</h2>
        <textarea id="summarize-text" placeholder="输入需要摘要的长文本..."></textarea>
        <button onclick="summarize()">生成摘要</button>
        <div id="summarize-result" class="result" style="display:none;"></div>
        
        <h2>决策支持</h2>
        <textarea id="scenario" placeholder="描述决策场景..."></textarea>
        <div id="options">
            <input type="text" id="option1" placeholder="方案1">
            <input type="text" id="option2" placeholder="方案2">
        </div>
        <button onclick="addOption()">添加方案</button>
        <button onclick="analyzeDecision()">分析利弊</button>
        <div id="decision-result" class="result" style="display:none;"></div>
    </div>
    
    <script>
        async function analyze() {
            const text = document.getElementById('analyze-text').value;
            const type = document.getElementById('analysis-type').value;
            
            if(!text) {
                alert('请输入文本');
                return;
            }
            
            try {
                const response = await fetch('/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        text: text,
                        analysis_type: type
                    })
                });
                
                const result = await response.json();
                const resultDiv = document.getElementById('analyze-result');
                
                if(type === 'tone_sentiment') {
                    resultDiv.innerHTML = `
                        <h3>分析结果</h3>
                        <p><strong>语气:</strong> ${result.tone}</p>
                        <p><strong>情感:</strong> ${result.sentiment}</p>
                        <p><strong>置信度:</strong> ${result.confidence}</p>
                        <h4>情绪指标:</h4>
                        <ul>
                            <li>紧急度: ${result.emotions.urgency}</li>
                            <li>正式度: ${result.emotions.formality}</li>
                            <li>友好度: ${result.emotions.friendliness}</li>
                        </ul>
                    `;
                } else if(type === 'pua_detection') {
                    let patterns = '';
                    if(result.detected_count > 0) {
                        result.patterns.forEach(p => {
                            patterns += `
                                <div style="margin-bottom:10px;padding:10px;border-left:3px solid red;">
                                    <p><strong>类别:</strong> ${p.category} ${p.subcategory || ''}</p>
                                    <p><strong>描述:</strong> ${p.pattern_text}</p>
                                    <p><strong>严重程度:</strong> ${p.severity}/5</p>
                                    ${p.matched_text ? `<p><strong>匹配文本:</strong> "${p.matched_text}"</p>` : ''}
                                </div>
                            `;
                        });
                    } else {
                        patterns = '<p>未检测到PUA话术</p>';
                    }
                    
                    resultDiv.innerHTML = `
                        <h3>PUA检测结果</h3>
                        <p>检测到 ${result.detected_count} 个PUA话术模式</p>
                        ${patterns}
                    `;
                } else {
                    resultDiv.innerHTML = `
                        <h3>意图分析结果</h3>
                        <p><strong>主要意图:</strong> ${result.primary_intent}</p>
                        <p><strong>次要意图:</strong> ${result.secondary_intent}</p>
                        <p><strong>实体:</strong> ${result.entities.join(', ') || '无'}</p>
                        <p><strong>置信度:</strong> ${result.confidence}</p>
                    `;
                }
                
                resultDiv.style.display = 'block';
            } catch(error) {
                alert('分析失败: ' + error);
            }
        }
        
        async function summarize() {
            const text = document.getElementById('summarize-text').value;
            
            if(!text) {
                alert('请输入文本');
                return;
            }
            
            try {
                const response = await fetch('/summarize', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        text: text
                    })
                });
                
                const result = await response.json();
                const resultDiv = document.getElementById('summarize-result');
                
                resultDiv.innerHTML = `
                    <h3>摘要结果</h3>
                    <p>${result.summary}</p>
                `;
                
                resultDiv.style.display = 'block';
            } catch(error) {
                alert('摘要生成失败: ' + error);
            }
        }
        
        function addOption() {
            const options = document.getElementById('options');
            const count = options.children.length + 1;
            
            const input = document.createElement('input');
            input.type = 'text';
            input.id = 'option' + count;
            input.placeholder = '方案' + count;
            
            options.appendChild(input);
        }
        
        async function analyzeDecision() {
            const scenario = document.getElementById('scenario').value;
            const optionInputs = document.getElementById('options').children;
            const options = [];
            
            for(let i = 0; i < optionInputs.length; i++) {
                if(optionInputs[i].value.trim()) {
                    options.push(optionInputs[i].value.trim());
                }
            }
            
            if(!scenario) {
                alert('请描述决策场景');
                return;
            }
            
            if(options.length < 1) {
                alert('请至少添加一个方案');
                return;
            }
            
            try {
                const response = await fetch('/analyze_decision', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        scenario: scenario,
                        options: options
                    })
                });
                
                const results = await response.json();
                const resultDiv = document.getElementById('decision-result');
                
                let html = '<h3>方案分析结果</h3>';
                
                results.forEach((result, index) => {
                    let pros = '';
                    result.pros.forEach(pro => {
                        pros += `<li>${pro.point} (${pro.impact})</li>`;
                    });
                    
                    let cons = '';
                    result.cons.forEach(con => {
                        cons += `<li>${con.point} (${con.impact})</li>`;
                    });
                    
                    html += `
                        <div style="margin-bottom:15px;padding:10px;border:1px solid #ddd;">
                            <h4>${index + 1}. ${result.option} ${index === 0 ? '(推荐)' : ''}</h4>
                            <p><strong>评分:</strong> ${result.overall_score}</p>
                            <div style="display:flex;">
                                <div style="flex:1;">
                                    <h5>优势:</h5>
                                    <ul>${pros}</ul>
                                </div>
                                <div style="flex:1;">
                                    <h5>劣势:</h5>
                                    <ul>${cons}</ul>
                                </div>
                            </div>
                        </div>
                    `;
                });
                
                resultDiv.innerHTML = html;
                resultDiv.style.display = 'block';
            } catch(error) {
                alert('分析失败: ' + error);
            }
        }
    </script>
</body>
</html>
    '''

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    text = data.get('text', '')
    analysis_type = data.get('analysis_type', 'tone_sentiment')
    
    if not text:
        return jsonify({"error": "请输入文本"}), 400
    
    if analysis_type == 'tone_sentiment':
        result = nlp.analyze_sentiment(text)
    elif analysis_type == 'pua_detection':
        result = nlp.detect_pua_patterns(text)
    elif analysis_type == 'intent_extraction':
        result = nlp.extract_intent(text)
    else:
        return jsonify({"error": "不支持的分析类型"}), 400
    
    return jsonify(result)

@app.route('/summarize', methods=['POST'])
def summarize():
    data = request.json
    text = data.get('text', '')
    
    if not text:
        return jsonify({"error": "请输入文本"}), 400
    
    summary = nlp.summarize_text(text)
    return jsonify({"summary": summary})

@app.route('/analyze_decision', methods=['POST'])
def analyze_decision():
    data = request.json
    scenario = data.get('scenario', '')
    options = data.get('options', [])
    
    if not scenario or not options:
        return jsonify({"error": "请输入决策场景和选项"}), 400
    
    result = nlp.analyze_pros_cons(scenario, options)
    return jsonify(result)

if __name__ == '__main__':
    import os
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 8080))
    app.run(host=host, port=port, debug=False)
