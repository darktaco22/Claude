import sys,json,os; sys.path.insert(0,'/home/user/Claude/commercial/tools')
import polyhaven as P
from concurrent.futures import ThreadPoolExecutor as T
M="binder_notebook classic_laptop clipboard digital_wrist_watch long_life_food metal_office_desk office_notepads plastic_container plastic_crate_02 portable_cassette_player screwdrivers_02 spray_paint_bottles stationery_supplies television_02 trashbag wall_clock".split()
def f(a):
    try:
        x=json.loads(P._get(f'{P.API}/files/{a}'))['gltf']['1k']['gltf']; d=f'/dev/shm/ph/{a}/g'
        P._save(x['url'],f'{d}/{a}.gltf'); [P._save(i['url'],os.path.join(d,r)) for r,i in x['include'].items()]
    except Exception as e: return a+repr(e)[:80]
with T(12) as t: print([x for x in t.map(f,M) if x])
