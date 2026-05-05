from django.contrib.auth.models import Group, Permission


def ensure_roles_and_groups():
    role_definitions = {
        'admin': {
            'permissions': [
                'add_user', 'change_user', 'delete_user', 'view_user',
                'add_order', 'change_order', 'delete_order', 'view_order',
                'add_vehicle', 'change_vehicle', 'delete_vehicle', 'view_vehicle',
                'add_cargo', 'change_cargo', 'delete_cargo', 'view_cargo',
                'add_temperaturerecord', 'change_temperaturerecord', 'delete_temperaturerecord', 'view_temperaturerecord',
                'add_alarm', 'change_alarm', 'delete_alarm', 'view_alarm',
                'add_orderstatuslog', 'view_orderstatuslog',
                'view_notification',
                'add_notification', 'change_notification', 'delete_notification', 'view_notification',
            ],
        },
        'dispatcher': {
            'permissions': [
                'add_order', 'change_order', 'view_order',
                'add_vehicle', 'change_vehicle', 'view_vehicle',
                'add_cargo', 'change_cargo', 'view_cargo',
                'view_temperaturerecord', 'view_alarm',
                'view_orderstatuslog',
                'view_notification',
            ],
        },
        'driver': {
            'permissions': [
                'view_order', 'view_vehicle',
                'view_temperaturerecord', 'view_alarm',
                'view_orderstatuslog',
                'view_notification',
            ],
        },
        'customer': {
            'permissions': [
                'add_order', 'view_order',
                'view_cargo',
                'view_orderstatuslog',
                'view_notification',
            ],
        },
    }

    permissions_by_code = {
        perm.codename: perm for perm in Permission.objects.all()
    }

    for role, config in role_definitions.items():
        group, _ = Group.objects.get_or_create(name=role)
        desired_perms = []
        for codename in config['permissions']:
            perm = permissions_by_code.get(codename)
            if perm:
                desired_perms.append(perm)
        group.permissions.set(desired_perms)
