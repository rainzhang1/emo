from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS

db = SQLAlchemy()
jwt = JWTManager()

def create_app(config_name='default'):
    app = Flask(__name__)
    
    # 配置
    if config_name == 'development':
        app.config['DEBUG'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dev-app.db'
    else:
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
    
    app.config['SECRET_KEY'] = 'hard-to-guess-string'
    app.config['JWT_SECRET_KEY'] = 'jwt-secret-key'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)
    
    # 注册蓝图
    from api_routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    from auth_routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    return app