"""
内网穿透启动脚本
使用ngrok将本地服务暴露到公网

使用前需要：
1. 访问 https://dashboard.ngrok.com/signup 注册ngrok账号
2. 在 https://dashboard.ngrok.com/get-started/your-authtoken 获取authtoken
3. 将authtoken填入下方的NGROK_AUTH_TOKEN变量
"""

import os
import sys
import time
import threading
import subprocess

NGROK_AUTH_TOKEN = ""  # 在这里填入你的ngrok authtoken

def start_flask():
    os.chdir(r'd:\javalearning\SeaCheckDemo')
    venv_python = r'd:\javalearning\SeaCheckDemo\venv\Scripts\python.exe'
    subprocess.run([venv_python, 'app.py'])

def start_ngrok():
    from pyngrok import ngrok
    
    if NGROK_AUTH_TOKEN:
        ngrok.set_auth_token(NGROK_AUTH_TOKEN)
    
    public_url = ngrok.connect(5000)
    print("\n" + "=" * 60)
    print("🚀 内网穿透已启动！")
    print("=" * 60)
    print(f"📍 公网访问地址: {public_url}")
    print("=" * 60)
    print("\n提示: 按 Ctrl+C 停止服务\n")
    
    ngrok_process = ngrok.get_ngrok_process()
    try:
        ngrok_process.proc.wait()
    except KeyboardInterrupt:
        print("\n正在停止服务...")
        ngrok.disconnect(public_url)
        ngrok.kill()

if __name__ == '__main__':
    if not NGROK_AUTH_TOKEN:
        print("=" * 60)
        print("⚠️  请先配置ngrok authtoken!")
        print("=" * 60)
        print("1. 访问 https://dashboard.ngrok.com/signup 注册账号")
        print("2. 获取 authtoken: https://dashboard.ngrok.com/get-started/your-authtoken")
        print("3. 将authtoken填入本脚本的 NGROK_AUTH_TOKEN 变量")
        print("=" * 60)
        print("\n或者使用cpolar（国内推荐）:")
        print("1. 访问 https://www.cpolar.com/download 下载安装")
        print("2. 运行命令: cpolar http 5000")
        print("=" * 60)
        sys.exit(1)
    
    flask_thread = threading.Thread(target=start_flask, daemon=True)
    flask_thread.start()
    
    time.sleep(3)
    
    start_ngrok()
