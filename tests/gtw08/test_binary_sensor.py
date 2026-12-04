"""Tests for the GTW-08 binary sensor platform."""

from unittest.mock import MagicMock, PropertyMock, patch

from modbus_connection import IllegalDataAddressError
from modbus_connection.mock import MockModbusUnit
import pytest
from pytest_homeassistant.common import MockConfigEntry, snapshot_platform
from syrupy.assertion import SnapshotAssertion

from custom_components.gtw08.gtw08_modbus.boards import BoardType
from homeassistant.const import STATE_UNKNOWN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


@pytest.fixture
def platforms() -> list[Platform]:
    """Set up the binary sensor platform only."""
    return [Platform.BINARY_SENSOR]


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_entities(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    entity_registry: er.EntityRegistry,
    snapshot: SnapshotAssertion,
) -> None:
    """Test the binary sensor entities and their states."""
    await snapshot_platform(hass, entity_registry, snapshot, init_integration.entry_id)


@pytest.mark.usefixtures("init_integration")
async def test_heat_pump_entities_on_a_heat_pump(hass: HomeAssistant) -> None:
    """Test a heat pump gets the heat pump and cooling sensors, and no flame."""
    assert hass.states.get("binary_sensor.gtw_08_ehc_04_heat_pump") is not None
    assert hass.states.get("binary_sensor.gtw_08_ehc_04_cooling") is not None
    assert hass.states.get("binary_sensor.gtw_08_ehc_04_flame") is None


async def test_burner_entities_on_a_boiler(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_get_unit: MagicMock,
    mock_unit: MockModbusUnit,
) -> None:
    """Test a gas boiler gets an enabled flame sensor and no heat pump sensors."""
    mock_unit.holding[129] = 0x0008  # CU-GH08
    mock_unit.fail_read(9230, IllegalDataAddressError())
    mock_config_entry.add_to_hass(hass)
    with patch("custom_components.gtw08.PLATFORMS", [Platform.BINARY_SENSOR]):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    prefix = "binary_sensor.gtw_08_ehc_04"
    assert hass.states.get(f"{prefix}_flame").state == "off"
    assert hass.states.get(f"{prefix}_heat_pump") is None
    assert hass.states.get(f"{prefix}_cooling") is None


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_remote_control_without_a_reading(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_get_unit: MagicMock,
    mock_unit: MockModbusUnit,
) -> None:
    """Test the remote control sensor is unknown while the mode has no reading."""
    mock_unit.holding[258] = 0xFF
    mock_config_entry.add_to_hass(hass)
    with patch("custom_components.gtw08.PLATFORMS", [Platform.BINARY_SENSOR]):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    state = hass.states.get("binary_sensor.gtw_08_ehc_04_remote_control")
    assert state is not None
    assert state.state == STATE_UNKNOWN


async def test_a_board_of_an_unknown_category_is_skipped(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_get_unit: MagicMock,
    mock_unit: MockModbusUnit,
) -> None:
    """Test a board of an unknown category adds no burner sensors."""
    mock_unit.holding[129] = 0x7F04
    mock_config_entry.add_to_hass(hass)
    with patch("custom_components.gtw08.PLATFORMS", [Platform.BINARY_SENSOR]):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    prefix = "binary_sensor.gtw_08_ehc_04"
    assert hass.states.get(f"{prefix}_heat_pump") is not None
    assert hass.states.get(f"{prefix}_flame") is None


async def test_boards_without_a_type_are_skipped(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_get_unit: MagicMock,
) -> None:
    """Test boards without a type leave the heat pump block to decide."""
    mock_config_entry.add_to_hass(hass)
    with (
        patch("custom_components.gtw08.PLATFORMS", [Platform.BINARY_SENSOR]),
        patch.object(
            BoardType, "device_type", new_callable=PropertyMock, return_value=None
        ),
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    prefix = "binary_sensor.gtw_08_ehc_04"
    assert hass.states.get(f"{prefix}_heat_pump") is not None
    assert hass.states.get(f"{prefix}_flame") is None
