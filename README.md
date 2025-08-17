# AI 反向 PUA 工作沟通与决策参谋

## 项目结构
```
.
├── app_init.py          # Flask应用初始化
├── models.py            # 数据库模型定义
├── auth_routes.py       # 认证相关路由
├── api_routes.py        # API路由
├── nlp_models.py        # NLP模型和文本分析功能
├── aws_config.py        # AWS服务配置
├── run.py               # 应用启动入口
├── config.py            # 配置文件
└── requirements.txt     # 项目依赖
```

## 安装与运行
1. 安装依赖
```
pip install -r requirements.txt
```

2. 配置AWS凭证（可选，用于高级NLP功能）
```
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

3. 运行应用
```
python run.py
```

## API 端点
- 认证
  - POST /auth/register - 注册新用户
  - POST /auth/login - 用户登录

- 沟通分析
  - POST /api/communication/analyze - 分析沟通文本
    - 支持的分析类型: tone_sentiment, pua_detection, intent_extraction

- 文档摘要
  - POST /api/summarize/text - 生成文本摘要

- 决策支持
  - POST /api/decision/analyze_pros_cons - 分析方案利弊

- PUA词典
  - GET /api/pua_dictionary/entries - 获取PUA词典条目

- 管理功能 (仅管理员)
  - GET/POST /api/admin/pua_patterns - 管理PUA模式库

## NLP功能
- 情感分析: 使用Hugging Face Transformers库的预训练模型
- 意图识别: 使用零样本分类方法识别文本意图
- PUA检测: 结合关键词匹配和NLP模型识别操纵性语言
- 文本摘要: 使用AWS Bedrock (Claude模型) 或提取式摘要方法

## AWS集成
- Amazon Comprehend: 实体识别
- Amazon Bedrock: 高级文本摘要
- 可扩展: 支持添加更多AWS AI服务