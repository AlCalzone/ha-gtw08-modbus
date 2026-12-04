"""Tests for the GTW-08 select platform."""

from freezegun.api import FrozenDateTimeFactory
from modbus_connection.mock import MockModbusUnit
import pytest
from pytest_homeassistant.common import (
    MockConfigEntry,
    async_fire_time_changed,
    snapshot_platform,
)
from syrupy.assertion import SnapshotAssertion

from custom_components.gtw08.const import SETTINGS_SCAN_INTERVAL
from homeassistant.components.select import (
    ATTR_OPTION,
    DOMAIN as SELECT_DOMAIN,
    SERVICE_SELECT_OPTION,
)
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNKNOWN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


@pytest.fixture
def platforms() -> list[Platform]:
    """Set up the select platform only."""
    return [Platform.SELECT]


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_entities(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    entity_registry: er.EntityRegistry,
    snapshot: SnapshotAssertion,
) -> None:
    """Test the select entities and their states."""
    await snapshot_platform(hass, entity_registry, snapshot, init_integration.entry_id)


@pytest.mark.usefixtures("init_integration")
async def test_select_option(hass: HomeAssistant, mock_unit: MockModbusUnit) -> None:
    """Test selecting a mode writes the hot water zone's operating mode."""
    await hass.services.async_call(
        SELECT_DOMAIN,
        SERVICE_SELECT_OPTION,
        {
            ATTR_ENTITY_ID: "select.gtw_08_ehc_04_zone_2_operating_mode",
            ATTR_OPTION: "scheduling",
        },
        blocking=True,
    )
    assert mock_unit.holding[1161] == 0


@pytest.mark.usefixtures("init_integration")
async def test_temporary_mode_has_no_option(
    hass: HomeAssistant,
    mock_unit: MockModbusUnit,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Test the temporary override, which can't be selected, shows as unknown."""
    mock_unit.holding[1161] = 3  # temporary
    freezer.tick(SETTINGS_SCAN_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    state = hass.states.get("select.gtw_08_ehc_04_zone_2_operating_mode")
    assert state is not None
    assert state.state == STATE_UNKNOWN
