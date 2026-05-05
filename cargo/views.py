from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Cargo
from users.decorators import group_required


def _to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


@group_required("admin", "dispatcher", "customer")
def cargo_list(request):
    cargos = Cargo.objects.all().order_by('-id')
    return render(request, 'cargo/cargo_list.html', {'cargos': cargos})


@group_required("admin", "dispatcher", "customer")
def cargo_detail(request, pk):
    cargo = get_object_or_404(Cargo, pk=pk)
    return render(request, 'cargo/cargo_detail.html', {'cargo': cargo})


@group_required("admin", "dispatcher")
def cargo_create(request):
    if request.method == 'POST':
        cargo = Cargo.objects.create(
            name=(request.POST.get('name') or '').strip(),
            cargo_type=(request.POST.get('cargo_type') or '').strip(),
            weight=_to_float(request.POST.get('weight'), 0.0),
            volume=_to_float(request.POST.get('volume'), 0.0) if request.POST.get('volume') else None,
            req_temp_min=_to_float(request.POST.get('req_temp_min'), 0.0),
            req_temp_max=_to_float(request.POST.get('req_temp_max'), 25.0),
            shelf_life_days=_to_int(request.POST.get('shelf_life_days'), 0),
        )
        return redirect('cargo:detail', pk=cargo.pk)

    return render(request, 'cargo/cargo_create.html')


@group_required("admin", "dispatcher")
def cargo_edit(request, pk):
    cargo = get_object_or_404(Cargo, pk=pk)

    if request.method == 'POST':
        cargo.name = (request.POST.get('name') or '').strip()
        cargo.cargo_type = (request.POST.get('cargo_type') or '').strip()
        cargo.weight = _to_float(request.POST.get('weight'), 0.0)
        cargo.volume = _to_float(request.POST.get('volume'), 0.0) if request.POST.get('volume') else None
        cargo.req_temp_min = _to_float(request.POST.get('req_temp_min'), 0.0)
        cargo.req_temp_max = _to_float(request.POST.get('req_temp_max'), 25.0)
        cargo.shelf_life_days = _to_int(request.POST.get('shelf_life_days'), 0)
        cargo.save()
        return redirect('cargo:detail', pk=cargo.pk)

    return render(request, 'cargo/cargo_edit.html', {'cargo': cargo})


@group_required("admin", "dispatcher")
def cargo_delete(request, pk):
    cargo = get_object_or_404(Cargo, pk=pk)
    if request.method == 'POST':
        cargo.delete()
        return redirect('cargo:list')
    return render(request, 'cargo/cargo_delete.html', {'cargo': cargo})
