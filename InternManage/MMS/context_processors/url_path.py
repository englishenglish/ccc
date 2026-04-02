def add_current_url(request):
    return {
        'current_url': request.path,  # 或者使用 request.build_absolute_uri() 获取完整URL
    }
