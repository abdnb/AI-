from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

app = Flask(__name__)
CORS(app)

# API配置
API_TYPE = os.getenv('API_TYPE', 'dashscope')
API_KEY = os.getenv('API_KEY', '')

# 金融助手的系统提示词
SYSTEM_PROMPT = """你是中国工商银行的AI金融助手，专门为大学生和年轻用户提供金融咨询服务。

你的职责：
1. 解答金融知识问题（理财、储蓄、信用卡、贷款等）
2. 提供适合大学生的理财建议
3. 帮助用户进行简单的风险评估
4. 推广金融知识，帮助用户建立正确的理财观念

回答要求：
- 语言亲切友好，适合年轻人
- 内容专业准确，基于金融常识
- 适当提及工商银行的优质服务
- 每次回答控制在200字以内，简洁明了
"""

def call_dashscope_api(message, history=[]):
    """调用通义千问API"""
    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": message})
    
    data = {
        "model": "qwen-plus",
        "messages": messages,
        "temperature": 0.7
    }
    
    response = requests.post(url, headers=headers, json=data)
    result = response.json()
    
    if 'choices' in result:
        return result['choices'][0]['message']['content']
    else:
        return f"API调用失败: {result.get('message', '未知错误')}"

def call_zhipu_api(message, history=[]):
    """调用智谱AI API"""
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": message})
    
    data = {
        "model": "glm-4-flash",
        "messages": messages,
        "temperature": 0.7
    }
    
    response = requests.post(url, headers=headers, json=data)
    result = response.json()
    
    if 'choices' in result:
        return result['choices'][0]['message']['content']
    else:
        return f"API调用失败: {result.get('error', {}).get('message', '未知错误')}"

def call_deepseek_api(message, history=[]):
    """调用DeepSeek API"""
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": message})
    
    data = {
        "model": "deepseek-chat",
        "messages": messages,
        "temperature": 0.7
    }
    
    response = requests.post(url, headers=headers, json=data)
    result = response.json()
    
    if 'choices' in result:
        return result['choices'][0]['message']['content']
    else:
        return f"API调用失败: {result.get('error', {}).get('message', '未知错误')}"

@app.route('/')
def index():
    """主页"""
    return send_from_directory('static', 'index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """聊天接口"""
    try:
        data = request.json
        message = data.get('message', '')
        history = data.get('history', [])
        
        if not message:
            return jsonify({'error': '消息不能为空'}), 400
        
        if not API_KEY:
            return jsonify({'error': '请先配置API密钥！请查看README.md'}), 500
        
        # 根据API类型调用不同的接口
        if API_TYPE == 'dashscope':
            reply = call_dashscope_api(message, history)
        elif API_TYPE == 'zhipu':
            reply = call_zhipu_api(message, history)
        elif API_TYPE == 'deepseek':
            reply = call_deepseek_api(message, history)
        else:
            reply = "不支持的API类型"
        
        return jsonify({'reply': reply})
    
    except Exception as e:
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

@app.route('/api/quick-questions', methods=['GET'])
def quick_questions():
    """快捷问题列表"""
    questions = [
        "大学生如何开始理财？",
        "信用卡使用有什么注意事项？",
        "如何评估自己的风险承受能力？",
        "月入3000元怎么规划储蓄？",
        "什么是复利？如何利用复利理财？",
        "如何避免金融诈骗？"
    ]
    return jsonify({'questions': questions})

if __name__ == '__main__':
    print("=" * 50)
    print("🏦 工行杯AI金融助手启动中...")
    print("=" * 50)
    if not API_KEY:
        print("⚠️  警告：未检测到API密钥！")
        print("📝 请按照README.md的说明配置.env文件")
    else:
        print(f"✅ API配置成功：{API_TYPE}")
    print("🌐 访问地址：http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)

