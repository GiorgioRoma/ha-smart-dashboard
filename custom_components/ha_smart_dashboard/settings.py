"""Pure configuration validation, independent of Home Assistant runtime."""
import json
import re
import math
from copy import deepcopy

SECTIONS = ('devices','entities','floors','energy','layout','logical','categories')
RESERVED = {'__proto__','constructor','prototype'}
TYPES = set('light socket appliance thermostat ac alarm heatpump ev sensor meter generic door cover solar battery camera'.split())
ROLES = {'Produzione FV','Consumo casa','Importazione rete','Esportazione rete','Batteria %','Carica batteria','Scarica batteria','Energia oggi'}
ROLES |= {r+' energia' for r in ROLES-{'Batteria %','Energia oggi'}}

def validate_settings(raw):
    if not isinstance(raw, dict):
        raise ValueError('Configurazione non valida')
    try:
        if len(json.dumps(raw, allow_nan=False).encode()) > 2_000_000:
            raise ValueError('Configurazione troppo grande')
    except (TypeError, RecursionError, OverflowError) as exc:
        raise ValueError('Formato non valido') from exc
    def walk(v, depth=0):
        if depth>16: raise ValueError('Configurazione troppo annidata')
        if isinstance(v, dict):
            for k,x in v.items():
                if not isinstance(k,str) or k in RESERVED: raise ValueError('Chiave non valida')
                walk(x,depth+1)
        elif isinstance(v,list):
            for x in v: walk(x,depth+1)
    walk(raw)
    c=deepcopy(raw)
    for key in SECTIONS:
        if not isinstance(c.setdefault(key,{}),dict): raise ValueError('Sezione non valida: '+key)
    version=c.get('schemaVersion',1)
    if type(version) is not int or version!=1: raise ValueError('Versione configurazione non supportata')
    c['schemaVersion']=1
    def text(v,limit=256):
        if not isinstance(v,str) or len(v)>limit: raise ValueError('Testo non valido')
    def flags(r,keys):
        for k in keys:
            if k in r and type(r[k]) is not bool: raise ValueError('Flag non valido: '+k)
    if 'wizardComplete' in c: flags(c,['wizardComplete'])
    for key in ('devices','entities','floors','logical'):
        for ident,r in c[key].items():
            text(ident)
            if not isinstance(r,dict): raise ValueError('Record non valido: '+key)
    for key in ('logical','categories'):
        for ident,r in c[key].items():
            if not re.fullmatch(r'[a-z0-9_-]{1,64}',ident) or (key=='categories' and ident in TYPES): raise ValueError('Identificativo non valido')
            name=r.get('name') if key=='logical' else r
            text(name,100)
            if not name.strip(): raise ValueError('Nome mancante')
    for r in c['devices'].values():
        flags(r,['hidden','control','confirm','favorite'])
        for k in ('name','subtype','icon','area','floor','type','status_power','color'):
            if k in r: text(r[k])
        if r.get('type') and r['type'] not in TYPES and r['type'] not in c['categories']: raise ValueError('Categoria sconosciuta')
        for k in ('standby_w','active_w','order','span'):
            if k in r and r[k]!='':
                try: n=float(r[k])
                except (TypeError,ValueError,OverflowError): raise ValueError('Numero non valido: '+k)
                if isinstance(r[k],bool) or not math.isfinite(n) or (k!='order' and n<0): raise ValueError('Numero non valido: '+k)
    for r in c['entities'].values():
        if r.get('dest','auto') not in ('auto','tile','header','both','hidden'): raise ValueError('Destinazione non valida')
        flags(r,['aggregate','historyAggregate','historyConfirmed'])
        for k in ('logical','circuit','historyCircuit'):
            if k in r: text(r[k])
        if r.get('logical') and r['logical'] not in c['logical']: raise ValueError('Gruppo logico inesistente')
    for r in c['floors'].values():
        flags(r,['light','socket'])
        if 'name' in r: text(r['name'])
    for role,ident in c['energy'].items():
        if role not in ROLES: raise ValueError('Ruolo energetico sconosciuto')
        text(ident)
        if ident and not re.fullmatch(r'[a-z0-9_]+\.[a-z0-9_]+',ident): raise ValueError('Entità energetica non valida')
    return c
