# Hardware Q&A Assistant for Your Linux Laptop

A Python-based command-line assistant that collects physical laptop hardware information and answers questions about CPU, RAM, storage, GPU, motherboard, BIOS, and system details.

The application runs in Ubuntu on WSL2 and uses Windows CIM through PowerShell to retrieve physical laptop specifications. It also supports Linux hardware information commands as a fallback.

## Features

- Detects CPU model, physical cores, and logical processors.
- Reports installed physical RAM and manufacturer.
- Identifies physical storage devices, capacity, and device type.
- Detects graphics devices and driver information.
- Retrieves motherboard and BIOS details.
- Provides a complete laptop hardware summary.
- Answers natural-language questions using rule-based intent matching.
- Supports contextual follow-up questions through session history.
- Uses Linux hardware commands when Windows CIM information is unavailable.
- Includes automated tests using pytest.

## Technology Stack

- Python
- Linux command-line utilities: `lscpu`, `free`, `lsblk`, `lspci`
- Windows PowerShell and CIM
- Windows Management Instrumentation (WMI)
- Windows Subsystem for Linux 2 (WSL2)
- pytest

## Project Structure

hardware-qa-assistant/
├── src/
│   ├── core/
│   │   ├── parser.py
│   │   └── session.py
│   ├── tools/
│   │   └── hardware.py
│   ├── agent.py
│   └── main.py
├── tests/
│   ├── test_agent.py
│   ├── test_hardware.py
│   └── test_parser.py
├── .gitignore
├── README.md
└── requirements.txt

## How It Works

1. **Hardware Collection:** Executes approved Linux commands and a fixed PowerShell CIM query to collect hardware information.
2. **Hardware Parsing:** Converts collected information into structured Python dictionaries.
3. **Question Understanding:** Identifies the user's question using rule-based keyword and intent matching.
4. **Context Management:** Maintains conversation history to understand follow-up questions.
5. **Response Generation:** Retrieves relevant hardware information and displays an answer through the command-line interface.

## Installation

### 1. Clone the Repository

git clone https://github.com/salma2516/hardware-qa-assistant.git
cd hardware-qa-assistant

### 2. Create a Virtual Environment

python3 -m venv venv

### 3. Activate the Virtual Environment

source venv/bin/activate

### 4. Install Dependencies

pip install -r requirements.txt


## Run the Assistant

Execute the following command from the project root directory:


PYTHONPATH=src python src/main.py


## Example Questions

You can ask the assistant questions such as:

- What processor does my laptop have?
- How many physical cores does my CPU have?
- How many logical processors are available?
- How much RAM is installed?
- Who is the RAM manufacturer?
- What type of storage does my laptop use?
- Tell me about my GPU.
- What is my motherboard model?
- Show my BIOS information.
- Give me a complete hardware summary.

## Run Automated Tests

Run the test suite using:

PYTHONPATH=src pytest -q


The project currently includes **15 automated tests** covering hardware collection, hardware parsing, and question-answering functionality.

## Hardware Information and Limitations

- Windows CIM retrieves physical laptop specifications when running in WSL2.
- Linux hardware commands provide a fallback when Windows CIM information is unavailable.
- Some hardware fields may be unavailable depending on operating-system permissions and hardware reporting.
- Windows-reported graphics adapter memory is not necessarily dedicated VRAM.
- Available RAM and real-time resource usage are not currently included in the hardware collection.
- The assistant currently uses rule-based question and intent matching. It does not use an external LLM.

## Future Improvements

- Add support for more hardware-related questions.
- Improve hardware information normalization.
- Extend compatibility to additional Linux distributions.
- Introduce optional LLM-based question understanding.
- Expand automated test coverage.
- Add more detailed hardware diagnostics.

## Testing Status

- Automated tests: 15 passed.
- Hardware collection: Tested in Ubuntu on WSL2.
- Windows physical hardware detection: Implemented using PowerShell CIM.
- Linux hardware fallback: Implemented.

## License

This project was developed as part of a technical assignment. Add an appropriate open-source license if required by the project submission guidelines.