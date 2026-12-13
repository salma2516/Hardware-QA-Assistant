
from tools.hardware import collect_hardware
from core.parser import parse_hardware
from core.session import Session
from agent import answer_question


def main():
    print("\n======================================")
    print("       LINUX HARDWARE Q&A ASSISTANT")
    print("======================================")

    print("\nCollecting hardware information...")

    try:
        # Step 1: Collect hardware information
        raw_data = collect_hardware()

        # Step 2: Parse raw hardware data
        hardware = parse_hardware(raw_data)

        # Step 3: Check the collection source
        source = hardware.get("source", "Unknown")
        print(f"\nHardware source: {source}")

    except Exception as error:
        print(f"\nError collecting hardware information: {error}")
        return

    # Step 4: Initialize conversation memory
    session = Session()

    print("\nHardware information collected successfully!")

    print("\nAvailable topics:")
    print("- CPU / Processor")
    print("- RAM / Memory")
    print("- Storage / SSD")
    print("- GPU / Graphics")
    print("- Motherboard / BIOS")
    print("- Laptop information")
    print("- Complete hardware summary")

    print("\nType 'exit' to quit.\n")

    # Step 5: Interactive question-answering loop
    while True:
        try:
            question = input("You: ").strip()

            if question.lower() in ["exit", "quit", "bye"]:
                print("\nAssistant: Goodbye! Have a great day.")
                break

            if not question:
                continue

            # Step 6: Generate an answer
            answer = answer_question(
                question,
                hardware,
                session
            )

            print("\nAssistant:")
            print(answer)
            print()

        except KeyboardInterrupt:
            print("\n\nAssistant: Session interrupted. Goodbye!")
            break

        except EOFError:
            print("\n\nAssistant: Session ended. Goodbye!")
            break

        except Exception as error:
            print(f"\nAssistant: An unexpected error occurred: {error}\n")


if __name__ == "__main__":
    main()
