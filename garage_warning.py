"""Persistent read-only Meross garage alerts from the office Pi's single collector."""
import json
import threading
import time
import urllib.request
from garage_feed import read_garage

class GarageWarnings:
    def __init__(self):
        self.feed={}
        threading.Thread(target=self.poll,daemon=True).start()
    def poll(self):
        while True:
            try:
                self.feed=read_garage()
            except Exception:
                self.feed={}
            time.sleep(15)
    def rows(self):
        now=time.time();feed=self.feed
        if feed.get('state')!='live':return ['GARAGE DOOR STATUS UNAVAILABLE']
        rows=[];unknown=len(feed.get("data",{}).get("items",[]))<2
        for d in feed.get('data',{}).get('items',[]):
            if d.get('source')!='Meross':continue
            stamp=d.get('fetched',0)
            if d.get('error') or not isinstance(stamp,(int,float)) or not -30<=now-stamp<180 or d.get('contact') not in ('open','closed'):
                unknown=True
            elif d['contact']=='open':rows.append(('BIG / LEFT' if d.get('garage_door_order')==0 else 'SMALL / RIGHT')+' GARAGE DOOR OPEN')
        if unknown:rows.append('GARAGE DOOR STATUS UNAVAILABLE')
        return rows
    def draw(self,surface,pygame):
        rows=self.rows()
        if not rows:return
        w,h=surface.get_size();gap=12;left=int(w*.22);width=w-left-int(w*.02);tile_w=(width-gap*(len(rows)-1))//len(rows);height=int(h*.12);top=int(h*.78)
        font=pygame.font.SysFont('DejaVu Sans',max(18,int(h*.027)),bold=True)
        for i,text in enumerate(rows):
            rect=pygame.Rect(left+i*(tile_w+gap),top,tile_w,height)
            pygame.draw.rect(surface,(244,202,69),rect,border_radius=10)
            pygame.draw.rect(surface,(255,233,154),rect,2,border_radius=10)
            label=font.render(text,True,(24,21,6))
            if label.get_width()>tile_w-28:
                label=pygame.transform.smoothscale(label,(tile_w-28,int(label.get_height()*(tile_w-28)/label.get_width())))
            surface.blit(label,label.get_rect(center=rect.center))
