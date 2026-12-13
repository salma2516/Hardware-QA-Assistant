
import json
import subprocess
from pathlib import Path
from typing import Any


# Predefined Linux commands. No user input can modify these commands.
ALLOWED_COMMANDS: dict[str, list[str]] = {
    "cpu": ["/usr/bin/lscpu"],
    "memory": ["/usr/bin/free", "-b"],
    "storage": [
        "/usr/bin/lsblk",
        "-J",
        "-o",
        "NAME,SIZE,TYPE,MODEL,ROTA,MOUNTPOINT,TRAN",
    ],
    "gpu": ["/usr/bin/lspci"],
}


# Fixed PowerShell script: collects physical laptop hardware.
# Natural-language user input is never inserted into this script.
WINDOWS_HARDWARE_SCRIPT = r"""
$cpu = Get-CimInstance Win32_Processor |
    Select-Object Name, NumberOfCores, NumberOfLogicalProcessors

$memory = Get-CimInstance Win32_PhysicalMemory |
    Select-Object Manufacturer, Capacity, Speed, PartNumber

$memoryArray = Get-CimInstance Win32_PhysicalMemoryArray |
    Select-Object MemoryDevices, MaxCapacity, MaxCapacityEx

$storage = Get-PhysicalDisk |
    Select-Object FriendlyName, MediaType, BusType, Size

$gpu = Get-CimInstance Win32_VideoController |
    Select-Object Name, DriverVersion, AdapterRAM

$motherboard = Get-CimInstance Win32_BaseBoard |
    Select-Object Manufacturer, Product, Version

$bios = Get-CimInstance Win32_BIOS |
    Select-Object Manufacturer, SMBIOSBIOSVersion, ReleaseDate

$system = Get-CimInstance Win32_ComputerSystem |
    Select-Object Manufacturer, Model

$result = [ordered]@{
    cpu = @($cpu)
    memory = @($memory)
    memory_array = @($memoryArray)
    storage = @($storage)
    gpu = @($gpu)
    motherboard = @($motherboard)
    bios = @($bios)
    system = @($system)
}

$result | ConvertTo-Json -Depth 5 -Compress
"""


def run_hardware_tool(tool_name: str) -> dict[str, Any]:
    """Execute an approved Linux hardware command safely."""

    if tool_name not in ALLOWED_COMMANDS:
        return {
            "success": False,
            "error": f"Tool '{tool_name}' is not allowed.",
        }

    command = ALLOWED_COMMANDS[tool_name]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            shell=False,
            check=False,
        )

        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr.strip()
                or f"{tool_name} command failed.",
            }

        return {
            "success": True,
            "tool": tool_name,
            "output": result.stdout.strip(),
        }

    except FileNotFoundError:
        return {
            "success": False,
            "error": f"Required command for {tool_name} was not found.",
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": f"The {tool_name} command timed out.",
        }

    except OSError as error:
        return {
            "success": False,
            "error": f"Unable to execute {tool_name}: {error}",
        }


def collect_windows_hardware() -> dict[str, Any]:
    """
    Collect physical hardware information through Windows CIM.

    Intended for Linux running inside WSL2.
    Uses a fixed PowerShell script and shell=False.
    """

    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                WINDOWS_HARDWARE_SCRIPT,
            ],
            capture_output=True,
            text=True,
            timeout=20,
            shell=False,
            check=False,
        )

        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr.strip()
                or "Windows hardware collection failed.",
            }

        output = result.stdout.strip()

        if not output:
            return {
                "success": False,
                "error": "Windows hardware collection returned no data.",
            }

        return {
            "success": True,
            "source": "Windows CIM",
            "output": json.loads(output),
        }

    except FileNotFoundError:
        return {
            "success": False,
            "error": "PowerShell is unavailable. Using Linux fallback.",
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Windows hardware collection timed out.",
        }

    except (OSError, json.JSONDecodeError) as error:
        return {
            "success": False,
            "error": f"Unable to collect Windows hardware: {error}",
        }


def collect_hardware() -> dict[str, Any]:
    """
    Collect hardware through Windows CIM and Linux tools.

    Windows CIM provides physical laptop specifications when available.
    Linux commands remain available as a fallback and comparison source.
    """

    hardware_data: dict[str, Any] = {}

    hardware_data["windows"] = collect_windows_hardware()

    for tool_name in ALLOWED_COMMANDS:
        hardware_data[tool_name] = run_hardware_tool(tool_name)

    return hardware_data


def collect_motherboard() -> dict[str, str]:
    """Read motherboard and BIOS information from Linux DMI files."""

    base_path = Path("/sys/class/dmi/id")

    fields = {
        "manufacturer": "board_vendor",
        "model": "board_name",
        "version": "board_version",
        "bios_vendor": "bios_vendor",
        "bios_version": "bios_version",
        "bios_date": "bios_date",
    }

    motherboard: dict[str, str] = {}

    for key, filename in fields.items():
        file_path = base_path / filename

        try:
            value = file_path.read_text(encoding="utf-8").strip()
            motherboard[key] = value if value else "Unavailable"

        except OSError:
            motherboard[key] = "Unavailable"

    return motherboard
