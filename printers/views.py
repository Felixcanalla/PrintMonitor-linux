from datetime import datetime, time

from django.db.models import OuterRef, Subquery
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Branch, Printer, PrinterStatus


BLOCKING_KEYWORDS = [
    "atasco",
    "jam",
    "sin papel",
    "paper out",
    "paper jam",
    "cover open",
    "door open",
    "tapa abierta",
    "puerta abierta",
    "head open",
    "ribbon out",
    "no responde",
    "offline",
]

NON_BLOCKING_MESSAGES = [
    "lista",
    "modo de suspensión",
    "suspensión",
    "lista. pulse aceptar para seleccionar",
]

PROBLEM_STATUSES = {"offline", "error", "unknown"}


def is_blocking_message(message):
    msg = (message or "").strip().lower()

    if not msg:
        return False

    if any(text in msg for text in NON_BLOCKING_MESSAGES):
        return False

    return any(word in msg for word in BLOCKING_KEYWORDS)


def printer_has_problem(printer):
    status = (printer.current_status or "").strip().lower()
    msg = (printer.current_message or "").strip().lower()

    if printer.last_checked_at is None:
        return True

    if status in PROBLEM_STATUSES:
        return True

    if is_blocking_message(msg):
        return True

    return False


def dashboard(request):
    branch_id = request.GET.get("branch", "").strip()

    latest_statuses = PrinterStatus.objects.filter(
        printer=OuterRef("pk")
    ).order_by("-checked_at")

    printers = (
        Printer.objects.select_related("branch")
        .annotate(
            latest_hostname=Subquery(latest_statuses.values("hostname")[:1]),
            latest_pages=Subquery(latest_statuses.values("pages")[:1]),
            latest_toner_percent=Subquery(latest_statuses.values("toner_percent")[:1]),
            latest_checked_at=Subquery(latest_statuses.values("checked_at")[:1]),
        )
        .order_by("name")
    )

    if branch_id:
        printers = printers.filter(branch_id=branch_id)

    data = []
    for printer in printers:
        has_low_toner = (
            printer.latest_toner_percent is not None and printer.latest_toner_percent < 15
        )

        has_problem = printer_has_problem(printer)

        data.append({
            "printer": printer,
            "has_problem": has_problem,
            "has_low_toner": has_low_toner,
            "is_ok": not has_problem,
        })

    def sort_key(item):
        printer = item["printer"]

        if item["has_problem"]:
            return (0, printer.name.lower())

        if item["has_low_toner"]:
            return (1, printer.name.lower())

        return (2, printer.name.lower())

    data.sort(key=sort_key)

    total = len(data)
    ok = sum(1 for item in data if item["is_ok"])
    problem = sum(1 for item in data if item["has_problem"])
    offline = sum(
        1 for item in data
        if (item["printer"].current_status or "").lower() == "offline"
    )
    low_toner = sum(1 for item in data if item["has_low_toner"])

    branches = Branch.objects.filter(is_active=True).order_by("name")

    return render(
        request,
        "printers/dashboard.html",
        {
            "data": data,
            "total": total,
            "ok": ok,
            "problem": problem,
            "offline": offline,
            "low_toner": low_toner,
            "branches": branches,
            "selected_branch": branch_id,
        },
    )


def printer_detail(request, printer_id):
    printer = get_object_or_404(Printer, pk=printer_id)

    date_str = request.GET.get("date", "").strip()
    selected_date = None
    statuses = printer.statuses.order_by("-checked_at")

    if date_str:
        try:
            selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            start_dt = timezone.make_aware(datetime.combine(selected_date, time.min))
            end_dt = timezone.make_aware(datetime.combine(selected_date, time.max))
            statuses = statuses.filter(checked_at__range=(start_dt, end_dt))
        except ValueError:
            selected_date = None

    latest = printer.statuses.order_by("-checked_at").first()

    return render(
        request,
        "printers/printer_detail.html",
        {
            "printer": printer,
            "statuses": statuses[:200],
            "latest": latest,
            "selected_date": selected_date,
        },
    )