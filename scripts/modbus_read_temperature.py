#!/usr/bin/env python3
"""Read the device identification and temperature from an Arduino running
the ModbusFakeTemperature example.

The script reads the three Basic device identification objects: the vendor
name, product code and version. modbus_scan.py reads all of the objects.

The sketch keeps the temperature in input register 0, in tenths of a degree C.

Opening an Arduino's USB serial port resets the board, so the script waits
2 seconds before sending anything. Change this with --reset-delay.

Needs pymodbus 3.10 or later:
    pip install "pymodbus[serial]>=3.10"

Usage:
    ./modbus_read_temperature.py --port /dev/ttyACM0
    ./modbus_read_temperature.py --port /dev/ttyACM0 --watch 2
"""

import argparse
import sys
import time

from pymodbus.client import ModbusSerialClient
from pymodbus.constants import DeviceInformation
from pymodbus.exceptions import ModbusException

TEMPERATURE_REGISTER = 0


def print_device_info(client, unit):
    """Print the vendor name, product code and version of the device."""
    result = client.read_device_information(read_code=DeviceInformation.BASIC, device_id=unit)
    if result.isError():
        sys.exit(f"Reading the device identification failed: {result}")
    # result.information is a dictionary of object ID -> text (as bytes)
    print(f"Vendor name:  {result.information[0x00].decode()}")
    print(f"Product code: {result.information[0x01].decode()}")
    print(f"Version:      {result.information[0x02].decode()}")


def read_temperature(client, unit):
    """Return the temperature in degrees C."""
    result = client.read_input_registers(TEMPERATURE_REGISTER, count=1, device_id=unit)
    if result.isError():
        sys.exit(f"Reading the temperature failed: {result}")
    # The register holds a signed 16-bit number, in tenths of a degree
    tenths = client.convert_from_registers(result.registers, data_type=client.DATATYPE.INT16)
    return tenths / 10


def main():
    parser = argparse.ArgumentParser(
        description="Read the device identification and temperature from the "
                    "ModbusFakeTemperature example.")
    parser.add_argument("--port", required=True,
                        help="serial port, for example /dev/ttyACM0, /dev/cu.usbmodem1101 or COM3")
    parser.add_argument("--baud", type=int, default=9600, help="baud rate (default 9600)")
    parser.add_argument("--unit", type=int, default=1, help="unit ID (default 1)")
    parser.add_argument("--reset-delay", type=float, default=2, metavar="SECONDS",
                        help="seconds to wait after opening the port, for boards that reset (default 2)")
    parser.add_argument("--watch", type=float, metavar="SECONDS",
                        help="keep reading the temperature at this interval, until Ctrl+C is pressed")
    args = parser.parse_args()

    client = ModbusSerialClient(args.port, baudrate=args.baud, timeout=1)
    if not client.connect():
        sys.exit(f"Could not open {args.port}")
    time.sleep(args.reset_delay)

    try:
        print_device_info(client, args.unit)
        while True:
            print(f"Temperature:  {read_temperature(client, args.unit):.1f} °C")
            if not args.watch:
                break
            time.sleep(args.watch)
    except ModbusException as e:
        sys.exit(str(e))
    except KeyboardInterrupt:
        pass   # Ctrl+C stops --watch
    client.close()


if __name__ == "__main__":
    main()
