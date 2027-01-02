"""Checks that the parts of this project still agree with each other. Changes nothing.

    python tools/check.py

1. KiCad's rule checks (DRC and ERC) report no errors, and the board matches the schematic.
2. The firmware uses the pins that the schematic connects.
3. docs/bom.csv lists the same parts as the schematic.
4. The button and wheel logic passes its tests (needs a C compiler; skipped without one).

Needs KiCad 10. Set KICAD_CLI if kicad-cli isn't on the PATH or in its usual folder.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "GAMING-MOUSE-V1"
DTS = ROOT / "firmware/boards/custom/gaming_mouse_v1/gaming_mouse_v1.dts"

# Name in the firmware's board file -> net name in the schematic
GPIO_NETS = {
    "mouse1": "Mouse_1", "mouse2": "Mouse_2", "mouse3": "Mouse_3", "mouse4": "Mouse_4",
    "dpi": "DPI", "scroll_click": "Scroll_Click",
    "enc-a": "Encoder_1", "enc-b": "Encoder_2",
    "sensor-ncs": "nCS", "sensor-nreset": "NRESET", "sensor-motion": "MOTION",
    "SPIM_SCK": "SCLK", "SPIM_MOSI": "MOSI", "SPIM_MISO": "MISO",
}


def find_kicad():
    found = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli")
    usual = Path(r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe")
    if not found and usual.exists():
        found = str(usual)
    if not found:
        sys.exit("kicad-cli not found. Install KiCad 10 or set KICAD_CLI.")
    return found


def violations(report):
    groups = [report.get(k, []) for k in ("violations", "unconnected_items", "schematic_parity")]
    groups += [sheet["violations"] for sheet in report.get("sheets", [])]
    return [item for group in groups for item in group]


def run_kicad(command):
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        sys.exit(f"KiCad failed: {done.stderr or done.stdout}")


def export_netlist(kicad, out):
    file = out / "net.xml"
    run_kicad([kicad, "sch", "export", "netlist", "--format", "kicadxml",
               "-o", file, ROOT / f"{NAME}.kicad_sch"])
    return ET.parse(file).getroot()


def rule_check(kicad, out, kind):
    sch = kind == "erc"
    report = out / f"{kind}.json"
    command = [kicad, "sch" if sch else "pcb", kind, "--severity-all", "--format", "json"]
    command += ["-o", report, ROOT / f"{NAME}.kicad_{'sch' if sch else 'pcb'}"]
    if not sch:
        command.insert(3, "--schematic-parity")
    run_kicad(command)
    found = violations(json.loads(report.read_text(encoding="utf-8")))
    errors = [item["description"] for item in found if item["severity"] == "error"]
    print(f"{kind.upper()}: {len(errors)} errors, {len(found) - len(errors)} warnings")
    return [f"{kind.upper()}: {text}" for text in errors]


def firmware_pins(text):
    """{name: 'P0.19'} for every pin in the board file."""
    pins = {}
    for name, body in re.findall(r"(\w+): \1 \{\s*gpios = <&gpio([^>]*)>", text):
        port, pin = body.split()[:2]
        pins[name] = f"P{port}.{int(pin):02}"
    for name, port, pin in re.findall(r"([\w-]+)-gpios = <&gpio(\d) (\d+)", text):
        pins[name] = f"P{port}.{int(pin):02}"
    for name, port, pin in re.findall(r"NRF_PSEL\((\w+), (\d), (\d+)\)", text):
        pin = f"P{port}.{int(pin):02}"
        if pins.setdefault(name, pin) != pin:
            pins[name] = "two different pins"
    return pins


def check_pins(netlist):
    connected = {}
    for net in netlist.iter("net"):
        for node in net.iter("node"):
            pin = re.match(r"P\d\.\d\d", node.get("pinfunction") or "")
            if node.get("ref") == "U4" and pin:
                connected[pin.group()] = net.get("name").rsplit("/", 1)[-1]
    pins = firmware_pins(DTS.read_text(encoding="utf-8"))
    problems = [
        f"Pins: {name} is {pins.get(name, 'missing')} in the firmware, "
        f"but that pin is connected to {connected.get(pins.get(name), 'nothing')}, not {net}"
        for name, net in GPIO_NETS.items()
        if connected.get(pins.get(name)) != net
    ]
    problems += [f"Pins: {name} is not in this script's list" for name in pins.keys() - GPIO_NETS.keys()]
    print(f"Pins: {len(GPIO_NETS)} checked, {len(problems)} wrong")
    return problems


def expand(refs):
    """'C1-C3,C7' -> ['C1', 'C2', 'C3', 'C7']"""
    for part in refs.split(","):
        first, _, last = part.partition("-")
        begin = re.fullmatch(r"\s*([A-Z]+)(\d+)", first)
        end = re.fullmatch(r"([A-Z]+)(\d+)\s*", last) if last else begin
        if not begin or not end or begin[1] != end[1]:
            raise ValueError(f"can't read the reference {refs!r}")
        letters, start, end = begin[1], begin[2], end[2]
        yield from (f"{letters}{n}" for n in range(int(start), int(end) + 1))


def check_bom(netlist):
    def skipped(part):
        names = {p.get("name") for p in part.iter("property")}
        return "exclude_from_bom" in names

    schematic = {
        part.get("ref"): (part.findtext("value"), part.findtext("footprint"))
        for part in netlist.iter("comp") if not skipped(part)
    }
    with open(ROOT / "docs/bom.csv", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    listed, problems = {}, []
    for number, row in enumerate(rows, start=2):  # Line 1 is the heading.
        try:
            refs = list(expand(row["Reference"] or ""))
        except ValueError as error:
            problems.append(f"Parts list: line {number}, {error}")
            continue
        if (row["Quantity"] or "").strip() != str(len(refs)):
            problems.append(f"Parts list: line {number} has {len(refs)} parts, not {row['Quantity']}")
        for ref in refs:
            if ref in listed:
                problems.append(f"Parts list: {ref} is listed twice")
            listed[ref] = (row["Value"], row["Footprint"])
    problems += [
        f"Parts list: {ref} is {listed.get(ref, 'missing')}, schematic has {schematic.get(ref, 'no such part')}"
        for ref in sorted(schematic.keys() | listed.keys())
        if schematic.get(ref) != listed.get(ref)
    ]
    print(f"Parts list: {len(listed)} parts checked, {len(problems)} differences")
    return problems


def check_logic(out):
    compiler = os.environ.get("CC") or next(filter(shutil.which, ("cc", "gcc", "clang")), None)
    if not compiler:
        print("Button and wheel logic: SKIPPED, no C compiler found")
        return []
    program = out / "input_test.exe"
    firmware = ROOT / "firmware"
    built = subprocess.run(
        [*compiler.split(), "-Wall", f"-I{firmware / 'src'}",
         str(firmware / "tests/test_input_logic.c"), "-o", str(program)],
        capture_output=True, text=True,
    )
    if built.returncode:
        return [f"Button and wheel logic: doesn't compile\n{built.stderr}"]
    result = subprocess.run([program], capture_output=True, text=True)
    print(f"Button and wheel logic: {result.stdout.strip()}")
    return ["Button and wheel logic: tests failed"] if result.returncode else []


def main():
    kicad = find_kicad()
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder)
        with ThreadPoolExecutor() as pool:  # KiCad takes a while to start, so run these together.
            drc = pool.submit(rule_check, kicad, out, "drc")
            erc = pool.submit(rule_check, kicad, out, "erc")
            netlist = pool.submit(export_netlist, kicad, out).result()
        problems = drc.result() + erc.result()
        problems += check_pins(netlist) + check_bom(netlist) + check_logic(out)
    for problem in problems:
        print("PROBLEM", problem)
    print("All checks passed" if not problems else f"{len(problems)} problems")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())
