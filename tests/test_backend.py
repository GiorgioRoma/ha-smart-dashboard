import asyncio, importlib.util, sys, types, unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch
P=Path(__file__).resolve().parents[1]/'custom_components/ha_smart_dashboard'
class BackendTests(unittest.IsolatedAsyncioTestCase):
 def setUp(self):
  mods={n:types.ModuleType(n) for n in ['homeassistant','homeassistant.components','homeassistant.components.http','homeassistant.helpers','homeassistant.helpers.storage','voluptuous']}
  mods['voluptuous'].Required=lambda x:x
  self.front=Mock(); self.panel=types.SimpleNamespace(async_register_panel=AsyncMock()); self.ws=types.SimpleNamespace(websocket_command=lambda _:lambda f:f,async_response=lambda f:f,async_register_command=Mock())
  c=mods['homeassistant.components'];c.frontend=self.front;c.panel_custom=self.panel;c.websocket_api=self.ws
  mods['homeassistant.components.http'].StaticPathConfig=Mock()
  h=mods['homeassistant.helpers'];
  for key,attr in [('device_registry','devices'),('entity_registry','entities'),('area_registry','areas'),('floor_registry','floors')]:setattr(h,key,types.SimpleNamespace(async_get=lambda hass,a=attr:types.SimpleNamespace(**{a:{}})))
  self.store=types.SimpleNamespace(async_load=AsyncMock(return_value={}),async_save=AsyncMock());mods['homeassistant.helpers.storage'].Store=Mock(return_value=self.store)
  self.patch=patch.dict(sys.modules,mods);self.patch.start();self.addCleanup(self.patch.stop)
  spec=importlib.util.spec_from_file_location('test_hsd',P/'__init__.py',submodule_search_locations=[str(P)]);self.m=importlib.util.module_from_spec(spec);sys.modules['test_hsd']=self.m;spec.loader.exec_module(self.m)
  self.h=types.SimpleNamespace(data={},http=types.SimpleNamespace(async_register_static_paths=AsyncMock()));self.entry=Mock(options={});self.conn=Mock();self.conn.user.is_admin=True
 async def test_lifecycle(self):
  self.assertTrue(await self.m.async_setup_entry(self.h,self.entry));await self.m.inventory(self.h,self.conn,{'id':1});self.conn.send_result.assert_called_once();await self.m.async_unload_entry(self.h,self.entry);await self.m.inventory(self.h,self.conn,{'id':2});self.conn.send_error.assert_called_with(2,'not_loaded','Integration not loaded');await self.m.async_setup_entry(self.h,self.entry);self.h.http.async_register_static_paths.assert_awaited_once()
 async def test_unauthorized(self):
  await self.m.async_setup_entry(self.h,self.entry);self.conn.user.is_admin=False;await self.m.save(self.h,self.conn,{'id':1,'settings':{}});self.store.async_save.assert_not_awaited();self.conn.send_error.assert_called_with(1,'unauthorized','Administrator required')
 async def test_save(self):
  await self.m.async_setup_entry(self.h,self.entry);await self.m.save(self.h,self.conn,{'id':1,'settings':{'wizardComplete':True}});self.assertTrue(self.h.data[self.m.DOMAIN]['settings']['wizardComplete']);self.store.async_save.assert_awaited_once()
 async def test_failed_save(self):
  await self.m.async_setup_entry(self.h,self.entry);self.store.async_save.side_effect=OSError('disk');before=self.h.data[self.m.DOMAIN]['settings'];await self.m.save(self.h,self.conn,{'id':1,'settings':{'wizardComplete':True}});self.assertIs(self.h.data[self.m.DOMAIN]['settings'],before);self.conn.send_error.assert_called_with(1,'save_failed','Unable to save configuration')

 async def test_invalid_stored_settings(self):
  self.store.async_load.return_value=[]
  with self.assertRaises(ValueError): await self.m.async_setup_entry(self.h,self.entry)
  self.assertNotIn(self.m.DOMAIN,self.h.data)
  self.store.async_save.assert_not_awaited()
 async def test_reinstall_preserves_settings(self):
  await self.m.async_setup_entry(self.h,self.entry)
  await self.m.save(self.h,self.conn,{'id':1,'settings':{'wizardComplete':True}})
  await self.m.async_unload_entry(self.h,self.entry)
  await self.m.async_setup_entry(self.h,self.entry)
  self.assertTrue(self.h.data[self.m.DOMAIN]['settings']['wizardComplete'])
