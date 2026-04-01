from django.db import models


class Branch(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    city = models.CharField(max_length=100, blank=True)
    address = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Printer(models.Model):
    name = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField(unique=True)

    branch = models.ForeignKey(
        Branch,
        on_delete=models.PROTECT,
        related_name="printers",
        null=True,
        blank=True,
    )

    location = models.CharField(max_length=150, blank=True)
    model = models.CharField(max_length=100, blank=True)
    snmp_community = models.CharField(max_length=50, default="public")

    current_status = models.CharField(max_length=50, default="unknown")
    current_message = models.CharField(max_length=255, blank=True)
    last_checked_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.ip_address})"


class PrinterStatus(models.Model):
    STATUS_CHOICES = [
        ("online", "Online"),
        ("offline", "Offline"),
        ("idle", "Idle"),
        ("printing", "Printing"),
        ("warmup", "Warmup"),
        ("warning", "Warning"),
        ("unknown", "Unknown"),
        ("error", "Error"),
    ]

    printer = models.ForeignKey(
        Printer,
        on_delete=models.CASCADE,
        related_name="statuses",
    )

    hostname = models.CharField(max_length=150, blank=True)

    pages = models.IntegerField(null=True, blank=True)
    toner_percent = models.FloatField(null=True, blank=True)

    labels_remaining = models.IntegerField(null=True, blank=True)
    ribbon_remaining = models.FloatField(null=True, blank=True)
    zebra_raw_hqes = models.TextField(blank=True)
    zebra_raw_hs = models.TextField(blank=True)

    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="unknown")
    status_message = models.CharField(max_length=255, blank=True)
    checked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.printer.name} - {self.status} - {self.checked_at:%d/%m/%Y %H:%M:%S}"

    class Meta:
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["checked_at"]),
        ]