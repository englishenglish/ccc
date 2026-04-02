from django import forms
from django.contrib.auth import get_user_model
from django.conf import settings
from .models import Area, DepartmentGroup, Intern, Module, DemandCategory, Requirement, MonthDemand,WorkRecord
from .LibCode.date_folders import create_date_folder_files
from datetime import datetime
import re
from django.forms import modelformset_factory


class UserLoginForm(forms.ModelForm):
    # 用户登录表单
    remember = forms.IntegerField(required=False)  # 表单是否记住我
    username_number = forms.CharField(max_length=11)  # 用户账号

    class Meta:
        model = get_user_model()
        fields = ["password"]


class UserCreateForm(forms.ModelForm):
    # 用户创建，主要用于导师的创建
    aras_choices = forms.MultipleChoiceField(choices=((are.id, are.area_title) for are in Area.objects.all()),
                                             widget=forms.CheckboxSelectMultiple)
    groups_choices = forms.MultipleChoiceField(
        choices=((group.id, group.group_title) for group in DepartmentGroup.objects.all()),
        widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = get_user_model()
        fields = ['username', 'password', "username_number", 'is_active',"email_notice"]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            "username_number": forms.TextInput(attrs={'class': 'form-control'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            "email_notice":forms.TextInput(attrs={'class': 'form-control'}),
        }


class InternCreateForm(forms.ModelForm):
    enter_time = forms.DateField(label="enter_time", widget=forms.DateTimeInput(attrs={"type": "date"})
                                 , required=True, input_formats=['%Y-%m-%d'])
    # input_formats=['%Y-%m-%d'],这样的数据定义了传到后端的数据格式。
    exit_time = forms.DateField(label="exit_time", widget=forms.DateTimeInput(attrs={"type": "date"})
                                , required=True, input_formats=['%Y-%m-%d'])
    graduation_time = forms.DateField(label="graduation_time", widget=forms.DateTimeInput(attrs={"type": "date"})
                                      , required=True, input_formats=['%Y-%m-%d'])
    text_more = forms.CharField(widget=forms.Textarea(attrs={'rows': 5, 'cols': 40, "class": "ivu-input"}),
                                required=False)
    resign_remark = forms.CharField(widget=forms.Textarea(attrs={'rows': 5, 'cols': 40, "class": "ivu-input",
                                                                 'placeholder': "请填写该同学实习期内的表现，具体可从态度、配合度、效率、能力等维度进行评价，最后再总结说明下离职原因\n"}),
                                    required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 过滤并排序：先按导师（mentor）分组，再按需求单ID或创建时间排序
        self.fields['requirement'].queryset = (
            Requirement.objects
            .filter(isRefresh="2")  # 仅显示“进行中”的需求单
            .order_by('mentor', 'id')  # 先按导师排序，同导师内按需求单ID排序（或替换为'create_time'）
        )

    class Meta:
        model = Intern
        fields = "__all__"

        widgets = {
            'name': forms.TextInput(attrs={'class': 'input-field'}),
            'gender': forms.Select(choices=model.sex_choices, attrs={'class': 'input-field'}),
            "source": forms.Select(choices=model.source_choices, attrs={'class': 'input-field'}),
            "stu_home": forms.TextInput(attrs={'class': 'input-field'}),
            "phone_number": forms.TextInput(attrs={'class': 'input-field'}),
            "email": forms.TextInput(attrs={'class': 'input-field'}),
            "attendance_days": forms.Select(choices=model.days_choices, attrs={'class': 'input-field'}),
            "is_accommodation": forms.Select(choices=model.is_accommodation_choices, attrs={'class': 'input-field'}),

            "school": forms.TextInput(attrs={'class': 'input-field'}),
            "major": forms.TextInput(attrs={'class': 'input-field'}),
            "edu_bg": forms.Select(choices=model.edu_choices, attrs={'class': 'input-field'}),
            'grade': forms.Select(choices=model.grade_choices, attrs={'class': 'input-field'}),
            "school_area": forms.TextInput(attrs={'class': 'input-field'}),
            "stu_group": forms.Select(attrs={'class': 'input-field'}),
            "stu_area": forms.Select(attrs={'class': 'input-field'}),
            'station': forms.TextInput(attrs={'class': 'input-field', "id": "dropdownInput"}),
            "mentor": forms.Select(attrs={'class': 'input-field'}),
            "number": forms.TextInput(attrs={'class': 'input-field'}),
            "status": forms.Select(choices=model.statu_choices, attrs={'class': 'input-field'}),
            "system": forms.Select(choices=model.system_choices, attrs={'class': 'input-field'}),
            # 5. 配置 requirement 外键的下拉框样式（关键）
            # ModelForm 自动生成 Select 组件，这里只需配置样式，选项会自动加载 Requirement 所有数据
            'requirement': forms.Select(attrs={'class': 'input-field'}),
        }

    def clean_mentor(self):
        #用于验证导师是否有对应的需求 才可以添加对应模块的实习生
        mentor = self.cleaned_data.get('mentor')
        station = self.cleaned_data.get('station')
        expected_station = [r["station"] for r in
                            Requirement.objects.filter(mentor=mentor).values("station").distinct()]

        if station not in expected_station and station != None:
            raise forms.ValidationError(f"导师{mentor}不存在{station}的需求表，请先给导师添加对应的{station}需求表\r\n才可以给导师添加实习生。")

        return mentor
    
    def clean_requirement(self):
        #用于验证导师是否有对应的需求 才可以添加对应模块的实习生
         # 获取cleaned_data中的数据
        cleaned_data = self.cleaned_data
        
        # 关键修改：如果是ModelChoiceField，这里直接获取的就是Requirement实例
        requirement_instance = cleaned_data.pop('requirement')
        stu_area = cleaned_data.get('stu_area')
        mentor =  cleaned_data.get('mentor')
        station =  cleaned_data.get('station')
        # 第三步：验证关联字段是否存在（避免其他字段为 None 导致的错误）
        if not requirement_instance:
            raise forms.ValidationError("请绑定实习生到对应的需求单！")
        if not stu_area:
            raise forms.ValidationError("请填写实习生录入地区！")
        if not mentor:
            raise forms.ValidationError("请选择导师！")
        if not station:
            raise forms.ValidationError("请填写实习生模块！")
        
        # 第四步：执行原有的一致性验证
        if requirement_instance.area != stu_area:
            raise forms.ValidationError(f"实习生录入地区和选择需求表地区不一致，请检查！")
        if requirement_instance.mentor != mentor:
            raise forms.ValidationError(f"实习生录入导师和选择需求表导师不一致，请检查！")
        if requirement_instance.station != station:
            raise forms.ValidationError(f"实习生录入模块和选择需求表模块不一致，请检查！")

        return requirement_instance
    
class MonthDemandCreateForm(forms.ModelForm):
    class Meta:
        model = MonthDemand
        exclude = ["requirement"]  # 除了都提交

        widgets = {
            "year_2024_11": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2024_12": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_1": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_2": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_3": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_4": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_5": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_6": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_7": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_8": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_9": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_10": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_11": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2025_12": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_1": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_2": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_3": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_4": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_5": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_6": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_7": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_8": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_9": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_10": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_11": forms.TextInput(attrs={'class': 'input-field'}),
            "year_2026_12": forms.TextInput(attrs={'class': 'input-field'})
        }

    # def save(self, commit=True):
    #     instance = super().save(commit=False)
    #
    #     # 获取当前日期和未来一年的日期范围
    #     current_date = datetime.now()
    #     current_year = current_date.year
    #     current_month = current_date.month
    #     next_year = current_year + 1
    #
    #     # 正则表达式用于匹配字段名
    #     pattern = re.compile(r'year_(\d{4})_(\d{1,2})$')
    #
    #     # 遍历模型的所有字段
    #     for field in instance._meta.fields:
    #         field_name = field.name
    #         match = pattern.match(field_name)
    #         if match:
    #             year, month = match.groups()
    #             year = int(year)
    #             month = int(month)
    #             # 检查年份和月份是否在未来一年以内
    #             if not (current_year <= year < next_year and (year != current_year or month >= current_month)):
    #                 setattr(instance, field_name, 0)
    #
    #     if commit:
    #         instance.save()
    #     return instance


class RequireCreateForm(forms.ModelForm):
    total_task = forms.CharField(widget=forms.Textarea(attrs={'rows': 5, 'cols': 5, "class": "ivu-input"}),
                                 required=True)
    per_production = forms.CharField(widget=forms.Textarea(attrs={'rows': 5, 'cols': 5, "class": "ivu-input"}),
                                     required=True)
    major_add = forms.CharField(widget=forms.Textarea(attrs={'rows': 5, 'cols': 5, "class": "ivu-input"}),
                                required=True)
    job_content = forms.CharField(widget=forms.Textarea(attrs={'rows': 5, 'cols': 5, "class": "ivu-input"}),
                                  required=True)
    job_requirements = forms.CharField(widget=forms.Textarea(attrs={"class": "ivu-input2"}),
                                       required=True)
    job_responsibilities = forms.CharField(widget=forms.Textarea(attrs={"class": "ivu-input2"}),
                                           required=True)
    salary = forms.CharField(widget=forms.Textarea(attrs={"class": "ivu-input2"}),
                             required=True)
    # system_remark = forms.CharField(
    #     widget=forms.Textarea(attrs={'rows': 10, 'cols': 10, "class": "ivu-input2",
    #                                  "placeholder": "请从以下维度说明该需求必须要入PS的原因：\r\n项目名称：\r\n项目背景（规划地区、需求人数、数据量级、任务类型等）："}),
    #     required=False)
    start_time = forms.DateField(label="start_time", widget=forms.DateTimeInput(attrs={"type": "date"})
                                 , required=True, input_formats=['%Y-%m-%d'])
    end_time = forms.DateField(label="end_time", widget=forms.DateTimeInput(attrs={"type": "date"})
                               , required=True, input_formats=['%Y-%m-%d'])

    class Meta:
        model = Requirement
        exclude = ["demand_tag"]  # 除了这个字段其他都上传

        widgets = {
            'group': forms.Select(attrs={'class': 'input-field'}),
            "mentor": forms.Select(attrs={'class': 'input-field'}),
            "station": forms.TextInput(attrs={'class': 'input-field', "id": "dropdownInput"}),
            "area": forms.Select(attrs={'class': 'input-field'}),
            "demand_priority": forms.Select(attrs={'class': 'input-field'}),
            "system": forms.Select(choices=model.system_choices, attrs={'class': 'input-field'}),
            "demand_category": forms.Select(choices=model.demand_category_choices, attrs={'class': 'input-field'}),
            "demand_subcategory": forms.Select(attrs={'class': 'input-field'}),
            "investment_direction": forms.Select(choices=model.investment_direction_choices,
                                                 attrs={'class': 'input-field'}),
            "isLargeModel": forms.Select(choices=model.large_choice, attrs={'class': 'input-field'}),
            "data_difficulty": forms.Select(choices=model.data_difficulty_choices, attrs={'class': 'input-field'}),

            "expected_duty": forms.Select(choices=model.expected_duty_choices, attrs={'class': 'input-field'}),
            "expected_major": forms.Select(choices=model.expected_major_choices, attrs={'class': 'input-field'}),
            "edu_bg": forms.Select(choices=model.edu_bg_choices, attrs={'class': 'input-field'}),

            "isRefresh": forms.Select(attrs={"class": "input-field"}),
        }

    def __init__(self, *args, **kwargs):
        super(RequireCreateForm, self).__init__(*args, **kwargs)
        self.fields['demand_subcategory'].required = False
        self.fields['isRefresh'].required = False