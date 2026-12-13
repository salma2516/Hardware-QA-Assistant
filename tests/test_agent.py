
from agent import detect_intent, answer_question
from core.session import Session


def sample_hardware():
    return {
        "cpu": {
            "model": "Intel Core i5-12450H",
            "architecture": "x86_64",
            "logical_cpus": 12,
            "cores_per_socket": 6,
            "threads_per_core": 2,
        },
        "memory": {
            "total_gb": 7.61,
            "available_gb": 7.07,
        },
        "storage": {
            "devices": [],
        },
        "gpu": {
            "devices": [],
        },
        "motherboard": {
            "manufacturer": "Unavailable",
            "model": "Unavailable",
            "version": "Unavailable",
            "bios_vendor": "Unavailable",
            "bios_version": "Unavailable",
            "bios_date": "Unavailable",
        },
    }


def test_detect_cpu_intent():
    assert detect_intent("What processor do I have?") == "cpu"


def test_detect_memory_intent():
    assert detect_intent("How much RAM is available?") == "memory"


def test_detect_motherboard_intent():
    assert detect_intent("What is my motherboard model?") == "motherboard"


def test_unknown_question():
    assert detect_intent("What is my internet speed?") == "unknown"


def test_cpu_answer():
    result = answer_question(
        "What processor do I have?",
        sample_hardware()
    )

    assert "Intel Core i5-12450H" in result


def test_follow_up_question():
    session = Session()
    hardware = sample_hardware()

    answer_question("What processor do I have?", hardware, session)

    result = answer_question(
        "How many cores does it have?",
        hardware,
        session
    )

    assert "Physical cores per socket: 6" in result


def test_motherboard_answer():
    result = answer_question(
        "What is my motherboard model?",
        sample_hardware()
    )

    assert "Manufacturer: Unavailable" in result
