
from core.parser import (
    parse_cpu,
    parse_memory,
    parse_storage,
    parse_gpu,
)


def test_cpu_parser():
    output = """
Architecture: x86_64
CPU(s): 12
Model name: Intel Core i5-12450H
Core(s) per socket: 6
Thread(s) per core: 2
Vendor ID: GenuineIntel
"""

    result = parse_cpu(output)

    assert result["architecture"] == "x86_64"
    assert result["logical_cpus"] == 12
    assert result["cores_per_socket"] == 6
    assert result["threads_per_core"] == 2


def test_memory_parser():
    output = (
        "total used free shared buff/cache available\n"
        "8000000000 1000000000 6000000000 0 1000000000 7000000000\n"
    )

    result = parse_memory(output)

    assert result["total_bytes"] == 8000000000
    assert result["available_bytes"] == 7000000000


def test_storage_parser():
    output = """
    {
        "blockdevices": [
            {
                "name": "sda",
                "size": "100G",
                "type": "disk"
            }
        ]
    }
    """

    result = parse_storage(output)

    assert result["device_count"] == 1
    assert result["devices"][0]["name"] == "sda"


def test_gpu_parser():
    output = """
    00:02.0 VGA compatible controller: Intel Corporation
    01:00.0 3D controller: NVIDIA Corporation
    """

    result = parse_gpu(output)

    assert result["device_count"] == 2
