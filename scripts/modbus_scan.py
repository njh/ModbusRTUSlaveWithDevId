#!/usr/bin/env python3
"""Scan a Modbus RTU bus and print the device identification of each unit.

Each unit ID in the range is sent a Read Device Identification request
(function code 43 / MEI type 14). Units that don't answer are skipped.

Opening an Arduino's USB serial port resets the board, so the script waits
2 seconds before sending anything. Change this with --reset-delay.

Needs pymodbus 3.10 or later:
    pip install "pymodbus[serial]>=3.10"

Usage:
    ./modbus_scan.py --port /dev/ttyACM0
    ./modbus_scan.py --port COM3 --baud 19200 --last 32
"""

import argparse
import logging
import sys
import time

from pymodbus.client import ModbusSerialClient
from pymodbus.constants import DeviceInformation, MoreData
from pymodbus.exceptions import ModbusException

OBJECT_NAMES = {
    0x00: "VendorName",
    0x01: "ProductCode",
    0x02: "MajorMinorRevision",
    0x03: "VendorUrl",
    0x04: "ProductName",
    0x05: "ModelName",
    0x06: "UserApplicationName",
}

EXCEPTION_NAMES = {1: "illegal function", 2: "illegal data address", 3: "illegal data value"}


def print_device_info(client, unit):
    """Read and print all the identification objects of one unit.

    Raises ModbusException if the unit doesn't answer.
    """
    objects = {}
    object_id = 0x00
    while True:
        result = client.read_device_information(
            read_code=DeviceInformation.EXTENDED, object_id=object_id, device_id=unit)
        if result.isError():
            code = result.exception_code
            print(f"Unit {unit}: no device identification "
                  f"(exception {code}: {EXCEPTION_NAMES.get(code, 'unknown')})")
            return
        objects.update(result.information)
        # If the objects don't fit in one response, ask for the rest
        if result.more_follows != MoreData.KEEP_READING:
            break
        object_id = result.next_object_id

    print(f"Unit {unit} (conformity level 0x{result.conformity:02X})")
    for object_id, value in sorted(objects.items()):
        name = OBJECT_NAMES.get(object_id, f"Object 0x{object_id:02X}")
        print(f"  {name:20} {value.decode('ascii', errors='replace')}")


def main():
    parser = argparse.ArgumentParser(
        description="Scan a Modbus RTU bus and print the device identification of each unit.")
    parser.add_argument("--port", required=True,
                        help="serial port, for example /dev/ttyACM0, /dev/cu.usbmodem1101 or COM3")
    parser.add_argument("--baud", type=int, default=9600, help="baud rate (default 9600)")
    parser.add_argument("--first", type=int, default=1, help="first unit ID to scan (default 1)")
    parser.add_argument("--last", type=int, default=16, help="last unit ID to scan (default 16)")
    parser.add_argument("--timeout", type=float, default=0.5,
                        help="seconds to wait for each unit to answer (default 0.5)")
    parser.add_argument("--reset-delay", type=float, default=2, metavar="SECONDS",
                        help="seconds to wait after opening the port, for boards that reset (default 2)")
    args = parser.parse_args()
    if not 1 <= args.first <= args.last <= 247:
        parser.error("unit IDs must be from 1 to 247, and --first can't be more than --last")

    # Units that don't answer are expected while scanning, so don't log each one
    logging.getLogger("pymodbus.logging").disabled = True

    client = ModbusSerialClient(args.port, baudrate=args.baud, timeout=args.timeout, retries=0)
    if not client.connect():
        sys.exit(f"Could not open {args.port}")
    time.sleep(args.reset_delay)

    print(f"Scanning units {args.first} to {args.last} on {args.port} at {args.baud} baud...")
    found = 0
    for unit in range(args.first, args.last + 1):
        try:
            print_device_info(client, unit)
            found += 1
        except ModbusException:
            pass   # no answer, so there's no unit with this ID
    client.close()
    print(f"{found} unit(s) answered")


if __name__ == "__main__":
    main()
