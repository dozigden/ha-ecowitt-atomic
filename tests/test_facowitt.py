"""Optional interoperability check against the separately installed FacoWitt library."""

from aiohttp import ClientSession
from custom_components.ecowitt_atomic.api import EcowittApiClient
from custom_components.ecowitt_atomic.const import CONF_BASE_URL, CONF_MAC, DOMAIN
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

facowitt = pytest.importorskip(
    "facowitt", reason="Install FacoWitt to run the optional simulator check"
)
serve = pytest.importorskip("facowitt.server").serve


@pytest.mark.usefixtures("socket_enabled")
async def test_simulator_with_real_ha(hass, entity_registry):
    """Configure HA against the HTTP server and observe edits, pauses and restored identities."""
    gateway = facowitt.Gateway.demo()
    async with serve(gateway) as url:
        entry = MockConfigEntry(
            domain=DOMAIN,
            unique_id=gateway.mac,
            title="Simulated gateway",
            data={CONF_BASE_URL: url, CONF_MAC: gateway.mac},
            version=1,
        )
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        uid = f"{gateway.mac}::14::soil_moisture"
        entity_id = entity_registry.async_get_entity_id("sensor", DOMAIN, uid)
        assert hass.states.get(entity_id).state == "35.0"
        gateway.set_reading("A00E", "humidity", "72%")
        await entry.runtime_data.coordinator.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(entity_id).state == "72.0"
        gateway.hardware("A00E").reporting = False
        await entry.runtime_data.coordinator.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(entity_id).state == "unknown"
        assert "A00E" in {
            item.radio_id
            for item in entry.runtime_data.coordinator.data.ecowitt_sensors.values()
        }
        gateway.hardware("A00E").reporting = True
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        assert entity_registry.async_get_entity_id("sensor", DOMAIN, uid) == entity_id
        assert hass.states.get(entity_id).state == "72.0"
        # Verify identity/network endpoints independently of HA setup as well.
        async with ClientSession() as session:
            info = await EcowittApiClient(url, session).async_get_info()
        assert info.mac == gateway.mac
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
