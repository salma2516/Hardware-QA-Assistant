
import json
from datetime import datetime, timezone
from typing import Any


def parse_cpu(output: str) -> dict:
    """Parse CPU information from lscpu output."""

    cpu_info = {}

    for line in output.splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        cpu_info[key.strip()] = value.strip()

    try:
        return {
            "model": cpu_info.get("Model name", "Unknown"),
            "architecture": cpu_info.get("Architecture", "Unknown"),
            "logical_cpus": int(cpu_info.get("CPU(s)", 0)),
            "cores_per_socket": int(
                cpu_info.get("Core(s) per socket", 0)
            ),
            "threads_per_core": int(
                cpu_info.get("Thread(s) per core", 0)
            ),
            "vendor": cpu_info.get("Vendor ID", "Unknown"),
        }

    except ValueError:
        return {"error": "Invalid CPU information format"}


def parse_memory(output: str) -> dict:
    """Parse memory information from free -b output."""

    lines = output.strip().splitlines()

    if len(lines) < 2:
        return {"error": "Unable to parse memory information"}

    memory_line = next(
        (line for line in lines if line.strip().startswith("Mem:")),
        lines[1]
    )

    values = memory_line.split()

    if values and values[0] == "Mem:":
        values = values[1:]

    if len(values) < 6:
        return {"error": "Unexpected memory output format"}

    try:
        total = int(values[0])
        used = int(values[1])
        free = int(values[2])
        available = int(values[5])

        return {
            "total_bytes": total,
            "used_bytes": used,
            "free_bytes": free,
            "available_bytes": available,
            "total_gb": round(total / (1024 ** 3), 2),
            "available_gb": round(available / (1024 ** 3), 2),
        }

    except ValueError:
        return {"error": "Invalid numeric values in memory output"}


def parse_storage(output: str) -> dict:
    """Parse storage information from Linux lsblk JSON output."""

    try:
        data = json.loads(output)
        devices = data.get("blockdevices", [])

        parsed_devices = []

        for device in devices:
            transport = (device.get("tran") or "").lower()
            rotational = device.get("rota")
            model = device.get("model") or "Unknown"

            if "virtual" in model.lower():
                device_type = "Virtual storage (physical type unknown)"
            elif transport == "nvme":
                device_type = "NVMe SSD"
            elif transport == "sata" and rotational is False:
                device_type = "SATA SSD"
            elif rotational is True:
                device_type = "Rotational disk"
            elif rotational is False:
                device_type = "Non-rotational storage (interface unknown)"
            else:
                device_type = "Unknown"

            parsed_devices.append({
                "name": device.get("name", "Unknown"),
                "size": device.get("size", "Unknown"),
                "model": model,
                "transport": transport or "Unknown",
                "rotational": rotational,
                "device_type": device_type,
                "type": device.get("type", "Unknown"),
                "mountpoint": device.get("mountpoint"),
            })

        return {
            "devices": parsed_devices,
            "device_count": len(parsed_devices),
        }

    except (json.JSONDecodeError, TypeError, AttributeError):
        return {"error": "Unable to parse storage information"}


def parse_gpu(output: str) -> dict:
    """Parse GPU devices from lspci output."""

    devices = [
        line.strip()
        for line in output.splitlines()
        if any(
            keyword in line
            for keyword in (
                "VGA compatible controller",
                "3D controller",
                "Display controller",
            )
        )
    ]

    return {
        "devices": devices,
        "device_count": len(devices),
    }


def first_item(items: list) -> dict:
    """Return the first CIM result safely."""

    if isinstance(items, list) and items:
        return items[0]

    return {}


def format_bytes(size: int) -> str:
    """Convert bytes into a readable GiB value."""

    return f"{size / (1024 ** 3):.2f} GiB"


def parse_windows_hardware(data: dict[str, Any]) -> dict:
    """Normalize Windows CIM physical hardware information."""

    cpu = first_item(data.get("cpu", []))
    memory_items = data.get("memory", [])
    memory_array = first_item(data.get("memory_array", []))
    storage_items = data.get("storage", [])
    gpu_items = data.get("gpu", [])
    motherboard = first_item(data.get("motherboard", []))
    bios = first_item(data.get("bios", []))
    system = first_item(data.get("system", []))

    # CPU
    parsed_cpu = {
        "model": cpu.get("Name", "Unknown"),
        "architecture": "Windows-reported architecture unavailable",
        "logical_cpus": cpu.get("NumberOfLogicalProcessors", 0),
        "cores_per_socket": cpu.get("NumberOfCores", 0),
        "threads_per_core": None,
        "vendor": "Intel" if "Intel" in cpu.get("Name", "") else "Unknown",
        "source": "Windows CIM",
    }

    # Installed physical RAM
    total_memory = sum(
        int(item.get("Capacity", 0) or 0)
        for item in memory_items
    )

    memory_manufacturers = sorted({
        item.get("Manufacturer", "").strip()
        for item in memory_items
        if item.get("Manufacturer")
    })

    memory_speeds = sorted({
        int(item["Speed"])
        for item in memory_items
        if item.get("Speed")
    })

    maximum_capacity_kb = memory_array.get("MaxCapacity")

    parsed_memory = {
        "total_bytes": total_memory,
        "total_gb": round(total_memory / (1024 ** 3), 2),
        "available_bytes": None,
        "available_gb": None,
        "manufacturer": ", ".join(memory_manufacturers) or "Unknown",
        "reported_speeds": memory_speeds,
        "device_count_reported": len(memory_items),
        "maximum_capacity_gb": (
            round(int(maximum_capacity_kb) / (1024 ** 2), 2)
            if maximum_capacity_kb is not None
            else None
        ),
        "source": "Windows CIM",
    }

    # Physical storage
    parsed_storage_devices = []

    for disk in storage_items:
        size_bytes = int(disk.get("Size", 0) or 0)

        parsed_storage_devices.append({
            "name": disk.get("FriendlyName", "Unknown"),
            "model": disk.get("FriendlyName", "Unknown"),
            "size": format_bytes(size_bytes) if size_bytes else "Unknown",
            "size_bytes": size_bytes,
            "device_type": (
                f"{disk.get('BusType', 'Unknown')} "
                f"{disk.get('MediaType', 'storage')}"
            ),
            "transport": disk.get("BusType", "Unknown"),
            "media_type": disk.get("MediaType", "Unknown"),
            "type": "physical",
        })

    parsed_storage = {
        "devices": parsed_storage_devices,
        "device_count": len(parsed_storage_devices),
        "source": "Windows CIM",
    }

    # Graphics
    parsed_gpu_devices = [
        item.get("Name", "Unknown")
        for item in gpu_items
        if item.get("Name")
    ]

    parsed_gpu = {
        "devices": parsed_gpu_devices,
        "device_count": len(parsed_gpu_devices),
        "details": [
            {
                "name": item.get("Name", "Unknown"),
                "driver_version": item.get("DriverVersion", "Unknown"),
                "adapter_ram_reported_bytes": item.get("AdapterRAM"),
                "adapter_ram_note": (
                    "Windows-reported adapter memory; not necessarily "
                    "dedicated VRAM."
                ),
            }
            for item in gpu_items
        ],
        "source": "Windows CIM",
    }

    # Motherboard and BIOS
    release_date = bios.get("ReleaseDate", "Unavailable")

    if isinstance(release_date, str) and release_date.startswith("/Date("):
        try:
            timestamp = int(
                release_date.replace("/Date(", "").replace(")/", "")
            ) / 1000

            release_date = datetime.fromtimestamp(
                timestamp, tz=timezone.utc
            ).date().isoformat()

        except (ValueError, OverflowError, OSError):
            release_date = "Unavailable"

    parsed_motherboard = {
        "manufacturer": motherboard.get("Manufacturer", "Unavailable"),
        "model": motherboard.get("Product", "Unavailable"),
        "version": motherboard.get("Version", "Unavailable"),
        "bios_vendor": bios.get("Manufacturer", "Unavailable"),
        "bios_version": bios.get("SMBIOSBIOSVersion", "Unavailable"),
        "bios_date": release_date,
    }

    return {
        "cpu": parsed_cpu,
        "memory": parsed_memory,
        "storage": parsed_storage,
        "gpu": parsed_gpu,
        "motherboard": parsed_motherboard,
        "system": {
            "manufacturer": system.get("Manufacturer", "Unknown"),
            "model": system.get("Model", "Unknown"),
        },
        "source": "Windows CIM",
        "environment": {
            "platform": "Windows hardware accessed from WSL2",
            "note": (
                "Physical laptop specifications are collected from "
                "Windows. Available RAM is not included in this collection."
            ),
        },
    }


def parse_hardware(raw_data: dict[str, Any]) -> dict:
    """Parse Windows hardware first, with Linux fallback."""

    windows_result = raw_data.get("windows", {})

    if windows_result.get("success"):
        try:
            return parse_windows_hardware(
                windows_result.get("output", {})
            )
        except (ValueError, TypeError, AttributeError):
            pass

    parsers = {
        "cpu": parse_cpu,
        "memory": parse_memory,
        "storage": parse_storage,
        "gpu": parse_gpu,
    }

    result = {}

    for component, parser in parsers.items():
        tool_result = raw_data.get(component, {})

        if not tool_result.get("success"):
            result[component] = {
                "error": tool_result.get(
                    "error", "Information unavailable"
                )
            }
            continue

        try:
            result[component] = parser(
                tool_result.get("output", "")
            )

        except (ValueError, TypeError, IndexError):
            result[component] = {
                "error": f"Unable to parse {component} information"
            }

    result["motherboard"] = {
        "manufacturer": "Unavailable",
        "model": "Unavailable",
        "version": "Unavailable",
        "bios_vendor": "Unavailable",
        "bios_version": "Unavailable",
        "bios_date": "Unavailable",
    }

    result["system"] = {
        "manufacturer": "Unknown",
        "model": "Unknown",
    }

    result["source"] = "Linux"

    result["environment"] = {
        "platform": "Linux on WSL2",
        "note": (
            "Hardware information represents resources visible "
            "inside WSL2 and may differ from physical laptop specifications."
        ),
    }

    return result
