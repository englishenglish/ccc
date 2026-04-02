import json
import io
import os

import pandas as pd
from datetime import datetime
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from sqlalchemy import create_engine, text

# 引入你的 Agent 和配置
from .ai_agent.base_agent import TextToSQLAgent
from .ai_agent.config.settings import get_settings
from .decorators import superuser_required

# 全局初始化
agent = TextToSQLAgent()
settings = get_settings()
engine = create_engine(settings.database_url)

@superuser_required
def chat_interface_view(request):
    # 直接硬编码传 'agent_chat'，完美触发前端的高亮逻辑
    context = {'current_url': 'agent_chat'}
    return render(request, 'chat/agent.html', context)


@csrf_exempt
def sync_chat_history(request):
    """同步聊天记录到服务器本地 JSON 文件"""

    # 1. 获取当前用户名
    username = request.user.username if request.user.is_authenticated else 'anonymous'

    # 💡 核心修复：直接使用当前文件 (views_chat.py) 的位置来推算 data 目录的绝对路径
    # views_chat.py 在 MMS 目录下，ai_agent 也在 MMS 目录下
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(current_dir, 'ai_agent', 'data')

    # 确保 data 目录存在
    os.makedirs(data_dir, exist_ok=True)

    # 拼接出最终的 json 文件路径
    file_path = os.path.join(data_dir, f'chat_history_{username}.json')

    if request.method == 'GET':
        # 读取服务器本地文件并返回给前端
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                try:
                    data = json.load(f)
                    return JsonResponse({'status': 'ok', 'data': data})
                except json.JSONDecodeError:
                    pass
        return JsonResponse({'status': 'ok', 'data': None})

    elif request.method == 'POST':
        # 接收前端的数据并覆盖保存到服务器本地文件
        try:
            body = json.loads(request.body)
            sessions_data = body.get('sessions', [])
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(sessions_data, f, ensure_ascii=False, indent=2)
            return JsonResponse({'status': 'ok'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
def chat_endpoint(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Method not allowed"}, status=405)

    try:
        body = json.loads(request.body)
        query = body.get("query")  # 前端现在发的是 query 字段

        if not query:
            return JsonResponse({"error": "Message cannot be empty"}, status=400)

        # 运行 Agent
        result = agent.run(query)

        # 结构化返回
        json_data = None
        if result.get("df") is not None and not result["df"].empty:
            json_data = result["df"].to_dict(orient="records")

        return JsonResponse({
            "text": result.get("text", "未返回文本"),
            "sql": result.get("sql"),
            "data": json_data
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def export_excel(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Method not allowed"}, status=405)

    try:
        body = json.loads(request.body)
        sql = body.get("sql")

        if not sql:
            return JsonResponse({"error": "Missing SQL query"}, status=400)

        # 安全校验
        if not sql.strip().upper().startswith("SELECT"):
            return JsonResponse({"error": "Only SELECT queries are allowed for export."}, status=400)

        # 使用 SQLAlchemy 读取 MySQL 数据
        with engine.connect() as conn:
            df = pd.read_sql_query(text(sql), conn)

        if df.empty:
            return JsonResponse({"error": "Query returned no results to export."}, status=400)

        # 转换为 Excel 二进制流
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Data')

        output.seek(0)
        filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        # 返回文件流
        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename={filename}'
        return response

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)