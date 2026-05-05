from django import template

register = template.Library()

ORDER_STATUS_MAP = {
    'pending': '待审核',
    'approved': '已审核待分配',
    'transporting': '运输中',
    'delivered': '已送达',
    'completed': '已完成',
    'cancelled': '已取消',
}

VEHICLE_STATUS_MAP = {
    'idle': '空闲',
    'transporting': '运输中',
    'maintenance': '维护中',
    'working': '运输中',
    'repair': '维护中',
}

CARGO_TYPE_MAP = {
    'meat': '肉类冷冻',
    'frozen': '冷冻食品',
    'fresh': '水果生鲜',
    'goods': '普通食品',
    'ice': '冰制品',
    'medicine': '医药制品',
    'vaccine': '疫苗恒温',
}

VEHICLE_TYPE_MAP = {
    'reefer': '冷藏车',
    'truck': '货车',
    'van': '面包车',
}


@register.filter
def translate_order_status(value):
    return ORDER_STATUS_MAP.get(value, value)


@register.filter
def translate_vehicle_status(value):
    return VEHICLE_STATUS_MAP.get(value, value)


@register.filter
def translate_cargo_type(value):
    return CARGO_TYPE_MAP.get(value, value)


@register.filter
def translate_vehicle_type(value):
    return VEHICLE_TYPE_MAP.get(value, value)


@register.filter
def translate_status(value):
    for mapping in (ORDER_STATUS_MAP, VEHICLE_STATUS_MAP, CARGO_TYPE_MAP, VEHICLE_TYPE_MAP):
        if value in mapping:
            return mapping[value]
    return value
