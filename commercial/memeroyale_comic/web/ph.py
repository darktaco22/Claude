import sys; sys.path.insert(0,'/home/user/Claude/commercial/tools')
import polyhaven as P
from concurrent.futures import ThreadPoolExecutor as T
M="metal_office_desk desk_lamp_arm_01 gamepad gaming_console classic_laptop boombox cardboard_box_01 book_encyclopedia_set_01 decorative_book_set_01 binder_notebook office_notepads stationery_supplies alarm_clock_01 potted_plant_02 potted_plant_04 rubber_duck_toy long_life_food steel_frame_shelves_01 steel_frame_shelves_03 plastic_container cassette_player Camera_01 garden_gnome croissant metal_trash_can clipboard postcard_set_01 television_02 wooden_bookshelf_worn drawer_cabinet modern_arm_chair_01 pachira_aquatica_01 wall_clock vintage_suitcase trashbag portable_cassette_player screwdrivers_02 spray_paint_bottles plastic_crate_02 hanging_picture_frame_01 dartboard tea_set_01 ceiling_fan digital_wrist_watch football".split()
def f(a):
    try: P.fetch('/dev/shm/ph','model',a,'1k'); return None
    except Exception as e: return a+' '+repr(e)[:90]
def g(a):
    try: P.fetch('/dev/shm/ph','tex',a,'1k')
    except Exception as e: return a+' '+repr(e)[:90]
with T(12) as t: print([x for x in t.map(f,M) if x]); print([x for x in t.map(g,['worn_painted_plaster' ,'plastered_wall','laminate_floor_02','wood_floor_worn','dirty_carpet','leather_white','fabric_leather_01','brown_leather']) if x])
