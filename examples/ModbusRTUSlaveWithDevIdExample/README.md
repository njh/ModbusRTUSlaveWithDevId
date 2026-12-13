# ModbusRTUSlaveWithDevIdExample
 
This example demonstrates how to setup and use the `ModbusRTUSlaveWithDevId` class, which adds Read Device Identification to the [ModbusRTUSlave](https://github.com/CMB27/ModbusRTUSlave) library.

> [!NOTE]  
> ModbusRTUMasterExample only uses the standard function codes, so it can't read the device identification.  
> To read it, connect a computer to the RS-485 bus with a USB to RS-485 adapter, and run [`modbus_scan.py`](../../scripts/modbus_scan.py) with `--baud 38400`.  
> On an Arduino Uno or Mega, the sketch uses `Serial`, so you can also scan it over USB with `--baud 38400`. Disconnect the transceiver from pins 0 and 1 first.  
