from django.contrib import admin
from .models import Branch, Printer, PrinterStatus


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "city", "is_active")
    search_fields = ("name", "code", "city")
    list_filter = ("is_active",)


@admin.register(Printer)
class PrinterAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "ip_address",
        "branch",
        "model",
        "current_status",
        "last_checked_at",
    )
    search_fields = ("name", "ip_address", "model")
    list_filter = ("branch", "current_status", "model")


@admin.register(PrinterStatus)
class PrinterStatusAdmin(admin.ModelAdmin):
    list_display = ("printer", "status", "hostname", "checked_at")
    search_fields = ("printer__name", "hostname", "status_message")
    list_filter = ("status", "checked_at", "printer__branch")