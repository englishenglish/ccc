# MMS/ai_agent/config/intern_schema_zh.py

schema_descriptions = {
    "mms_area": {
        "description": "地域表，存储实习生所在的地域信息（如北京、上海等）",
        "columns": {
            "id": "地域编号，主键",
            "area_title": "地域名称"
        }
    },
    "mms_area_teacher": {
        "description": "地域与导师关联表，记录哪个导师负责哪个地域",
        "columns": {
            "id": "关联编号，主键",
            "area_id": "地域编号，外键关联 mms_area.id",
            "user_id": "导师编号，外键关联 mms_user.id"
        }
    },
    "mms_demandcategory": {
        "description": "需求类别表，存储招聘需求的分类（如技术类、产品类等）",
        "columns": {
            "id": "类别编号，主键",
            "category_title": "类别名称"
        }
    },
    "mms_departmentgroup": {
        "description": "部门分组表，存储公司的部门或项目组信息",
        "columns": {
            "id": "分组编号，主键",
            "group_title": "分组名称"
        }
    },
    "mms_departmentgroup_teacher": {
        "description": "部门分组与导师关联表，记录哪个导师负责哪个部门组",
        "columns": {
            "id": "关联编号，主键",
            "departmentgroup_id": "部门分组编号，外键关联 mms_departmentgroup.id",
            "user_id": "导师编号，外键关联 mms_user.id"
        }
    },
    "mms_intern": {
        "description": "实习生信息表，核心表，存储实习生的详细档案、状态、导师及所属部门信息",
        "columns": {
            "id": "实习生编号，主键",
            "create_time": "创建时间",
            "update_time": "更新时间",
            "is_delete": "软删除标记 (0:正常, 1:删除)",
            "name": "姓名",
            "edu_bg": "教育背景(学历)。枚举字典：1=专科, 2=本科, 3=硕士, 4=博士",
            "major": "专业",
            "grade": "年级。枚举字典：1=大一, 2=大二, 3=大三, 4=大四, 5=研一, 6=研二, 7=研三, 8=博一, 9=博二, 10=博三",
            "school": "学校",
            "stu_home": "生源地",
            "phone_number": "电话号码",
            "status": "实习状态。枚举字典：0=待分配, 1=待笔试, 2=笔试通过, 3=笔试不通过, 4=免笔试, 5=待面试, 6=面试通过, 7=面试不通过, 8=待入职, 9=放弃入职, 10=在职, 11=离职",
            "email": "电子邮件",
            "number": "工号/学号",
            "source": "招聘渠道/来源。枚举字典：1=业务自招-线上, 2=业务自招-其他, 3=其他, 4=校企合作, 5=线上boss招聘",
            "link": "相关链接 (简历链接等)",
            "text_more": "更多备注",
            "enter_time": "入职时间",
            "exit_time": "离职时间",
            "mentor_id": "导师编号，外键关联 mms_user.id",
            "station": "岗位名称",
            "stu_area_id": "所在地域编号，外键关联 mms_area.id",
            "stu_group_id": "所属部门分组编号，外键关联 mms_departmentgroup.id",
            "system": "所属系统。枚举字典：1=PS, 2=RDG",
            "attendance_days": "出勤天数",
            "gender": "性别。枚举字典：1=男, 2=女",
            "graduation_time": "毕业时间",
            "resign_remark": "离职备注",
            "school_area": "学校所在区域",
            "is_accommodation": "是否需要住宿。枚举字典：1=否, 2=是",
            "requirement_id": "关联的招聘需求编号，外键关联 mms_requirement.id"
        }
    },
    "mms_module": {
        "description": "系统模块表，存储招聘需求所属的系统模块信息",
        "columns": {
            "id": "模块编号，主键",
            "module_title": "模块名称",
            "category_id": "需求类别编号，外键关联 mms_demandcategory.id"
        }
    },
    "mms_monthdemand": {
        "description": "月度需求统计表，记录特定招聘需求在各个月份的人数需求量",
        "columns": {
            "id": "月度需求编号，主键",
            # 这里列出典型字段，Agent 能理解 year_2024_11 这种命名模式
            "year_2024_11": "2024年11月需求量",
            "year_2024_12": "2024年12月需求量",
            "year_2025_01": "2025年01月需求量",
            # ... 其他月份字段类似，Agent 会根据上下文推断
            "requirement_id": "关联招聘需求编号，外键关联 mms_requirement.id"
        }
    },
    "mms_requirement": {
        "description": "招聘需求表，核心表，存储具体的招聘职位描述、要求、薪资及关联的部门和导师",
        "columns": {
            "id": "需求编号，主键",
            "create_time": "创建时间",
            "update_time": "更新时间",
            "is_delete": "软删除标记",
            "system": "所属系统。枚举字典：1=PS, 2=RDG",
            "total_task": "总任务描述",
            "per_production": "预期产出",
            "expected_major": "期望专业。枚举字典：0=通用, 1=中文相关专业, 2=英文专业, 3=多语种专业, 4=方言专业, 5=语言类专业, 6=计算机专业",
            "major_add": "专业补充说明",
            "isLargeModel": "是否大模型相关。枚举字典：1=是, 2=否",
            "job_content": "工作内容",
            "job_requirements": "职位要求",
            "salary": "薪资",
            "start_time": "开始时间",
            "end_time": "结束时间",
            "isRefresh": "需求状态。枚举字典：1=待生效, 2=进行中, 3=已结束",
            "area_id": "地域编号，外键关联 mms_area.id",
            "group_id": "部门分组编号，外键关联 mms_departmentgroup.id",
            "mentor_id": "导师编号，外键关联 mms_user.id",
            "data_difficulty": "数据难度。枚举字典：1=困难, 2=简单",
            "demand_category": "需求主类别。枚举字典：1=办公写作大模型资源(写作), 2=识别弱无监督资源, 3=识别文本类资源(有监督), 4=识别语音类资源(有监督), 5=交互大模型数据, 6=数据处理, 7=2D虚拟形象, 8=合成文本类资源, 9=合成音库, 10=多语种大模型",
            "demand_priority": "需求优先级。枚举字典：1=A+, 2=A, 3=B, 4=C, 5=D",
            "demand_subcategory": "需求子类别。枚举字典：1=数据标注, 2=工具开发",
            "edu_bg": "教育背景要求。枚举字典：1=专科及以上, 2=本科及以上, 3=研究生及以上",
            "investment_direction": "投入方向。枚举字典：1=1-语音, 2=非大模型, 3=1-多模态",
            "station": "岗位类型",
            "job_responsibilities": "岗位职责",
            "demand_tag": "需求标签"
        }
    },
    "mms_user": {
        "description": "用户/导师表，存储系统用户（包括导师、管理员）的账号信息",
        "columns": {
            "id": "用户编号，主键",
            "password": "加密密码",
            "last_login": "最后登录时间",
            "is_superuser": "是否为超级管理员",
            "create_time": "账号创建时间",
            "update_time": "账号更新时间",
            "is_delete": "软删除标记",
            "username": "用户名",
            "username_number": "用户工号",
            "origin_password": "原始密码 (通常为空或用于重置)",
            "is_active": "账号是否激活",
            "is_staff": "是否为内部员工",
            "email_notice": "邮件通知标识或地址"
        }
    },
    "mms_user_groups": {
        "description": "用户与用户组关联表 (Django 默认权限系统表)",
        "columns": {
            "id": "关联编号，主键",
            "user_id": "用户编号，外键关联 mms_user.id",
            "group_id": "用户组编号，外键关联 auth_group.id"
        }
    },
    "mms_user_user_permissions": {
        "description": "用户与独立权限关联表 (Django 默认权限系统表)",
        "columns": {
            "id": "关联编号，主键",
            "user_id": "用户编号，外键关联 mms_user.id",
            "permission_id": "权限编号，外键关联 auth_permission.id"
        }
    },
    "mms_workrecord": {
        "description": "实习生工时考勤表，记录实习生每日的工作时长和请假情况",
        "columns": {
            "id": "记录编号，主键",
            "year": "考勤年份",
            "month": "考勤月份",
            "day": "考勤日期",
            "leave_reason1_hours_worked": "请假原因1时长或工作时长",
            "leave_reason2_hours_worked": "请假原因2时长或工作时长",
            "intern_id": "实习生编号，外键关联 mms_intern.id",
            "create_time": "创建时间",
            "is_delete": "软删除标记",
            "update_time": "更新时间"
        }
    }
}