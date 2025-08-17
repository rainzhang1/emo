import dashscope
from dashscope import Generation
import json
import re
import functools
import os
from cachetools import TTLCache

# 创建缓存，减少API调用
sentiment_cache = TTLCache(maxsize=1000, ttl=3600)  # 1小时过期
pua_detection_cache = TTLCache(maxsize=1000, ttl=3600)
intent_cache = TTLCache(maxsize=1000, ttl=3600)
summary_cache = TTLCache(maxsize=500, ttl=3600)

class NLPModels:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NLPModels, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """初始化通义千问API"""
        # 从环境变量读取 API 密钥，避免硬编码泄露
        api_key = os.getenv("DASHSCOPE_API_KEY") or os.getenv("DASHSCOPE_KEY") or os.getenv("DASHSCOPE_TOKEN")
        if not api_key:
            print("警告: 未设置通义千问API密钥环境变量 DASHSCOPE_API_KEY，某些功能将返回默认结果")
        else:
            dashscope.api_key = api_key
            print("通义千问API初始化完成")
    
    def analyze_sentiment(self, text):
        """使用通义千问分析文本情感"""
        # 检查缓存
        text_hash = hash(text)
        if text_hash in sentiment_cache:
            return sentiment_cache[text_hash]
        
        prompt = f"""请分析以下文本的语气和情感，返回JSON格式结果，包含以下字段：
        1. tone: 语气，可选值为 [professional, urgent, polite, assertive]
        2. sentiment: 情感，可选值为 [positive, negative, neutral]
        3. confidence: 置信度，0-1之间的浮点数
        4. emotions: 包含urgency(紧急度)、formality(正式度)、friendliness(友好度)的对象，每项为0-1之间的浮点数

        文本: {text}

        仅返回JSON，不要有其他文字。
        """
        
        try:
            response = Generation.call(
                model='qwen-max',
                prompt=prompt,
                result_format='message',
                temperature=0.1,
                max_tokens=500
            )
            
            result_text = response.output.choices[0].message.content
            # 提取JSON部分
            json_match = re.search(r'```json\n(.*?)\n```', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group(1))
            else:
                result = json.loads(result_text)
            
            # 存入缓存
            sentiment_cache[text_hash] = result
            return result
        except Exception as e:
            print(f"通义千问情感分析出错: {e}")
            # 返回默认结果
            return {
                "tone": "professional",
                "sentiment": "neutral",
                "confidence": 0.7,
                "emotions": {
                    "urgency": 0.3,
                    "formality": 0.5,
                    "friendliness": 0.5
                }
            }
    
    def detect_pua_patterns(self, text, patterns_db=None):
        """使用通义千问检测PUA话术模式"""
        # 检查缓存
        text_hash = hash(text)
        if text_hash in pua_detection_cache:
            return pua_detection_cache[text_hash]
        
        # 首先进行关键词匹配
        keyword_results = []
        if patterns_db:
            for pattern in patterns_db:
                if pattern.detection_keywords:
                    for keyword in pattern.detection_keywords:
                        if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
                            keyword_results.append({
                                "pattern_id": pattern.id,
                                "category": pattern.category,
                                "subcategory": pattern.subcategory,
                                "pattern_text": pattern.pattern_text,
                                "severity": pattern.severity,
                                "matched_keyword": keyword,
                                "detection_method": "keyword_match",
                                "confidence": 0.9
                            })
                            break
        
        # 使用通义千问进行深度分析
        prompt = f"""请分析以下文本中是否存在PUA(Pick-Up Artist)话术或职场操控语言。
        识别以下类型的模式:
        1. 情感操控/guilt_tripping
        2. 否认现实/gaslighting
        3. 贬低打压/negging
        4. 虚假承诺/false_promises
        5. 责任转嫁/blame_shifting
        6. 制造紧迫感/urgency_creation

        对于每种检测到的模式，返回:
        - category: 类别名称(英文)
        - subcategory: 子类别(中文)
        - pattern_text: 检测到的具体模式描述
        - severity: 严重程度(1-5)
        - matched_text: 文本中匹配到的片段
        - confidence: 置信度(0-1)

        以JSON数组格式返回结果。如果没有检测到任何模式，返回空数组。

        文本: {text}

        仅返回JSON，不要有其他文字。
        """
        
        try:
            response = Generation.call(
                model='qwen-max',
                prompt=prompt,
                result_format='message',
                temperature=0.1,
                max_tokens=1000
            )
            
            result_text = response.output.choices[0].message.content
            # 提取JSON部分
            json_match = re.search(r'```json\n(.*?)\n```', result_text, re.DOTALL)
            if json_match:
                ai_results = json.loads(json_match.group(1))
            else:
                ai_results = json.loads(result_text)
            
            # 合并结果
            all_patterns = keyword_results + ai_results
            result = {
                "detected_count": len(all_patterns),
                "patterns": all_patterns
            }
            
            # 存入缓存
            pua_detection_cache[text_hash] = result
            return result
        except Exception as e:
            print(f"通义千问PUA检测出错: {e}")
            return {
                "detected_count": len(keyword_results),
                "patterns": keyword_results
            }
    
    def extract_intent(self, text):
        """使用通义千问提取文本意图"""
        # 检查缓存
        text_hash = hash(text)
        if text_hash in intent_cache:
            return intent_cache[text_hash]
        
        prompt = f"""请分析以下文本的主要意图和次要意图，并提取关键实体。
        返回JSON格式结果，包含以下字段：
        1. primary_intent: 主要意图，可选值为 [请求信息, 提供信息, 设定截止日期, 分配任务, 表达关切, 提供帮助, 做出决定, 请求批准]
        2. secondary_intent: 次要意图，同上
        3. entities: 提取的关键实体数组，如人名、日期、项目名等
        4. confidence: 置信度，0-1之间的浮点数

        文本: {text}

        仅返回JSON，不要有其他文字。
        """
        
        try:
            response = Generation.call(
                model='qwen-max',
                prompt=prompt,
                result_format='message',
                temperature=0.1,
                max_tokens=500
            )
            
            result_text = response.output.choices[0].message.content
            # 提取JSON部分
            json_match = re.search(r'```json\n(.*?)\n```', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group(1))
            else:
                result = json.loads(result_text)
            
            # 存入缓存
            intent_cache[text_hash] = result
            return result
        except Exception as e:
            print(f"通义千问意图提取出错: {e}")
            return {
                "primary_intent": "提供信息",
                "secondary_intent": "请求信息",
                "entities": [],
                "confidence": 0.5
            }
    
    def summarize_text(self, text, max_length=150):
        """使用通义千问生成文本摘要"""
        # 检查缓存
        text_hash = hash(text)
        if text_hash in summary_cache:
            return summary_cache[text_hash]
        
        prompt = f"""请为以下文本生成一个简洁的摘要，不超过150字：

        {text}

        仅返回摘要内容，不要有其他文字。
        """
        
        try:
            response = Generation.call(
                model='qwen-max',
                prompt=prompt,
                result_format='message',
                temperature=0.3,
                max_tokens=300
            )
            
            summary = response.output.choices[0].message.content
            
            # 存入缓存
            summary_cache[text_hash] = summary
            return summary
        except Exception as e:
            print(f"通义千问生成摘要出错: {e}")
            # 简单的提取式摘要作为备选
            sentences = re.split(r'(?<=[.!?])\s+', text)
            if len(sentences) <= 2:
                return text[:max_length] + "..." if len(text) > max_length else text
            return sentences[0] + " ... " + sentences[-1]
    
    def analyze_pros_cons(self, scenario, options):
        """使用通义千问分析方案利弊"""
        options_str = "\n".join([f"{i+1}. {option}" for i, option in enumerate(options)])
        
        prompt = f"""请分析以下决策场景中各个选项的利弊:

        场景描述: {scenario}
        
        选项列表:
        {options_str}
        
        对每个选项分析其优势(pros)和劣势(cons)，并给出总体评分(0-1之间)。
        返回JSON格式，每个选项包含:
        1. option: 选项内容
        2. pros: 优势点数组，每项包含point(优势描述)和impact(high/medium/low)
        3. cons: 劣势点数组，每项包含point(劣势描述)和impact(high/medium/low)
        4. overall_score: 总体评分(0-1)
        
        仅返回JSON数组，不要有其他文字。
        """
        
        try:
            response = Generation.call(
                model='qwen-max',
                prompt=prompt,
                result_format='message',
                temperature=0.3,
                max_tokens=2000
            )
            
            result_text = response.output.choices[0].message.content
            # 提取JSON部分
            json_match = re.search(r'```json\n(.*?)\n```', result_text, re.DOTALL)
            if json_match:
                analysis_results = json.loads(json_match.group(1))
            else:
                analysis_results = json.loads(result_text)
            
            # 排序结果
            analysis_results.sort(key=lambda x: x['overall_score'], reverse=True)
            return analysis_results
        except Exception as e:
            print(f"通义千问分析利弊出错: {e}")
            # 返回模拟数据
            analysis_results = []
            for i, option in enumerate(options):
                analysis = {
                    'option': option,
                    'pros': [
                        {'point': f"优势点1关于{option}", 'impact': 'high'},
                        {'point': f"优势点2关于{option}", 'impact': 'medium'}
                    ],
                    'cons': [
                        {'point': f"劣势点1关于{option}", 'impact': 'medium'},
                        {'point': f"劣势点2关于{option}", 'impact': 'low'}
                    ],
                    'overall_score': round(0.5 + 0.5 * i / len(options), 2)
                }
                analysis_results.append(analysis)
            
            # 排序结果
            analysis_results.sort(key=lambda x: x['overall_score'], reverse=True)
            return analysis_results