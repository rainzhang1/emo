from app_init import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# 用户模型
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True)
    email = db.Column(db.String(120), unique=True, index=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='user')  # 'user' or 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# PUA话术模式表
class PUAPattern(db.Model):
    __tablename__ = 'pua_patterns'
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)
    subcategory = db.Column(db.String(50))
    pattern_text = db.Column(db.Text, nullable=False)
    detection_keywords = db.Column(db.JSON)  # 存储关键词数组
    severity = db.Column(db.Integer)  # 1-5
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联到应对模板
    response_templates = db.relationship('ResponseTemplate', backref='pattern', lazy='dynamic')

# 应对模板表
class ResponseTemplate(db.Model):
    __tablename__ = 'response_templates'
    id = db.Column(db.Integer, primary_key=True)
    pattern_id = db.Column(db.Integer, db.ForeignKey('pua_patterns.id'))
    context = db.Column(db.String(50), nullable=False)
    template_text = db.Column(db.Text, nullable=False)
    tone = db.Column(db.String(30))
    effectiveness_rating = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)