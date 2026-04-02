from datetime import datetime
from django.db import models
from django.contrib.auth.models import PermissionsMixin, BaseUserManager
from .BaseAbstract.basemodel import BaseModel
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from django.core import validators
import django.utils.timezone as timezone
from django.shortcuts import reverse
from django.core.exceptions  import ValidationError 
import re
# Create your agent_models here.

class UserManager(BaseUserManager):
    def _create_user(self, username_number, username, password, **kwargs):
        user = self.model(username_number=username_number, username=username, password=password, **kwargs)
        # user.set_password(password)  #这边整体需要修改，加入原始的密码，不然使用密码验证会丢失
        # user.save()
        return user

    def create_user(self, username_number, username, password, **kwargs):
        kwargs["is_superuser"] = False
        return self._create_user(username_number=username_number, username=username, password=password, **kwargs)

    def create_superuser(self, username_number, username, password, **kwargs):
        kwargs["is_superuser"] = True
        return self._create_user(username_number=username_number, username=username, password=password, **kwargs)

# 自定义邮箱验证器
def validate_email_format(value):
    # 基础邮箱格式正则（比内置验证更严格）
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, value):
        raise ValidationError("请输入有效的邮箱地址（例如：example@domain.com）")
    
    # 可选：限制特定域名（例如只允许 @company.com 邮箱）
    allowed_domains = ['iflytek.com']  # 允许的域名列表
    domain = value.split('@')[-1]
    if domain not in allowed_domains:
        raise ValidationError(f"只允许 {''.join(allowed_domains)} 域名的邮箱")

class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    # 继承自带的user模型，重写部分方法。
    username = models.CharField(max_length=11)
    username_number = models.CharField(max_length=11, unique=True)
    origin_password = models.CharField(max_length=128)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    email_notice = models.EmailField(
        max_length=100, 
        verbose_name="邮箱",
        default="kxduan2@iflytek.com",
        validators=[validate_email_format]  # 应用自定义验证器
    )

    USERNAME_FIELD = "username_number"  # 使用自带的验证器
    REQUIRED_FIELDS = []

    object = UserManager()

    def get_full_name(self):
        return self.username

    def get_short_name(self):
        return self.username


class Area(models.Model):
    area_title = models.CharField(max_length=10, unique=True)
    teacher = models.ManyToManyField(get_user_model(), related_name="extension_area")

    def __str__(self):
        return self.area_title


class DepartmentGroup(models.Model):
    group_title = models.CharField(max_length=10)
    teacher = models.ManyToManyField(get_user_model(), related_name="extension_department")

    def __str__(self):
        return self.group_title


class DemandCategory(models.Model):
    # 需求种类
    category_title = models.CharField(max_length=10, verbose_name="需求种类")

    def __str__(self):
        return self.category_title


class Module(models.Model):
    # 需求模块
    module_title = models.CharField(max_length=40, verbose_name="模块标题")
    category = models.ForeignKey("DemandCategory", on_delete=models.PROTECT)

    def __str__(self):
        return self.module_title


class Intern(BaseModel):
    # 实习生类
    edu_choices = (("1", "专科"), ("2", "本科"), ("3", "硕士"), ("4", "博士"))
    sex_choices = (("1", "男"), ("2", "女"))
    grade_choices = (
        ("1", "大一"), ("2", "大二"), ("3", "大三"), ("4", "大四"), ("5", "研一"), ("6", "研二"), ("7", "研三"),
        ("8", "博一"), ("9", "博二"), ("10", "博三"))
    statu_choices = (
        ("0", "待分配"), ("1", "待笔试"), ("2", "笔试通过"), ("3", "笔试不通过"), ("4", "免笔试"), ("5", "待面试"),
        ("6", "面试通过"), ("7", "面试不通过"), ("8", "待入职"), ("9", "放弃入职"), ("10", "在职"), ("11", "离职"))

    source_choices = (
        ("1", "业务自招-线上"), ("2", "业务自招-其他"), ("3", "其他"), ("4", "校企合作"), ("5", "线上boss招聘"))
    system_choices = (("1", "PS"), ("2", "RDG"))
    days_choices = ((1, 1), (2, 2), (3, 3), (4, 4), (5, 5))
    is_accommodation_choices = (("1","否"),("2","是"))
    # 基本信息
    name = models.CharField(max_length=20, null=False, verbose_name="学生姓名")
    gender = models.CharField(max_length=5, choices=sex_choices, default="1", verbose_name="性别")
    source = models.CharField(max_length=10, choices=source_choices, verbose_name="来源")
    stu_home = models.CharField(max_length=80, verbose_name="户籍地")
    phone_regex = RegexValidator(regex=r"^1[3456789]\d{9}$")
    phone_number = models.CharField(max_length=11,
                                    validators=[phone_regex], verbose_name="手机号码")
    email = models.EmailField(max_length=80, verbose_name="邮箱")
    enter_time = models.DateField(default=timezone.now, verbose_name="入职时间")  # 入职时间
    exit_time = models.DateField(default=timezone.now, verbose_name="离职时间")  # 离职时间
    attendance_days = models.IntegerField(choices=days_choices, default=5, verbose_name="出勤天数")  #
    is_accommodation = models.CharField(max_length=5,choices=is_accommodation_choices,default="1", verbose_name="是否住宿")
    # 教育信息
    school = models.CharField(max_length=50, verbose_name="学校")
    major = models.CharField(max_length=50, verbose_name="专业")
    edu_bg = models.CharField(max_length=10, choices=edu_choices, verbose_name="学历")
    grade = models.CharField(max_length=10, choices=grade_choices, verbose_name="年级")
    school_area = models.CharField(max_length=50, verbose_name="学校地区")
    graduation_time = models.DateField(default=timezone.now, verbose_name="毕业时间")
    link = models.FileField(upload_to="%Y/%m/%d/", validators=[
        validators.FileExtensionValidator(["pdf", "jpg", "docx", "doc"], message="必须为pdf,jpg,docx,doc文件")],
                            blank=True,
                            null=True, verbose_name="简历链接")  # 简历链接
    # 岗位信息
    stu_group = models.ForeignKey("DepartmentGroup", on_delete=models.PROTECT, blank=True, null=True,
                                  verbose_name="所属组别")
    stu_area = models.ForeignKey("Area", on_delete=models.PROTECT, blank=True, null=True, verbose_name="所属地区")
    # station = agent_models.ForeignKey("Module", on_delete=agent_models.PROTECT, verbose_name="模块名称", blank=True,
    #                             null=True)  # 关联模块名称
    station = models.CharField(max_length=20, verbose_name="模块名称", blank=True, null=True)  # 关联模块名称
    mentor = models.ForeignKey("User", on_delete=models.PROTECT, verbose_name="导师名称", blank=True, null=True,
                               related_name='interns')  # 关联导师
    requirement = models.ForeignKey("Requirement", on_delete=models.PROTECT, verbose_name="需求名称", blank=True, null=True,
                               related_name='requirements')  # 关联导师
    number = models.CharField(max_length=40, blank=True, null=True, verbose_name="工号")
    status = models.CharField(max_length=20, choices=statu_choices, verbose_name="学生状态", default="0")
    system = models.CharField(max_length=8, choices=system_choices, blank=True, null=True, verbose_name="系统")
    text_more = models.TextField(blank=True, null=True, verbose_name="备注")  # 备注
    resign_remark = models.TextField(blank=True, null=True, verbose_name="离职评价")  # 备注

    def get_download_url(self):
        # 简历下载
        return reverse('MMS:download', args=[str(self.id)])

    def __str__(self):
        return f"{self.name}"


def current_year():
    return str(datetime.now().year)


class Requirement(BaseModel):
    system_choices = (("1", "PS"), ("2", "RDG"))
    expected_duty_choices = (("1", "尽快"), ("2", "本月中下旬"), ("3", "次月上旬"), ("4", "次月中下旬"))
    expected_major_choices = (("0", "通用"),
                              ("1", "中文相关专业"), ("2", "英文专业"), ("3", "多语种专业"),
                              ("4", "方言专业"),
                              ("5", "语言类专业"),
                              ("6", "计算机专业"))
    demand_priority_choices = (("1", "A+"), ("2", "A"), ("3", "B"), ("4", "C"), ("5", "D"),)
    large_choice = (("1", "是"), ("2", "否"))
    demand_category_choices = (
        ("1", "办公写作大模型资源（写作）"), ("2", "识别弱无监督资源"),
        ("3", "识别文本类资源（有监督）"),
        ("4", "识别语音类资源（有监督）"), ("5", "交互大模型数据"), ("6", "数据处理"),
        ("7", " 2D虚拟形象"), ("8", "合成文本类资源"), ("9", "合成音库"), ("10", "多语种大模型"))
    investment_direction_choices = (("1", "1-语音"), ("2", "非大模型"), ("3", "1-多模态"))
    demand_subcategory_choices = (("1", "数据标注"), ("2", "工具开发"))
    data_difficulty_choices = (("1", "困难"), ("2", "简单"))
    edu_bg_choices = (("1", "专科及以上"), ("2", "本科及以上"), ("3", "研究生及以上"))
    isRefresh_choices = (("1", "待生效"), ("2", "进行中"), ("3", "已结束"))

    group = models.ForeignKey("DepartmentGroup", on_delete=models.PROTECT, verbose_name="所属组别")
    mentor = models.ForeignKey("User", on_delete=models.PROTECT, verbose_name="导师名称")  # 关联导师
    station = models.CharField(max_length=20, verbose_name="模块名称")  # 关联模块名称
    area = models.ForeignKey("Area", on_delete=models.PROTECT, verbose_name="所属地区")
    demand_priority = models.CharField(choices=demand_priority_choices, default="1", max_length=4,
                                       verbose_name="需求优先级")
    system = models.CharField(max_length=8, choices=system_choices, verbose_name="系统")
    #system_remarks = agent_models.TextField(default="无", verbose_name="入ps原因")
    demand_category = models.CharField(max_length=25, default="8", choices=demand_category_choices,
                                       verbose_name="需求分类")
    demand_subcategory = models.CharField(max_length=5, verbose_name="需求子分类", default="1",
                                          choices=demand_subcategory_choices)
    investment_direction = models.CharField(max_length=10, default="1", choices=investment_direction_choices,
                                            verbose_name="投入方向")
    isLargeModel = models.CharField(choices=large_choice, max_length=3, verbose_name="是否大模型")
    job_content = models.TextField(verbose_name="工作内容")
    total_task = models.TextField(max_length=500, verbose_name="数据规划总量")
    per_production = models.TextField(max_length=500, verbose_name="人均产量")
    data_difficulty = models.CharField(choices=data_difficulty_choices, default="1", max_length=5,
                                       verbose_name="数据难度")
    start_time = models.DateField(default=timezone.now, verbose_name="开始时间")  # 入职时间
    end_time = models.DateField(default=timezone.now, verbose_name="结束时间")  # 离职时间

    demand_tag = models.CharField(max_length=500, verbose_name="需求标签", blank=True, null=True, editable=False)
    # 需求现状
    expected_major = models.CharField(max_length=500, choices=expected_major_choices, verbose_name="专业属性")
    major_add = models.TextField(verbose_name="专业属性补充")
    edu_bg = models.CharField(max_length=500, verbose_name="学历", default="1", choices=edu_bg_choices)
    job_requirements = models.TextField(verbose_name="岗位要求")
    job_responsibilities = models.TextField(verbose_name="岗位职则", default="无")
    salary = models.CharField(max_length=500, verbose_name="薪资待遇")  #

    isRefresh = models.CharField(default="1", choices=isRefresh_choices, max_length=6,verbose_name="需求表状态")

    def save(self, *args, **kwargs):
        # 在保存之前，组合 field1 和 field2 的值
        self.demand_tag = f"{self.get_demand_category_display()}/{self.get_demand_subcategory_display()}/{self.get_investment_direction_display()}/{self.area.area_title}/{self.get_expected_major_display()}/{self.get_data_difficulty_display()}"
        # 调用父类的 save 方法来实际保存数据
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.id}-{self.mentor.username}-{self.area}-{self.station}-{self.major_add[:5]}"


class MonthDemand(models.Model):
    requirement = models.OneToOneField(Requirement, on_delete=models.PROTECT)
    year_2024_11 = models.PositiveIntegerField(default=0, verbose_name="2024年11月需求数量")
    year_2024_12 = models.PositiveIntegerField(default=0, verbose_name="2024年12月需求数量")
    year_2025_1 = models.PositiveIntegerField(default=0, verbose_name="2025年1月需求数量")
    year_2025_2 = models.PositiveIntegerField(default=0, verbose_name="2025年2月需求数量")
    year_2025_3 = models.PositiveIntegerField(default=0, verbose_name="2025年3月需求数量")
    year_2025_4 = models.PositiveIntegerField(default=0, verbose_name="2025年4月需求数量")
    year_2025_5 = models.PositiveIntegerField(default=0, verbose_name="2025年5月需求数量")
    year_2025_6 = models.PositiveIntegerField(default=0, verbose_name="2025年6月需求数量")
    year_2025_7 = models.PositiveIntegerField(default=0, verbose_name="2025年7月需求数量")
    year_2025_8 = models.PositiveIntegerField(default=0, verbose_name="2025年8月需求数量")
    year_2025_9 = models.PositiveIntegerField(default=0, verbose_name="2025年9月需求数量")
    year_2025_10 = models.PositiveIntegerField(default=0, verbose_name="2025年10月需求数量")
    year_2025_11 = models.PositiveIntegerField(default=0, verbose_name="2025年11月需求数量")
    year_2025_12 = models.PositiveIntegerField(default=0, verbose_name="2025年12月需求数量")
    year_2026_1 = models.PositiveIntegerField(default=0, verbose_name="2026年1月需求数量")
    year_2026_2 = models.PositiveIntegerField(default=0, verbose_name="2026年2月需求数量")
    year_2026_3 = models.PositiveIntegerField(default=0, verbose_name="2026年3月需求数量")
    year_2026_4 = models.PositiveIntegerField(default=0, verbose_name="2026年4月需求数量")
    year_2026_5 = models.PositiveIntegerField(default=0, verbose_name="2026年5月需求数量")
    year_2026_6 = models.PositiveIntegerField(default=0, verbose_name="2026年6月需求数量")
    year_2026_7 = models.PositiveIntegerField(default=0, verbose_name="2026年7月需求数量")
    year_2026_8 = models.PositiveIntegerField(default=0, verbose_name="2026年8月需求数量")
    year_2026_9 = models.PositiveIntegerField(default=0, verbose_name="2026年9月需求数量")
    year_2026_10 = models.PositiveIntegerField(default=0, verbose_name="2026年10月需求数量")
    year_2026_11 = models.PositiveIntegerField(default=0, verbose_name="2026年11月需求数量")
    year_2026_12 = models.PositiveIntegerField(default=0, verbose_name="2026年12月需求数量")

    def __str__(self):
        return self.requirement.id

from functools import partial  # 导入 partial 用于绑定参数


# 1. 修正验证器：将嵌套函数改为独立顶层函数
def validate_max_hours(value, field_name, max_value):
    """独立的最大时长验证器，支持自定义字段名和最大值"""
    if value is not None and value > max_value:
        raise ValidationError(f"{field_name}不能超过{max_value}小时")


# 2. 原有正时长验证器（保留并优化空值处理）
def validate_positive_hour(value):
    if value is not None and value <= 0:
        raise ValidationError("时长必须大于0")


# 3. WorkRecord 模型：用 partial 绑定验证器参数
class WorkRecord(BaseModel):
    # 考勤model
    intern = models.ForeignKey(Intern, on_delete=models.PROTECT, related_name="work_records")
    year = models.IntegerField()  # 年份
    month = models.IntegerField()  # 月份
    day = models.IntegerField()  # 天数
    
    # 忘记打卡时长：用 partial 绑定 "忘记打卡时长" 和 8.0 两个参数
    leave_reason1_hours_worked = models.FloatField(
        verbose_name="忘记打卡维护时长存储",
        blank=True, 
        null=True,
        validators=[
            validate_positive_hour,
            partial(validate_max_hours, field_name="忘记打卡时长", max_value=8.0)
        ]
    )
    
    # 加班时长：用 partial 绑定 "加班时长" 和 16.0 两个参数
    leave_reason2_hours_worked = models.FloatField(
        verbose_name="加班时长存储",
        blank=True, 
        null=True,
        validators=[
            validate_positive_hour,
            partial(validate_max_hours, field_name="加班时长", max_value=16.0)
        ]
    )

    def __str__(self):
        return f"{self.year}-{self.month}-{self.day} ({self.intern.name})"
    
