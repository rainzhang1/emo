from app_init import create_app, db
from aws_config import configure_aws_credentials, get_aws_services_status
import os

# 配置AWS凭证（如果有）
aws_configured = configure_aws_credentials()

# 创建应用实例
app = create_app('development')

# 初始化数据库
with app.app_context():
    db.create_all()
    print("数据库表已创建")

# 检查AWS服务状态
if aws_configured:
    with app.app_context():
        aws_services = get_aws_services_status()
        print(f"AWS服务状态: {aws_services}")

if __name__ == '__main__':
    # 设置主机和端口
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    
    # 启动应用
    app.run(host=host, port=port, debug=True)