# main.py
from parser import parser
import sys

def main():
    print("Enter Java code (multi-line supported).")
    print("Type 'END' on a new line when done, or 'exit' to quit.\n")

    while True:
        lines = []
        print("Enter Java code block (end with 'END'):")

        while True:
            try:
                line = input()
            except EOFError:
                line = "END"
            if line.strip().lower() == "exit":
                sys.exit(0)
            if line.strip() == "END":
                break
            lines.append(line)

        code = "\n".join(lines).strip()
        if not code:
            continue

        print("\n--- Parsing Result ---")
        try:
            parser.parse(code)
        except Exception as e:
            print(f"Parsing failed: {e}")
        print("----------------------\n")

if __name__ == "__main__":
    main()
