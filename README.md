# GTW-08 Modbus gateway for Home Assistant

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=AlCalzone&repository=ha-gtw08-modbus&category=integration)
[![Open your Home Assistant instance and start setting up the integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=gtw08)

Connect a heat pump or boiler from the BDR Thermea group, sold under the Remeha, Brötje, De Dietrich and Baxi brands, to Home Assistant. The GTW-08 Modbus gateway plugs into the appliance's L-Bus and speaks Modbus RTU on RS-485. The integration's domain is `gtw08`.

It reads temperatures, status, energy counters and errors, and controls the heating zones.

> [!WARNING]
> The register map comes from the manufacturer's configuration manual 7854678 of September 2023. It has not been checked against a real appliance yet. Please report wrong or missing values, see [Reporting problems](#reporting-problems).

## Use cases

- Watch what the heat pump does. Flow and return temperatures, status, heat output and the coefficient of performance are live sensors.
- Track energy. The appliance counts the electricity it consumed and the heat it delivered, for heating, hot water and cooling. Both go straight into the Energy dashboard.
- Control the heating per room. Each heating zone is a thermostat with schedule, manual and off modes.
- Get told about trouble. Low water pressure, a needed reset, a due service and board error codes are sensors that automations can act on.

## Supported devices

Appliances with an L-Bus that take a GTW-08 Modbus gateway:

- heat pumps with an EHC control unit;
- gas and oil boilers with a CU-GH or CU-OH control unit;
- hybrid systems, and cascades of several appliances.

Zones driven by SCB expansion boards are supported too.

Appliances without an L-Bus connection can't take the GTW-08. The integration doesn't talk to the manufacturers' cloud services.

## Prerequisites

- Home Assistant 2026.11 or later.
- The GTW-08 Modbus gateway installed on the appliance's L-Bus.
- The gateway's Modbus terminals wired to an RS-485 adapter on the Home Assistant machine, or to an RS-485 to Ethernet converter.
- The gateway's settings:
  - The rotary dial sets the unit ID. Position 0 is unit 100, the default. Position F is unit 115.
  - DIP switches 1 and 2 set the baud rate. Both off is 9600, the default.
  - DIP switches 3 and 4 set the parity. Both off is none, the default.

The gateway's LED is green while it works normally. Red means it has no Modbus communication. Orange means it has no L-Bus communication with the appliance.

## Installation

The integration is not in the Marketplace catalog yet. Add this repository to the Marketplace as a custom repository:

1. Open the menu in the top right corner of the Marketplace (or of HACS) and choose **Custom repositories**.
2. Add `https://github.com/AlCalzone/ha-gtw08-modbus` with the type **Integration**.
3. Find **GTW-08 Modbus gateway**, download it, and restart Home Assistant.

Once the repository is in the catalog, the first badge at the top of this page opens it in your Marketplace.

## Configuration

1. Go to **Settings** > **Devices & services**, select **Add integration**, and choose **GTW-08 Modbus gateway**. The second badge at the top of this page does the same.
2. Choose how the gateway is connected:
   - **RS-485 adapter on this machine**: a USB to RS-485 adapter or a serial port.
   - **RS-485 to Ethernet converter, Modbus TCP**: a converter that translates Modbus RTU to Modbus TCP.
   - **RS-485 to Ethernet converter, transparent**: a converter that passes the RS-485 traffic through unchanged.
3. Fill in the settings below and select **Submit**.

The settings:

- **Serial port**: the RS-485 adapter the gateway is wired to.
- **Host**: the hostname or IP address of the RS-485 to Ethernet converter.
- **Port**: the TCP port of the converter.
- **Baud rate**: the baud rate set with DIP switches 1 and 2 on the gateway. The default is `9600`.
- **Parity**: the parity set with DIP switches 3 and 4 on the gateway. The default is none.
- **Unit ID**, under **More options**: 100 plus the position of the gateway's rotary dial. The default is `100`.

The integration reads the appliance's control boards before it creates the entry.

Home Assistant can share a Modbus connection between integrations. Another integration that already talks to the same serial port or converter shares the connection. Both have to use the same baud rate and parity.

### Reconfiguration

If the gateway moves to another serial port, converter or unit ID, update the settings without removing the integration:

1. Go to **Settings** > **Devices & services** and find the **GTW-08 Modbus gateway** integration.
2. Select the three-dot menu and choose **Reconfigure**.
3. Update the settings, then select **Submit**.

When the appliance reports a serial number, the integration accepts the new settings only if they lead to the same appliance.

Reconfiguration keeps the connection type. To switch, for example from an RS-485 adapter to an Ethernet converter, remove the integration entry and add it again.

## Entities

The appliance is one device. Each zone it serves gets its own device, such as **Zone 1**.

### Sensors

The appliance has these sensors. The flue gas temperature is only created for an appliance with a burner, and the heat pump temperatures only for one with a heat pump.

- **Outdoor temperature**, **Flow temperature**, **Return temperature**, **Flue gas temperature**, **Heat pump flow temperature**, **Heat pump return temperature** and **Hot water flow setpoint**.
- **Water pressure** of the primary circuit.
- **Status** and **Sub status**: what the appliance does, as its display shows it under AM012 and AM014.
- **Relative power**, **Heat output** and **Pump speed**. **System power request** is disabled by default.
- **Season**: winter, frost protection, summer neutral band or summer.
- **Coefficient of performance**, on heat pumps.
- **Energy consumed** and **Heat delivered**, in total and split by heating, hot water, cooling and backup.
- **Starts**, **Operating hours**, **Hours since service** and **Service notification**, as diagnostic sensors.
- **Hours on mains power**, **Operating hours since service**, **Starts since service** and the backup stage counters, as diagnostic sensors disabled by default.
- **Board error code** and **Board error type** for each control board, as diagnostic sensors. The error code is `0` while the board reports no error.
- **Cascade flow temperature**, **Cascade return temperature**, **Cascade state**, **Cascade producers** and **Cascade requested power**, when the appliance is part of a cascade.

Each zone has **Flow temperature**, **Flow temperature setpoint**, **Activity** and **Operating mode** sensors. A hot water zone shows **Hot water temperature** in place of the flow temperature. A heating zone also has a **Room temperature setpoint** sensor. The **Pump operating hours** and **Pump starts** sensors of each zone are disabled by default.

### Binary sensors

- **Heat pump**, **Pump**, **Central heating**, **Hot water** and **Cooling**: what runs right now.
- **Flame**, only on an appliance with a burner.
- **Backup stage 1**, **Backup stage 2** and **Hot water backup**, disabled by default.
- **Water pressure low**, **Reset needed**, **Service required** and **Error**: problems that need attention.
- **Remote control**: on while the gateway has taken over the heat demand. See [Remote control of the heat demand](#remote-control-of-the-heat-demand).

Each zone has a **Pump** binary sensor.

### Climate

Each zone that heats rooms is a thermostat:

- **Auto** follows the zone's time program.
- **Heat** holds the manual room temperature.
- **Off** keeps frost protection only.

Setting a temperature while the zone is on **Auto** switches it to **Heat**, so the zone holds the new temperature. A zone that is **Off** stays off and uses the temperature once it is switched to **Heat**. Along with a temperature, you can pass **Heat** or **Off** as the HVAC mode. **Auto** is refused there, because the time program ignores the manual temperature.

### Selects

Each zone without a thermostat, such as a hot water tank, has an **Operating mode** select: scheduling, manual or off.

### Numbers

**Heating curve gradient**, **Heating curve footpoint** and **Fixed flow temperature** of each zone that is not a hot water zone. The fixed flow temperature is disabled by default.

### Remote control of the heat demand

The gateway can take over the heat demand of the whole system. While it does, the appliance ignores its zones, and the zone thermostats have no effect. The **Remote control** binary sensor is on during that time.

## Actions

Both actions require an administrator.

### Request heat demand

The `gtw08.request_heat_demand` action takes over the heat demand. It sets the mode first, then the power and temperature, then the heat demand. If a step fails, it tries to hand the heat demand back to the zones. That can fail too, for example when the link to the gateway drops. Check that the **Remote control** binary sensor is off afterwards.

| Data attribute | Optional | Description |
| --- | --- | --- |
| `config_entry_id` | no | The gateway to control. |
| `mode` | no | `power`, `temperature` or `temperature_and_power`. |
| `heat_demand` | no | `heating`, `cooling` or `standby`. Standby switches the system off. |
| `power` | yes | The power in whole percent, from the system's minimum (0) to its maximum (100). Needed for the power modes, unless the demand is standby. |
| `temperature` | yes | The flow temperature in °C, from 0 to 90. Needed for the temperature modes, unless the demand is standby. |

### Stop remote control

The `gtw08.stop_remote_control` action hands the heat demand back to the zones.

| Data attribute | Optional | Description |
| --- | --- | --- |
| `config_entry_id` | no | The gateway to hand back. |

## Examples

### Lower the living room at night

This holds 17 °C from 22:30 and hands the zone back to its time program at 6:00.

```yaml
alias: "Living room night setback"
triggers:
  - trigger: time
    at: "22:30:00"
    id: night
  - trigger: time
    at: "06:00:00"
    id: morning
actions:
  - choose:
      - conditions:
          - condition: trigger
            id: night
        sequence:
          - action: climate.set_temperature
            target:
              entity_id: climate.gtw_08_ehc_04_zone_1
            data:
              temperature: 17
              hvac_mode: heat
      - conditions:
          - condition: trigger
            id: morning
        sequence:
          - action: climate.set_hvac_mode
            target:
              entity_id: climate.gtw_08_ehc_04_zone_1
            data:
              hvac_mode: auto
```

### Notify when the water pressure is low

```yaml
alias: "Heating water pressure low"
triggers:
  - trigger: state
    entity_id: binary_sensor.gtw_08_ehc_04_water_pressure_low
    to: "on"
actions:
  - action: persistent_notification.create
    data:
      message: "The heating's water pressure is low. Top up the installation."
```

## Data updates

The integration polls the appliance's measurements every 30 seconds, and the zone and remote control settings every minute. At 9600 baud, one poll takes a few seconds. The boards and zones are read once, when the integration loads. Reload it after adding a zone. A block or zone the gateway was still reading at startup is added with a reload as soon as it answers.

If one block of registers fails to read, only the entities from that block become unavailable.

## Known limitations

- The gateway documents no register for the room temperature, so the thermostats show no current temperature.
- The gateway documents no hot water temperature setpoint. Hot water zones have an operating mode select, but no thermostat.
- Zone numbers follow the gateway's zone list, which depends on the boards fitted. The manual's table 33 lists some registers of zones 7 to 12 at addresses that break the pattern of the other zones. The integration uses the pattern.
- The meaning of a board error code is in the appliance's service manual.
- The gateway has a fallback for when the controlling system stops writing, after a set period. The manual doesn't say whether reading counts as writing. If it doesn't, remote control of the heat demand may drop to that fallback on its own. The integration doesn't show or change the fallback settings.

## Troubleshooting

### Failed to connect

- Check the wiring: A to A, B to B, and a common ground.
- Check that the baud rate, parity and unit ID match the gateway's DIP switches and rotary dial.
- Check the gateway's LED. Red means it receives no Modbus traffic. Orange means it has lost the appliance.

### The gateway reports no appliance behind it

The gateway answers, but sees no control board on its L-Bus. Check the L-Bus cable between the gateway and the appliance, and that the appliance is powered.

### Some entities are unavailable right after setup

The gateway reads a value from the appliance the first time it is asked for it, and answers "not yet read" until then. Most entities fill in after the next poll.

A block or zone that still answers "not yet read" after setup is asked for less and less often, down to every 32nd poll, which is about every 16 minutes. The integration reloads as soon as it answers, and its entities appear then.

### Reporting problems

Open an [issue](https://github.com/AlCalzone/ha-gtw08-modbus/issues) and attach the diagnostics download from the integration's device page. It contains the raw registers the integration read, minus the serial number, host and serial port.

To see what the integration does, turn on debug logging:

```yaml
logger:
  logs:
    custom_components.gtw08: debug
```

## Removal

Removing the integration hands the heat demand back to the zones if remote control is on. If the gateway can't be reached at that moment, the appliance keeps ignoring its zones. Run the **Stop remote control** action before removing the integration to be sure.

1. Go to **Settings** > **Devices & services** and select **GTW-08 Modbus gateway**.
2. Select the three-dot menu next to the entry and choose **Delete**.
3. To remove the files too, open the integration in the Marketplace (or HACS), choose **Remove**, and restart Home Assistant.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md). The device library [gtw08-modbus](https://github.com/AlCalzone/gtw08-modbus) is vendored as `custom_components/gtw08/gtw08_modbus`, so the integration needs no package from PyPI.

## License

Apache License 2.0
