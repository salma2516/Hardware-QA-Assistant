from typing import Any

def detect_intent(question: str, last_topic: str | None = None) -> str:
    """Identify the hardware topic from a natural-language question."""

    question = question.lower().strip()

    # Motherboard and BIOS
    if any(word in question for word in [
        "motherboard", "mainboard", "baseboard", "bios"
    ]):
        return "motherboard"

    # CPU
    if any(word in question for word in [
        "cpu", "processor", "core", "thread"
    ]):
        return "cpu"

    # RAM
    if any(word in question for word in ["ram", "memory"]):
        return "memory"

    # Storage
    if any(word in question for word in [
        "storage", "disk", "ssd", "hard drive",
        "drive", "nvme", "sata"
    ]):
        return "storage"

    # GPU
    if any(word in question for word in [
        "gpu", "graphics", "graphics card"
    ]):
        return "gpu"

    # Laptop / system model
    if question in ["laptop", "computer", "system"]:
        return "laptop"

    if any(phrase in question for phrase in [
        "laptop model",
        "computer model",
        "system model",
        "what laptop",
        "which laptop",
        "laptop manufacturer",
        "laptop name",
    ]):
        return "laptop"

    # Complete hardware summary
    if any(word in question for word in [
        "all", "everything", "summary", "hardware"
    ]):
        return "all"

    # Follow-up questions
    follow_up_phrases = [
        "what about",
        "how many",
        "how much",
        "tell me more",
        "more details",
        "what is its",
        "what are its",
        "and its",
        "its ",
        "that ",
        "does it",
        "is it",
        "can i",
    ]

    if last_topic and any(
        phrase in question for phrase in follow_up_phrases
    ):
        return last_topic

    return "unknown"


def answer_question(
    question: str,
    hardware: dict[str, Any],
    session=None,
) -> str:
    """Answer hardware questions using collected hardware information."""

    question_lower = question.lower().strip()

    last_topic = session.get_last_topic() if session else None
    intent = detect_intent(question, last_topic)

    # ---------------- CPU ----------------
    if intent == "cpu":
        cpu = hardware.get("cpu", {})

        if "error" in cpu:
            return f"CPU information unavailable: {cpu['error']}"

        cores = cpu.get("cores_per_socket", "Unknown")
        logical = cpu.get("logical_cpus", "Unknown")
        threads = cpu.get("threads_per_core")

        if (
            "core" in question_lower
            and any(word in question_lower for word in [
                "how many", "number of", "physical"
            ])
        ):
            answer = (
                f"Physical cores per socket: {cores}\n"
                f"Logical processors: {logical}"
            )

        elif any(word in question_lower for word in [
            "how many logical",
            "logical processors",
            "logical cpu",
        ]):
            answer = (
                f"Your processor has {logical} logical processors."
            )

        elif any(word in question_lower for word in [
            "how many threads",
            "number of threads",
            "threads per core"
        ]):
            if threads is not None:
                answer = (
                    f"Your processor has {threads} threads per core."
                )
            else:
                answer = (
                    "Threads per core are not separately available "
                    "from the collected hardware information."
                )

        elif any(word in question_lower for word in [
            "processor name",
            "which processor",
            "what processor"
        ]):
            answer = f"Your processor is {cpu.get('model', 'Unknown')}."

        else:
            lines = [
                f"Processor: {cpu.get('model', 'Unknown')}",
                f"Physical cores: {cores}",
                f"Logical processors: {logical}",
            ]

            if threads is not None:
                lines.append(f"Threads per core: {threads}")

            architecture = cpu.get("architecture")

            if architecture and "unavailable" not in architecture.lower():
                lines.append(f"Architecture: {architecture}")

            answer = "\n".join(lines)

    # ---------------- MEMORY ----------------
    elif intent == "memory":
        memory = hardware.get("memory", {})

        if "error" in memory:
            return f"Memory information unavailable: {memory['error']}"

        total = memory.get("total_gb", "Unknown")
        available = memory.get("available_gb")
        manufacturer = memory.get("manufacturer", "Unknown")

        if any(phrase in question_lower for phrase in [
            "add more ram",
            "upgrade ram",
            "increase ram",
            "can i add",
            "upgrade my memory",
            "maximum ram",
            "ram slots",
            "memory slots",
        ]):
            maximum = memory.get("maximum_capacity_gb")

            if maximum is not None:
                answer = (
                    f"Installed RAM: {total} GB\n"
                    f"Maximum capacity reported by firmware: "
                    f"{maximum} GB\n"
                    "Your firmware currently reports no capacity "
                    "above the installed RAM. Confirm the laptop "
                    "manufacturer's service documentation before "
                    "making upgrade decisions."
                )
            else:
                answer = (
                    "The maximum supported RAM and upgradeable slots "
                    "could not be established from the collected data. "
                    "Check the laptop manufacturer's specifications."
                )

        elif (
            "available" in question_lower
            or "free ram" in question_lower
        ):
            if available is None:
                answer = (
                    "Available RAM was not collected. "
                    f"Your installed physical RAM is {total} GB."
                )
            else:
                answer = f"Available RAM: {available} GB."

        else:
            lines = [
                f"Installed physical RAM: {total} GB",
                f"Manufacturer: {manufacturer}",
            ]

            speeds = memory.get("reported_speeds", [])

            if speeds:
                lines.append(
                    "Windows-reported memory speed: "
                    + ", ".join(str(speed) for speed in speeds)
                )

            if available is not None:
                lines.append(f"Available RAM: {available} GB")

            answer = "\n".join(lines)

    # ---------------- STORAGE ----------------
    elif intent == "storage":
        storage = hardware.get("storage", {})

        if "error" in storage:
            return f"Storage information unavailable: {storage['error']}"

        devices = storage.get("devices", [])

        if not devices:
            return "No storage devices were detected."

        if any(word in question_lower for word in [
            "nvme", "sata", "ssd type", "is my ssd"
        ]):
            descriptions = []

            for device in devices:
                device_type = device.get("device_type", "Unknown")
                name = device.get("name", "Unknown")
                descriptions.append(f"{name}: {device_type}")

            answer = "Physical storage interface information:\n- "
            answer += "\n- ".join(descriptions)

        else:
            lines = ["Physical storage devices:"]

            for device in devices:
                lines.append(
                    f"- {device.get('name', 'Unknown')}\n"
                    f"  Capacity: {device.get('size', 'Unknown')}\n"
                    f"  Type: {device.get('device_type', 'Unknown')}"
                )

            answer = "\n".join(lines)

    # ---------------- GPU ----------------
    elif intent == "gpu":
        gpu = hardware.get("gpu", {})

        if "error" in gpu:
            return f"GPU information unavailable: {gpu['error']}"

        devices = gpu.get("devices", [])

        if not devices:
            return "No GPU was detected."

        lines = ["Graphics devices:"]

        for device in devices:
            lines.append(f"- {device}")

        for details in gpu.get("details", []):
            driver = details.get("driver_version")

            if driver and driver != "Unknown":
                lines.append(f"  Driver version: {driver}")

            ram = details.get("adapter_ram_reported_bytes")

            if ram:
                lines.append(
                    "  Windows-reported adapter memory: "
                    f"{round(ram / (1024 ** 3), 2)} GiB "
                    "(not necessarily dedicated VRAM)"
                )

        answer = "\n".join(lines)

    # ---------------- MOTHERBOARD ----------------
    elif intent == "motherboard":
        board = hardware.get("motherboard", {})

        if not board:
            return "Motherboard information is unavailable."

        answer = (
            f"Manufacturer: {board.get('manufacturer', 'Unavailable')}\n"
            f"Model: {board.get('model', 'Unavailable')}\n"
            f"Version: {board.get('version', 'Unavailable')}\n"
            f"BIOS vendor: {board.get('bios_vendor', 'Unavailable')}\n"
            f"BIOS version: {board.get('bios_version', 'Unavailable')}\n"
            f"BIOS date: {board.get('bios_date', 'Unavailable')}"
        )

    # ---------------- LAPTOP INFORMATION ----------------
    elif intent == "laptop":
        system = hardware.get("system", {})

        answer = (
            f"Manufacturer: {system.get('manufacturer', 'Unknown')}\n"
            f"Model: {system.get('model', 'Unknown')}"
        )

    # ---------------- COMPLETE SUMMARY ----------------
    elif intent == "all":
        topics = [
            "cpu",
            "memory",
            "storage",
            "gpu",
            "motherboard",
            "laptop",
        ]

        answers = [
            answer_question(topic, hardware, session=None)
            for topic in topics
        ]

        answer = "\n\n".join(answers)

    # ---------------- UNKNOWN ----------------
    else:
        return (
            "I couldn't identify that hardware question.\n"
            "Try asking about CPU, RAM, storage, GPU, "
            "motherboard, BIOS, laptop model, or all hardware."
        )

    # Update conversation memory after an individual answer.
    if session and intent != "all":
        session.update(intent, question)

    return answer
