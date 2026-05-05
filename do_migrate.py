#!/usr/bin/env python
import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coldchain.settings')
django.setup()

from django.core.management import call_command

print("开始迁移...")
try:
    call_command('migrate', verbosity=2)
    print("✓ 迁移完成")
except Exception as e:
    print(f"✗ 迁移失败: {e}")
    sys.exit(1)

# 重新创建admin用户
from django.contrib.auth.models import User
User.objects.filter(username='admin').delete()
admin = User.objects.create_superuser('admin', 'admin@coldchain.com', 'admin1234')
print(f"✓ Admin 用户已创建")
