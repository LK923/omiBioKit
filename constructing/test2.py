import re
from pathlib import Path


def main():
    path = Path("constructing/response.txt")
    with open(path, "r") as f:
        text = f.read()
    match: re.Match = re.search(
        r"STATUS\s*=\s*(\S+)", text, flags=re.I
    )
    print(match.group(1))


if __name__ == "__main__":
    main()
