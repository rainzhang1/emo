from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import User, PUAPattern, ResponseTemplate
from app_init import db
from auth_routes import admin_required
from nlp_models import NLPModels
import re

api_bp = Blueprint('api', __name__)
nlp = NLPModels()  # 初始化NLP模型

# 沟通文本分析端点
@api_bp.route('/communication/analyze', methods=['POST'])
@jwt_required()
def analyze_communication():
    data = request.get_json()
    text_to_analyze = data.get('text_to_analyze', '')
    analysis_type = data.get('analysis_type', 'tone_sentiment')
    
    if not text_to_analyze:
        return jsonify(error="No text provided for analysis"), 400
    
    # 根据分析类型处理
    if analysis_type == 'tone_sentiment':
        # 使用通义千问进行情感分析
        result = nlp.analyze_sentiment(text_to_analyze)
    
    elif analysis_type == 'pua_detection':
        # 查询PUA模式数据库并使用通义千问检测
        patterns = PUAPattern.query.all()
        result = nlp.detect_pua_patterns(text_to_analyze, patterns)
        
        # 为检测到的模式添加应对建议
        for pattern_result in result["patterns"]:
            if "pattern_id" in pattern_result:
                templates = ResponseTemplate.query.filter_by(pattern_id=pattern_result["pattern_id"]).all()
                pattern_result["response_suggestions"] = [
                    {
                        'template_text': template.template_text,
                        'tone': template.tone,
                        'context': template.context
                    } for template in templates
                ]
            else:
                # 对于AI检测的模式，提供通用建议
                pattern_result["response_suggestions"] = [
                    {
                        'template_text': f"我注意到这段沟通中可能存在'{pattern_result['category']}'模式，建议保持警惕并明确表达自己的边界。",
                        'tone': 'assertive',
                        'context': 'general'
                    }
                ]
    
    elif analysis_type == 'intent_extraction':
        # 使用通义千问提取意图
        result = nlp.extract_intent(text_to_analyze)
    
    else:
        return jsonify(error="Unsupported analysis type"), 400
    
    return jsonify(
        text_analyzed=text_to_analyze[:100] + "..." if len(text_to_analyze) > 100 else text_to_analyze,
        analysis_type=analysis_type,
        result=result
    )

# 邮件/文档摘要端点
@api_bp.route('/summarize/text', methods=['POST'])
@jwt_required()
def summarize_text():
    data = request.get_json()
    long_text = data.get('long_text', '')
    
    if not long_text:
        return jsonify(error="No text provided for summarization"), 400
    
    # 使用通义千问生成摘要
    summary = nlp.summarize_text(long_text)
    
    return jsonify(
        original_length=len(long_text),
        summary_length=len(summary),
        summary=summary
    )

# 决策支持 - 方案利弊分析端点
@api_bp.route('/decision/analyze_pros_cons', methods=['POST'])
@jwt_required()
def analyze_pros_cons():
    data = request.get_json()
    scenario = data.get('scenario_description', '')
    options = data.get('options_list', [])
    
    if not scenario or not options:
        return jsonify(error="Scenario description and options list are required"), 400
    
    # 使用通义千问分析方案利弊
    analysis_results = nlp.analyze_pros_cons(scenario, options)
    
    return jsonify(
        scenario=scenario,
        options_analyzed=len(options),
        analysis=analysis_results,
        recommendation=analysis_results[0]['option'] if analysis_results else None
    )

# PUA词典API端点
@api_bp.route('/pua_dictionary/entries', methods=['GET'])
@jwt_required()
def get_pua_dictionary():
    patterns = PUAPattern.query.all()
    return jsonify([{
        'id': p.id,
        'category': p.category,
        'subcategory': p.subcategory,
        'pattern_text': p.pattern_text,
        'detection_keywords': p.detection_keywords,
        'severity': p.severity
    } for p in patterns])

# 管理PUA词典的端点 - 仅管理员可访问
@api_bp.route('/admin/pua_patterns', methods=['GET', 'POST'])
@admin_required
def manage_pua_patterns():
    if request.method == 'GET':
        patterns = PUAPattern.query.all()
        return jsonify([{
            'id': p.id,
            'category': p.category,
            'subcategory': p.subcategory,
            'pattern_text': p.pattern_text,
            'detection_keywords': p.detection_keywords,
            'severity': p.severity
        } for p in patterns])
    
    elif request.method == 'POST':
        data = request.get_json()
        
        new_pattern = PUAPattern(
            category=data.get('category'),
            subcategory=data.get('subcategory'),
            pattern_text=data.get('pattern_text'),
            detection_keywords=data.get('detection_keywords'),
            severity=data.get('severity')
        )
        
        db.session.add(new_pattern)
        db.session.commit()
        
        return jsonify(message="Pattern added successfully", id=new_pattern.id), 201