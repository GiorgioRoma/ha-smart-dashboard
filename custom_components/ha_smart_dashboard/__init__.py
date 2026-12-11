from pathlib import Path
import asyncio
import logging
from .settings import validate_settings
_LOGGER = logging.getLogger(__name__)
import voluptuous as vol
from homeassistant.components import frontend, websocket_api, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.helpers import device_registry as dr, entity_registry as er, area_registry as ar, floor_registry as fr
from homeassistant.helpers.storage import Store
DOMAIN = "ha_smart_dashboard"
async def async_setup_entry(hass, entry):
    if DOMAIN not in hass.data:
        store = Store(hass, 1, DOMAIN)
        raw = await store.async_load()
        hass.data[DOMAIN] = {"store": store, "settings": validate_settings({} if raw is None else raw), "active": False, "options": {}, "lock": asyncio.Lock()}
        await hass.http.async_register_static_paths([StaticPathConfig('/ha_smart_dashboard/panel.js', str(Path(__file__).parent / 'panel.js'), False)])
        websocket_api.async_register_command(hass, inventory)
        websocket_api.async_register_command(hass, save)
    await panel_custom.async_register_panel(hass, webcomponent_name='ha-smart-dashboard', sidebar_title='Smart Dashboard', sidebar_icon='mdi:view-dashboard', frontend_url_path='smart-dashboard', module_url='/ha_smart_dashboard/panel.js?v=1.0.0-beta.1', require_admin=True)
    hass.data[DOMAIN]['options'] = dict(entry.options)
    hass.data[DOMAIN]['active'] = True
    entry.async_on_unload(entry.add_update_listener(async_options_updated))
    return True

async def async_options_updated(hass, entry):
    hass.data[DOMAIN]['options'] = dict(entry.options)

async def async_unload_entry(hass, entry):
    async with hass.data[DOMAIN]['lock']:
        hass.data[DOMAIN]['active'] = False
        frontend.async_remove_panel(hass, 'smart-dashboard')
    return True

@websocket_api.websocket_command({vol.Required('type'): DOMAIN+'/inventory'})
@websocket_api.async_response
async def inventory(hass, connection, msg):
    # Inventory is restricted to administrators; ordinary users see no registry metadata.
    if not connection.user.is_admin:
        connection.send_error(msg['id'], 'unauthorized', 'Administrator required'); return
    if not hass.data.get(DOMAIN, {}).get('active'):
        connection.send_error(msg['id'], 'not_loaded', 'Integration not loaded'); return
    devices = dr.async_get(hass).devices.values()
    entities = er.async_get(hass).entities.values()
    areas = ar.async_get(hass).areas.values()
    floors = fr.async_get(hass).floors.values()
    connection.send_result(msg['id'], {'devices':[{'id':d.id,'name':d.name_by_user or d.name or d.id,'area':d.area_id} for d in devices], 'entities':[{'id':e.entity_id,'device':e.device_id,'area':e.area_id,'diagnostic':e.entity_category is not None,'hidden':e.hidden_by is not None} for e in entities if e.disabled_by is None], 'areas':[{'id':a.id,'name':a.name,'floor':a.floor_id} for a in areas], 'floors':[{'id':f.floor_id,'name':f.name,'level':f.level} for f in floors], 'settings':hass.data[DOMAIN]['settings'], 'options':hass.data[DOMAIN]['options']})
@websocket_api.websocket_command({vol.Required('type'): DOMAIN+'/save',vol.Required('settings'):dict})
@websocket_api.async_response
async def save(hass, connection, msg):
    if not connection.user.is_admin:
        connection.send_error(msg['id'],'unauthorized','Administrator required'); return
    if not hass.data.get(DOMAIN, {}).get('active'):
        connection.send_error(msg['id'], 'not_loaded', 'Integration not loaded'); return
    state = hass.data[DOMAIN]
    try:
        settings = validate_settings(msg['settings'])
    except (ValueError, TypeError, RecursionError) as exc:
        connection.send_error(msg['id'], 'invalid_format', str(exc)); return
    async with state['lock']:
        if not state['active']:
            connection.send_error(msg['id'], 'not_loaded', 'Integration not loaded'); return
        try:
            await state['store'].async_save(settings)
        except Exception:
            _LOGGER.exception('Unable to persist dashboard configuration')
            connection.send_error(msg['id'], 'save_failed', 'Unable to save configuration'); return
        state['settings'] = settings
    connection.send_result(msg['id'])
