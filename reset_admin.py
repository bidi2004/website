#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coldchain.settings')
django.setup()

from django.contrib.auth.models import User

# 删除旧的admin用户（如果存在）
deleted, _ = User.objects.filter(username='admin').delete()
if deleted:
    print(f'已删除旧的 admin 用户')

# 创建新的admin用户
admin = User.objects.create_superuser('admin', 'admin@coldchain.com', 'admin1234')
print('✓ Admin 用户已成功创建/重置')
print(f'  用户名: admin')
print(f'  密码: admin1234')
print(f'  邮箱: admin@coldchain.com')
