import hashlib
import json
from urllib import parse, request

from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.shortcuts import render

from users.decorators import group_required

# 常用演示城市坐标（经度, 纬度），避免每次都依赖外部地理编码服务
CITY_COORDS = {
    "北京": (116.4074, 39.9042),
    "上海": (121.4737, 31.2304),
    "广州": (113.2644, 23.1291),
    "深圳": (114.0579, 22.5431),
    "杭州": (120.1551, 30.2741),
    "南京": (118.7969, 32.0603),
    "苏州": (120.5853, 31.2989),
    "武汉": (114.3054, 30.5931),
    "成都": (104.0665, 30.5728),
    "西安": (108.9398, 34.3416),
    "青岛": (120.3826, 36.0671),
    "烟台": (121.4479, 37.4638),
    "天津": (117.2009, 39.0842),
    "重庆": (106.5516, 29.5630),
    "郑州": (113.6254, 34.7466),
}


def _normalize_city_name(text):
    if not text:
        return ""
    name = text.strip()
    for suffix in ("市", "区", "县"):
        if name.endswith(suffix):
            name = name[:-1]
    return name


def _cache_key(prefix, value):
    return f"{prefix}:{hashlib.md5(value.encode('utf-8')).hexdigest()}"


def _local_geocode(address):
    key = _normalize_city_name(address)
    if key in CITY_COORDS:
        lon, lat = CITY_COORDS[key]
        return f"{lon}", f"{lat}"
    return None


def _nominatim_geocode(address):
    # 先走本地城市表，稳定且快
    local = _local_geocode(address)
    if local:
        return local

    cache_key = _cache_key("geo", address.strip())
    cached = cache.get(cache_key)
    if cached:
        return cached

    params = {"q": address, "format": "json", "limit": 1}
    url = "https://nominatim.openstreetmap.org/search?" + parse.urlencode(params)
    req = request.Request(url, headers={"User-Agent": "coldchain-system/1.0"})
    try:
        with request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None

    if not data:
        return None

    lat = data[0].get("lat")
    lon = data[0].get("lon")
    if not lat or not lon:
        return None

    result = (lon, lat)
    cache.set(cache_key, result, timeout=60 * 60 * 24)
    return result


def _osrm_route(origin, destination):
    route_cache_key = _cache_key("route", f"{origin}->{destination}")
    cached_route = cache.get(route_cache_key)
    if cached_route:
        return cached_route

    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{origin};{destination}?overview=full&geometries=geojson&steps=true"
    )
    req = request.Request(url, headers={"User-Agent": "coldchain-system/1.0"})

    try:
        with request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None

    routes = data.get("routes", [])
    if not routes:
        return None

    route = routes[0]
    steps = []
    for leg in route.get("legs", []):
        for step in leg.get("steps", []):
            maneuver = step.get("maneuver", {})
            modifier = maneuver.get("modifier", "")
            road_name = step.get("name", "").strip()
            if road_name:
                steps.append(f"{modifier or '直行'}进入 {road_name}")
            else:
                steps.append(maneuver.get("instruction") or "继续行驶")

    result = {
        "distance_km": round(float(route.get("distance", 0)) / 1000, 2),
        "duration_min": round(float(route.get("duration", 0)) / 60, 1),
        "steps": steps[:25],
        "geometry": route.get("geometry"),
        "provider": "osrm",
    }
    cache.set(route_cache_key, result, timeout=60 * 60 * 6)
    return result


def _haversine_km(lon1, lat1, lon2, lat2):
    import math

    r = 6371.0
    phi1, phi2 = math.radians(float(lat1)), math.radians(float(lat2))
    dphi = math.radians(float(lat2) - float(lat1))
    dlambda = math.radians(float(lon2) - float(lon1))
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


def _fallback_route(origin_loc, dest_loc):
    lon1, lat1 = map(float, origin_loc)
    lon2, lat2 = map(float, dest_loc)
    distance_km = round(_haversine_km(lon1, lat1, lon2, lat2), 2)
    duration_min = round((distance_km / 55.0) * 60, 1) if distance_km else 0

    # 给直线加一个中间偏移点，视觉上更像“路线预览”
    mid_lon = (lon1 + lon2) / 2
    mid_lat = (lat1 + lat2) / 2 + max(abs(lon2 - lon1), abs(lat2 - lat1)) * 0.08

    return {
        "distance_km": distance_km,
        "duration_min": duration_min,
        "steps": ["外部路线服务不可用，已切换为本地预览路线。"],
        "geometry": {
            "type": "LineString",
            "coordinates": [[lon1, lat1], [mid_lon, mid_lat], [lon2, lat2]],
        },
        "provider": "local",
    }


@login_required(login_url="login")
@group_required("admin", "dispatcher")
def route_plan(request):
    origin = ""
    destination = ""
    route_data = None
    error_message = None

    if request.method == "POST":
        origin = (request.POST.get("origin") or "").strip()
        destination = (request.POST.get("destination") or "").strip()

        if not origin or not destination:
            error_message = "请先输入起点和终点。"
        else:
            origin_loc = _nominatim_geocode(origin)
            dest_loc = _nominatim_geocode(destination)

            if not origin_loc or not dest_loc:
                error_message = "地址解析失败，请检查起点和终点。"
            else:
                route_data = _osrm_route(",".join(origin_loc), ",".join(dest_loc))
                if not route_data:
                    route_data = _fallback_route(origin_loc, dest_loc)
                    error_message = "路线服务异常，已展示本地预览路线。"

    context = {
        "origin": origin,
        "destination": destination,
        "route": route_data,
        "error_message": error_message,
    }
    return render(request, "routing/route_plan.html", context)
