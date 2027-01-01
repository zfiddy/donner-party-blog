"""Checks site/plows.json before it is published. Exits with an error if anything looks wrong."""
import json,sys
from datetime import datetime,timezone,timedelta
NAMES=['Lausanne Way, loop off Hansel','Hansel Avenue','Northwoods Boulevard, Donner Pass Road to Hansel']
p=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
d=json.load(open('site/plows.json'));now=datetime.now(timezone.utc);at=p(d['at'])
assert set(d)=={'at','streets'},'only at and streets are allowed'
assert now-timedelta(hours=6)<at<now+timedelta(minutes=10),f'map time is not recent: {at}'
assert [s['name'] for s in d['streets']]==NAMES,'street names changed'
for s in d['streets']:
    assert set(s)=={'name','plowed'} and p(s['plowed'])<=at,f'bad time: {s}'
print('plows.json looks right')
