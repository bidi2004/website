#!/usr/bin/env python
import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coldchain.settings')

# 删除旧数据库
db_path = r'c:\Users\MI\Desktop\coldchain-system\coldchain\db.sqlite3'
if os.path.exists(db_path):
    os.remove(db_path)
    print("✓ 已删除旧数据库")

django.setup()

from django.core.management import call_command
from django.contrib.auth.models import User

# 运行迁移
print("正在迁移数据库...")
call_command('migrate', verbosity=2)
print("✓ 数据库迁移完成")

# 创建 admin 用户
print("正在创建 admin 用户...")
admin = User.objects.create_superuser('admin', 'admin@coldchain.com', 'admin1234')
print("✓ Admin 用户已创建")
print("\n======== 系统初始化完成 ========")
print("用户名: admin")
print("密码: admin1234")
print("访问地址: http://127.0.0.1:8000/admin/")
