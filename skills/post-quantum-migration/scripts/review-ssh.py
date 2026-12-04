"""Check two trusted, standalone OpenSSH client configs without connecting."""
import argparse
import difflib
import pathlib
import re
import subprocess
import sys

HYBRID = "mlkem768x25519-sha256"

def effective(path, host):
    return subprocess.check_output(
        ["ssh", "-F", path, "-G", "--", host], text=True, stderr=None
    ).splitlines()

def prefer_hybrid(lines):
    expected = []
    for line in lines:
        if line.startswith("kexalgorithms "):
            groups = line.split()[1].split(",")
            line = "kexalgorithms " + ",".join([HYBRID] + [g for g in groups if g != HYBRID])
        expected.append(line)
    return expected

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "target", "control"):
        parser.add_argument(name)
    args = parser.parse_args()
    if args.target == args.control:
        parser.error("Choose a distinct control host.")
    for name in (args.before, args.after):
        for line in pathlib.Path(name).read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and not re.fullmatch(
                r"(Host|User|KexAlgorithms|Port|ServerAliveInterval)\s+[A-Za-z0-9.*@,_ !+-]+",
                line, re.IGNORECASE,
            ):
                parser.error("Expected a standalone fixture with literal Host, User, Port, "
                             "ServerAliveInterval and KexAlgorithms directives only.")
    valid = True
    for host, is_target in [(args.target, True), (args.control, False)]:
        original = effective(args.before, host)
        expected = prefer_hybrid(original) if is_target else original
        actual = effective(args.after, host)
        if actual == expected:
            print(f"PASS {host}")
        else:
            valid = False
            print(f"FAIL {host}")
            print("\n".join(difflib.unified_diff(expected, actual, "expected", "observed", n=0, lineterm="")))
    return 0 if valid else 1

if __name__ == "__main__":
    sys.exit(main())
