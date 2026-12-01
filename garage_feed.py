"""Read the existing LAN collector, with its eero-reserved Ethernet fallback."""
import json
import urllib.request

HOST='pidisplay1.local:8780'
ADDRESSES=('http://'+HOST+'/api/garage','http://192.168.4.42:8780/api/garage')

def read_garage():
    last=None
    for address in ADDRESSES:
        try:
            request=urllib.request.Request(address,headers={'Host':HOST,'Accept':'application/json'})
            with urllib.request.urlopen(request,timeout=4) as response:
                result=json.load(response)
            if not isinstance(result,dict) or not isinstance(result.get('data',{}).get('items'),list):
                raise ValueError('Invalid garage collector response')
            return result
        except (OSError,ValueError) as exc:
            last=exc
    raise OSError('Office garage collector unavailable') from last
