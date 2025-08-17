import os
import boto3
from botocore.exceptions import ClientError

def configure_aws_credentials():
    """
    配置AWS凭证，可以从环境变量或配置文件中读取
    """
    # 检查环境变量
    if not (os.environ.get('AWS_ACCESS_KEY_ID') and os.environ.get('AWS_SECRET_ACCESS_KEY')):
        print("警告: 未找到AWS凭证环境变量，尝试使用默认配置文件")
    
    # 测试AWS连接
    try:
        sts = boto3.client('sts')
        sts.get_caller_identity()
        print("AWS凭证验证成功")
        return True
    except ClientError as e:
        print(f"AWS凭证验证失败: {e}")
        return False

def get_aws_services_status():
    """
    检查所需AWS服务的可用性
    """
    services = {
        'comprehend': False,
        'bedrock': False,
        'sagemaker': False
    }
    
    try:
        # 检查Comprehend
        comprehend = boto3.client('comprehend')
        comprehend.list_entity_recognizers(MaxResults=1)
        services['comprehend'] = True
        print("Amazon Comprehend 服务可用")
    except Exception as e:
        print(f"Amazon Comprehend 服务不可用: {e}")
    
    try:
        # 检查Bedrock
        bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        services['bedrock'] = True
        print("Amazon Bedrock 服务可用")
    except Exception as e:
        print(f"Amazon Bedrock 服务不可用: {e}")
    
    try:
        # 检查SageMaker
        sagemaker = boto3.client('sagemaker')
        sagemaker.list_endpoints(MaxResults=1)
        services['sagemaker'] = True
        print("Amazon SageMaker 服务可用")
    except Exception as e:
        print(f"Amazon SageMaker 服务不可用: {e}")
    
    return services