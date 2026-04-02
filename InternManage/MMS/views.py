from django.contrib.auth.hashers import check_password
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, reverse, get_object_or_404
from django.http import HttpResponse
from .forms import UserLoginForm, UserCreateForm
from django.contrib.auth import authenticate, login, logout, get_user_model
from .models import User, Area, DepartmentGroup
from .decorators import superuser_required
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.db import connection

# Create your views here.

def index(request):
    # user_id = request.user.id
    # user = User.object.get(id=user_id)
    # areas = user.extension_area.all()
    # groups = user.extension_department.all()
    # use_areas = [area.area_title for area in areas]
    # use_groups = [group.group_title for group in groups]
    # all_areas = [area.area_title for area in Area.objects.all()]
    # all_groups = [group.group_title for group in DepartmentGroup.objects.all()]
    # print("user", use_areas)
    # print("user", use_groups)
    # print("all_areas", all_areas)
    # print("all_groups", all_groups)
    return render(request, "index.html")


@superuser_required
def test_user(request):
    username_number = "yuyin"
    username = "yuyin"
    password = "yuyindanliu2@"
    user = User.object.create_superuser(username_number=username_number, username=username, password=password)
    # # username_number = "xinxu19"
    user.origin_password = password
    user.set_password(password)
    user.save()
    # user = authenticate(username=username_number, password="123456")
    # if user:
    #     print("success", username_number, user.username)
    # else:
    #     print("failed")
    # user = User.object.filter(username="xinxu19").first()
    # areas = Area.objects.all()
    # groups = DepartmentGroup.objects.all()
    #
    # for area in areas:
    #     user.areas

    return HttpResponse("create user successs")


def my_login(request):
    # 用户登录
    if request.method == "GET":
        return render(request, "./user/login.html")
    else:
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username_number = form.cleaned_data.get("username_number")
            password = form.cleaned_data.get("password")
            remember = form.cleaned_data.get("remember")
            print("username_number:", username_number)
            print("password:", password)

            # 调用authenticate验证用户
            user = authenticate(request=request, username=username_number, password=password)
            print("认证结果user:", user)

            if user:  # 认证成功
                if user.is_active:
                    login(request, user)
                    # 设置session有效期
                    if remember:
                        request.session.set_expiry(None)  # 使用默认有效期（2周）
                    else:
                        request.session.set_expiry(0)  # 浏览器关闭即失效
                    return redirect('/')
                else:
                    # 用户存在但未激活
                    return HttpResponse("用户已被禁用，请联系管理员激活")
            else:
                # 认证失败（用户名/密码错误）
                return HttpResponse("用户名或密码错误")
        else:
            # 表单验证失败，返回登录页并携带错误信息
            print("表单错误:", form.errors)
            return render(request, "./user/login.html", {"form": form, "errors": form.errors})


def my_logout(request):
    # 用户退出
    logout(request)
    # 获取要清除的缓存键，这里假设缓存键是user
    user = request.user
    cache_key = f'user_data_{user}'
    # 删除缓存项
    cache.delete(cache_key)
    print(f"删除{user}缓存")
    return redirect("MMS:login")


# 导师列表
@superuser_required
def mentor_list(request):
    # 导师列表页面
    user_list = User.object.all()  # 所有的用户列表
    name_query = request.GET.get('name', "")
    active_query = request.GET.get('active', "")
    actives = ((0, "未激活"), (1, "激活"))

    if name_query:
        user_list = user_list.filter(username__icontains=name_query)
        # print(name_query, user_list, "search")
    if active_query:
        user_list = user_list.filter(is_active=active_query)

    user_list = user_list.order_by("-create_time")
    paginator = Paginator(user_list, 10)  # 每页显示10个用户
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        "name_query": name_query,
        "active_query": active_query,
        "actives": actives,
        'user_list': page_obj
    }

    return render(request, "mentor/Mentor_Management.html", context=context)


# 导师用户添加
@superuser_required
def mentor_add(request):
    if request.method == "GET":
        form = UserCreateForm()
        return render(request, "user/add_user.html", {"form": form})
    else:
        form = UserCreateForm(request.POST)
        if form.is_valid():
            # 处理表单数据
            # 获取所有的地区和组数据
            selected_aras_choices = form.cleaned_data['aras_choices']
            selected_groups_choices = form.cleaned_data['groups_choices']
            # 重定向或返回成功响应
            username = form.cleaned_data['username']
            username_number = form.cleaned_data['username_number']
            password = form.cleaned_data['password']
            is_active = form.cleaned_data['is_active']
            email_notice = form.cleaned_data['email_notice']
            user = User.object.create_user(username_number=username_number, username=username, password=password,
                                           is_active=is_active,email_notice = email_notice)
            user.origin_password = password
            user.set_password(password)
            user.save()
            # 进行多对多的数据插入
            insert_areas = Area.objects.filter(id__in=selected_aras_choices)
            insert_groups = DepartmentGroup.objects.filter(id__in=selected_groups_choices)
            user.extension_area.add(*insert_areas)
            user.extension_department.add(*insert_groups)
            return redirect("MMS:mentor_list")
        else:
            print(form.errors)
            return HttpResponse("failed")


# 导师用户编辑
@superuser_required
def mentor_edit(request, pk):
    page_number = request.GET.get('page', "")  # 进入编辑前，加入了page参数，用户返回编辑后指定的页面

    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserCreateForm(request.POST, instance=user)
        if form.is_valid():
            # 处理表单数据
            # 获取所有的地区和组数据
            print(form)
            selected_aras_choices = form.cleaned_data['aras_choices']
            selected_groups_choices = form.cleaned_data['groups_choices']
            username = form.cleaned_data['username']
            username_number = form.cleaned_data['username_number']
            password = form.cleaned_data['password']
            is_active = form.cleaned_data['is_active']
            email_notice = form.cleaned_data['email_notice']
            # pk 获取用户
            user = User.object.filter(id=pk).first()
            user.origin_password = password
            user.set_password(password)
            user.username_number = username_number
            user.username = username
            user.is_active = is_active
            user.email_notice = email_notice
            # print(2, user, username, password, user.set_password(password), selected_aras_choices,
            # selected_groups_choices)

            # 清除数据库关系，重新添加
            if user.extension_area:
                user.extension_area.clear()
            if user.extension_department:
                user.extension_department.clear()
            user.save()

            # 进行多对多的数据修改，重新获取添加
            if selected_aras_choices:
                insert_areas = Area.objects.filter(id__in=selected_aras_choices)
                user.extension_area.add(*insert_areas)
            if selected_groups_choices:
                insert_groups = DepartmentGroup.objects.filter(id__in=selected_groups_choices)
                user.extension_department.add(*insert_groups)
            # 获取page参数，并重定向到page指定的位置
            url_to_page = reverse('MMS:mentor_list') + f"?page={page_number}"
            return redirect(url_to_page)
    else:
        form = UserCreateForm(instance=user)
        # 查询编辑用户
        user = User.object.filter(id=pk).first()
        origin_password = 0
        if user.origin_password:
            origin_password = user.origin_password
        if user.email_notice:
            email_notice = user.email_notice    
        area_values = [area.id for area in user.extension_area.all()]
        group_values = [group.id for group in user.extension_department.all()]
        #   编辑，把之前的数据传回去
        return render(request, 'user/add_user.html',
                      {'form': form, "origin_password": str(origin_password), "email_notice":str(email_notice),"area_values": area_values,
                       "group_values": group_values})
    return render(request, 'user/add_user.html', {'form': form})


@login_required
def mentor_password_edit(request):
    user = request.user
    user_id = user.id
    if request.method == "GET":
        return render(request, "user/edit_user_psd.html", context={"user": user})
    else:
        password = request.POST["password"]
        sure_password = request.POST["sure_password"]
        if password != sure_password:
            return redirect("MMS:mentor_password_edit")
        user = User.object.filter(id=user_id).first()
        user.origin_password = password
        user.set_password(password)
        user.save()
        return redirect("MMS:login")


