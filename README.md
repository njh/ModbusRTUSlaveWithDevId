# ModbusRTUSlaveWithDevId

[![Compile Examples](https://github.com/njh/ModbusRTUSlaveWithDevId/actions/workflows/compile-examples.yml/badge.svg)](https://github.com/njh/ModbusRTUSlaveWithDevId/actions/workflows/compile-examples.yml)
[![Arduino Lint](https://github.com/njh/ModbusRTUSlaveWithDevId/actions/workflows/arduino-lint.yml/badge.svg)](https://github.com/njh/ModbusRTUSlaveWithDevId/actions/workflows/arduino-lint.yml)

An Arduino library for a Modbus RTU slave (server) that adds support for **Read Device Identification** (function code 43 / MEI type 14).

It is based on [ModbusRTUSlave](https://github.com/CMB27/ModbusRTUSlave) by C. M. Bulliner. It works the same way and supports the same function codes: 1, 2, 3, 4, 5, 6, 15 and 16. The constructor and the `configure…()`, `setResponseDelay()`, `begin()` and `poll()` methods are the same too. This library adds function code 43 and the methods that set the identification text.

To learn how to use the library apart from device identification, see the [ModbusRTUSlave README](https://github.com/CMB27/ModbusRTUSlave#readme). It covers how to connect an RS-485 transceiver, which serial configurations are supported, and the other methods.


## Read Device Identification

Read Device Identification lets a Modbus master ask a device what it is: who made it, its product code and its version. A device can also give a URL, a product name, a model name and an application name. Modbus tools and SCADA systems can use this to identify the devices on a bus.

Each piece of text is called an *object*. This library supports the Basic and Regular objects:

| Object ID | Name                | Category | Set with                          |
| :-------: | :------------------ | :------- | :-------------------------------- |
| `0x00`    | VendorName          | Basic    | `configureDeviceIdentification()` |
| `0x01`    | ProductCode         | Basic    | `configureDeviceIdentification()` |
| `0x02`    | MajorMinorRevision  | Basic    | `configureDeviceIdentification()` |
| `0x03`    | VendorUrl           | Regular  | `setVendorUrl()`                  |
| `0x04`    | ProductName         | Regular  | `setProductName()`                |
| `0x05`    | ModelName           | Regular  | `setModelName()`                  |
| `0x06`    | UserApplicationName | Regular  | `setApplicationName()`            |

```C++
#include <ModbusRTUSlaveWithDevId.h>

ModbusRTUSlaveWithDevId modbus(Serial);

void setup() {
  modbus.configureDeviceIdentification(F("Example Vendor"), F("EX-1"), F("1.0.0"));
  modbus.setProductName(F("Example Product"));

  Serial.begin(9600);
  modbus.begin(1, 9600);
}

void loop() {
  modbus.poll();
}
```

Things to know:
- The text is kept in flash memory, so each string must be wrapped in `F("...")`. A plain string won't compile. The library only stores a pointer to each object.
- Until `configureDeviceIdentification()` is called, function code 43 is answered with exception 01 (Illegal Function), the same as in ModbusRTUSlave.
- Regular objects that haven't been set are left out of the response. A request for one of them on its own is answered with exception 02 (Illegal Data Address).
- Each object can be up to 244 characters long. Longer text is cut off at 244 characters.
- If the objects don't all fit in one response, the library splits them across several responses using the "More Follows" field, and the master asks for the rest.
- Extended objects (`0x80`–`0xFF`) are not supported. A request for the Extended category gets the Regular objects.
- The conformity level is `0x82` (Regular) if any Regular object is set, and `0x81` (Basic) if not.

The full details are in section 6.21 of the Modbus Application Protocol Specification, available from [modbus.org](https://modbus.org/specs.php).


## Methods

These are in addition to the [ModbusRTUSlave methods](https://github.com/CMB27/ModbusRTUSlave#methods). To use the ModbusRTUSlave examples, change `ModbusRTUSlave` to `ModbusRTUSlaveWithDevId`.

### configureDeviceIdentification()

Sets the three Basic objects and turns on Read Device Identification. The Modbus specification requires these three objects.

#### Syntax
`modbus.configureDeviceIdentification(vendorName, productCode, version)`

#### Parameters
- `modbus`: a `ModbusRTUSlaveWithDevId` object.
- `vendorName`: the name of the maker (VendorName).
- `productCode`: the product code (ProductCode).
- `version`: the version of the product or its firmware, for example `F("1.2.0")` (MajorMinorRevision).

Allowed data types: strings wrapped in `F()`.

### setVendorUrl(), setProductName(), setModelName() and setApplicationName()

Set the optional Regular objects.

#### Syntax
- `modbus.setVendorUrl(url)`
- `modbus.setProductName(productName)`
- `modbus.setModelName(modelName)`
- `modbus.setApplicationName(applicationName)`

#### Parameters
- `modbus`: a `ModbusRTUSlaveWithDevId` object.
- `url`, `productName`, `modelName`, `applicationName`: the text for that object. Allowed data types: strings wrapped in `F()`.


## Examples

- [ModbusFakeTemperature](examples/ModbusFakeTemperature/ModbusFakeTemperature.ino): a pretend temperature sensor on the USB serial port. It needs no extra hardware, so it's the quickest way to try the library with the Python scripts (see below). Input register 0 holds the temperature in tenths of a degree.
- [ModbusRTUSlaveWithDevIdExample](examples/ModbusRTUSlaveWithDevIdExample): ModbusRTUSlave's example with device identification added. It uses an RS-485 transceiver, buttons, potentiometers and LEDs. Its [README](examples/ModbusRTUSlaveWithDevIdExample/README.md) shows the circuit.


## Testing from a computer

The [`scripts`](scripts) folder has two Python scripts for talking to a sketch from a computer:
- [`modbus_scan.py`](scripts/modbus_scan.py) scans a Modbus RTU bus, and prints the device identification of every unit that answers. This should work for any modbus device that support device identification.
- [`modbus_read_temperature.py`](scripts/modbus_read_temperature.py) reads the vendor name, product code, version and temperature from the ModbusFakeTemperature example.

They need Python 3 and [pymodbus](https://github.com/pymodbus-dev/pymodbus) 3.10 or later:

```bash
pip install "pymodbus[serial]>=3.10"
```

```bash
./scripts/modbus_scan.py --port /dev/cu.usbmodem1101
```

Opening an Arduino UNO's USB serial port resets the board, so both scripts wait 2 seconds for the sketch to start. Change this with `--reset-delay`. Set `--baud` to match the sketch; the default is 9600. For `modbus_scan.py`, set `--first` and `--last` to choose which unit IDs to scan; the default is 1 to 16. Run either script with `--help` to see the other options.


## Installation

Install the library from the Arduino IDE's Library Manager by searching for **ModbusRTUSlaveWithDevId**. It depends on [ModbusADU](https://github.com/CMB27/ModbusADU), [ModbusRTUComm](https://github.com/CMB27/ModbusRTUComm) and [ModbusSlaveLogic](https://github.com/CMB27/ModbusSlaveLogic), also by C. M. Bulliner. The Library Manager offers to install them too.


## Why a separate library?

ModbusRTUSlave doesn't support function code 43, and there is no way to add a function code to it from outside. This library is built from the same three libraries as ModbusRTUSlave. It copies ModbusRTUSlave's short `begin()` and `poll()` methods and adds function code 43 to `poll()`.


## Compatibility

This library has been tested on an Arduino Uno R3. It uses the same serial code as ModbusRTUSlave (from ModbusRTUComm), so it should work on the boards in [ModbusRTUSlave's compatibility list](https://github.com/CMB27/ModbusRTUSlave#compatibility).


## License

MIT. ModbusRTUSlave is copyright C. M. Bulliner, and the additions are copyright Nicholas Humfrey. See [LICENSE](LICENSE).
