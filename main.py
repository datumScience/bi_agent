import sys

from agent import ask


def main() -> None:
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        print(f"\nQuestion: {question}\n")
        answer = ask(question)
        print(f"\n{answer}\n")
    else:
        print("BI Agent — ask questions about your CSV data.")
        print("Type 'quit' to exit.\n")
        while True:
            try:
                question = input("Ask > ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nGoodbye!")
                break

            if not question:
                continue
            if question.lower() in ("quit", "exit", "q"):
                print("Goodbye!")
                break

            print()
            answer = ask(question)
            print(f"\n{answer}\n")


if __name__ == "__main__":
    main()
