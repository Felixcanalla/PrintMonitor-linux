import re
import socket

from django.core.management.base import BaseCommand
from django.utils import timezone

from printers.models import Printer, PrinterStatus
from printers.snmp import normalize_status, snmp_get


HOSTNAME_OID = "1.3.6.1.2.1.1.5.0"
PAGES_OID = "1.3.6.1.2.1.43.10.2.1.4.1.1"
TONER_CURRENT_OID = "1.3.6.1.2.1.43.11.1.1.9.1.1"
TONER_MAX_OID = "1.3.6.1.2.1.43.11.1.1.8.1.1"
STATUS_OID = "1.3.6.1.2.1.25.3.5.1.1.1"
STATUS_MESSAGE_OID = "1.3.6.1.2.1.43.16.5.1.2.1.1"


def zebra_status(ip, command="~HQES"):
    try:
        s = socket.socket()
        s.settimeout(3)
        s.connect((ip, 9100))
        s.send((command + "\n").encode())
        data = s.recv(8192)
        s.close()
        return data.decode(errors="ignore")
    except Exception:
        return None


def parse_zebra_status(raw):
    if not raw:
        return None, ""

    raw_lower = raw.lower()

    # Detectar problemas reales
    if "paper" in raw_lower or "media" in raw_lower:
        return "warning", "Sin etiquetas / papel"

    if "ribbon" in raw_lower:
        return "warning", "Sin ribbon"

    if "head open" in raw_lower or "cover open" in raw_lower:
        return "warning", "Tapa abierta"

    # Fallback por contadores
    errors_match = re.search(r"ERRORS:\s*(\d+)", raw)
    warnings_match = re.search(r"WARNINGS:\s*(\d+)", raw)

    errors_count = int(errors_match.group(1)) if errors_match else 0
    warnings_count = int(warnings_match.group(1)) if warnings_match else 0

    if errors_count > 0:
        return "warning", "Zebra con error"
    if warnings_count > 0:
        return "warning", "Zebra con advertencia"

    return "idle", "Zebra lista"


def safe_int(value):
    if value in (None, "", b""):
        return None

    if isinstance(value, bytes):
        value = value.decode(errors="ignore").strip()

    try:
        return int(value)
    except (ValueError, TypeError):
        return None


class Command(BaseCommand):
    help = "Consulta impresoras por SNMP y guarda su estado"

    def handle(self, *args, **options):
        printers = Printer.objects.all()

        for printer in printers:
            try:
                is_zebra = "zd" in (printer.model or "").lower() or "zebra" in (
                    printer.model or ""
                ).lower()

                hostname = snmp_get(
                    printer.ip_address, printer.snmp_community, HOSTNAME_OID
                )
                pages = snmp_get(
                    printer.ip_address, printer.snmp_community, PAGES_OID
                )
                toner_current = snmp_get(
                    printer.ip_address, printer.snmp_community, TONER_CURRENT_OID
                )
                toner_max = snmp_get(
                    printer.ip_address, printer.snmp_community, TONER_MAX_OID
                )
                raw_status = snmp_get(
                    printer.ip_address, printer.snmp_community, STATUS_OID
                )
                status_message = snmp_get(
                    printer.ip_address, printer.snmp_community, STATUS_MESSAGE_OID
                )

                if hostname is None:
                    PrinterStatus.objects.create(
                        printer=printer,
                        status="offline",
                        status_message="No responde SNMP",
                        zebra_raw_hqes="",
                        zebra_raw_hs="",
                    )

                    printer.current_status = "offline"
                    printer.current_message = "No responde SNMP"
                    printer.last_checked_at = timezone.now()
                    printer.save(
                        update_fields=[
                            "current_status",
                            "current_message",
                            "last_checked_at",
                        ]
                    )

                    self.stdout.write(self.style.WARNING(f"{printer.ip_address} offline"))
                    continue

                pages_value = safe_int(pages)
                toner_current_value = safe_int(toner_current)
                toner_max_value = safe_int(toner_max)

                toner_percent = None
                if toner_current_value is not None and toner_max_value not in (None, 0):
                    toner_percent = round(
                        (toner_current_value / toner_max_value) * 100, 2
                    )

                status = "online"
                if raw_status is not None:
                    status = normalize_status(raw_status)

                clean_hostname = str(hostname).strip() if hostname is not None else ""
                clean_message = (
                    str(status_message).strip() if status_message is not None else ""
                )

                raw_zebra_hqes = ""
                raw_zebra_hs = ""

                if is_zebra:
                    raw_zebra_hqes = zebra_status(printer.ip_address, "~HQES") or ""
                    raw_zebra_hs = zebra_status(printer.ip_address, "~HS") or ""

                    with open(r"C:\temp\zebra_debug.log", "a", encoding="utf-8") as f:
                        f.write("\n" + "=" * 50 + "\n")
                        f.write(f"ZEBRA RAW ~HQES [{printer.ip_address}]:\n")
                        f.write(raw_zebra_hqes or "NO DATA")
                        f.write("\n" + "-" * 50 + "\n")
                        f.write(f"ZEBRA RAW ~HS [{printer.ip_address}]:\n")
                        f.write(raw_zebra_hs or "NO DATA")
                        f.write("\n" + "=" * 50 + "\n")

                    zebra_status_value, zebra_message = parse_zebra_status(raw_zebra_hqes)
                    if zebra_status_value:
                        status = zebra_status_value
                        clean_message = zebra_message

                PrinterStatus.objects.create(
                    printer=printer,
                    hostname=clean_hostname,
                    pages=pages_value,
                    toner_percent=toner_percent,
                    labels_remaining=None,
                    ribbon_remaining=None,
                    zebra_raw_hqes=raw_zebra_hqes if is_zebra else "",
                    zebra_raw_hs=raw_zebra_hs if is_zebra else "",
                    status=status,
                    status_message=clean_message,
                )

                printer.current_status = status
                printer.current_message = clean_message
                printer.last_checked_at = timezone.now()
                printer.save(
                    update_fields=[
                        "current_status",
                        "current_message",
                        "last_checked_at",
                    ]
                )

                self.stdout.write(
                    self.style.SUCCESS(
                        f"{printer.name} - {printer.ip_address} - {status} - "
                        f"páginas={pages_value} - tóner={toner_percent} - "
                        f"mensaje={clean_message}"
                    )
                )

            except Exception as exc:
                PrinterStatus.objects.create(
                    printer=printer,
                    status="error",
                    status_message=str(exc),
                    zebra_raw_hqes="",
                    zebra_raw_hs="",
                )

                printer.current_status = "error"
                printer.current_message = str(exc)
                printer.last_checked_at = timezone.now()
                printer.save(
                    update_fields=[
                        "current_status",
                        "current_message",
                        "last_checked_at",
                    ]
                )

                self.stdout.write(self.style.ERROR(f"{printer.ip_address}: {exc}"))