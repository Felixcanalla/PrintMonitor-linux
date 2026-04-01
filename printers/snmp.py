from pysnmp.hlapi import (
    SnmpEngine,
    CommunityData,
    UdpTransportTarget,
    ContextData,
    ObjectType,
    ObjectIdentity,
    getCmd,
)


def snmp_get(ip: str, community: str, oid: str):
    iterator = getCmd(
        SnmpEngine(),
        CommunityData(community),
        UdpTransportTarget((ip, 161), timeout=2, retries=1),
        ContextData(),
        ObjectType(ObjectIdentity(oid)),
    )

    error_indication, error_status, error_index, var_binds = next(iterator)

    if error_indication or error_status:
        return None

    for var_bind in var_binds:
        return var_bind[1]

    return None


def normalize_status(value):
    if value in (None, "", b""):
        return "unknown"

    # Convertir bytes a string si hace falta
    if isinstance(value, bytes):
        try:
            value = value.decode().strip()
        except Exception:
            return "unknown"

    try:
        value = int(value)
    except (ValueError, TypeError):
        return "unknown"

    mapping = {
        1: "unknown",
        2: "online",     # running
        3: "warning",    # Zebra muy común
        4: "warmup",
        5: "offline",
    }

    return mapping.get(value, "unknown")