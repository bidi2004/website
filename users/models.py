from django.db import models

from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', '管理员'),
        ('dispatcher', '调度员'),
        ('driver', '司机'),
        ('customer', '客户'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer', verbose_name='用户角色')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='联系电话')
    company = models.CharField(max_length=100, blank=True, null=True, verbose_name='所属公司')

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='custom_user_set',  # 确保 related_name 唯一
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_user_permissions_set',  # 确保 related_name 唯一
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"
