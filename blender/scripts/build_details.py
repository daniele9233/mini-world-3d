"""Add local street, terrace and facade details using the existing geometry library and Cycles light fields.
Run node tools/bake_detail_probes.mjs, then Blender -b --factory-startup -P blender/scripts/build_details.py.
These are additive layers, independent of the base meshes, terrain, physics and the two protected areas.
"""
from pathlib import Path
import sys, math, json
import numpy as np
from mathutils.kdtree import KDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from olw import arch, planet_layout as layout, export as ex, plants as plants, props as pr, town
from olw.core import T, Rz, hexc, bend_frame, face_normals
from olw.lungomare import add_plant
from olw.props_util import rbox, rod
from olw.props_table import bread_roll

OUTPUT = HERE.parents[1] / 'public/world/details'
CACHE = HERE.parent / 'scenes/cache'
OUTPUT.mkdir(exist_ok=True, parents=True)
pi = math.pi


def window_box(sk, matrix, length, color, seed):
    sk.g.merge(pr.planter_box(length, seed, depth=.23, height=.19), matrix)
    add_plant(sk, plants.geranium_box(length-.06, seed, color=color, density=.75, cascade=.80),
              matrix @ T(0, 0, .17))


def pot(sk, matrix, plant, seed, size=.43):
    sk.g.merge(pr.terracotta_pot('classic', size=size, seed=seed), matrix)
    add_plant(sk, plant, matrix @ T(0, 0, pr.pot_info('classic', size)['soil_z']))


def tapas(sk):
    # Leave the iron lettering clear. Grow from the side parapets, with flowers spilling down the wood.
    for i, x in enumerate((1.16, 7.84)):
        window_box(sk, T(x,40.38,4.66),1.24,('#d33a53','#eb7182')[i],511+i)
    for i,x in enumerate((9.36,11.36)):
        window_box(sk,T(x,39.31,3.98),.83,('#df3d54','#db7761')[i],521+i)
    add_plant(sk, plants.climber(1.56,4.55,kind='bougainvillea',seed=510,start_points=[.51],
              obstacles=[(.78,1.56,.1,2.36)],coverage=.48,density=.82),T(-.14,40.21,0))
    # Esparto baskets with warm bread, paired cutlery, folded linen and a glazed cruet on the barrel tables.
    for i,(x,y) in enumerate(((1.65,38.75),(3.25,38.65),(4.85,38.70),(6.45,38.65),(7.85,38.85))):
        m=T(x,y,.761 if i<4 else .755)
        sk.g.merge(pr.napkin(.115,.135,hexc('#f6e8c9'),i),m@T(.23,-.255,0)@Rz(-.13))
        sk.g.merge(pr.cutlery('fork',.18),m@T(.206,-.255,.009)@Rz(-.13))
        sk.g.merge(pr.cutlery('knife',.18),m@T(.249,-.255,.009)@Rz(-.13))
        if i%2==0:
            b=m@T(-.015,.309,0)
            sk.g.merge(pr.basket(.103,.071,.044,seed=122+i),b)
            for j in range(3):
                sk.g.merge(bread_roll(.033,125+j),b@T(.05*(j-1),.013*(-1)**j,.032))
        else:
            sk.g.merge(pr.flower_vase(seed=i,color='#e65353'),m@T(-.30,.285,0))
    for i,(x,y) in enumerate(((2.35,36.95),(7.25,36.95))):
        sk.g.merge(pr.plate(.079,.014,band=hexc('#2465a2')),T(x-.082,y-.102,.85))
        sk.g.merge(pr.croissant(.10),T(x-.082,y-.102,.861)@Rz(.52))
    # Deep window sills in the side alley.
    for i,x in enumerate((14.10,17.35)):
        window_box(sk,T(x,38.48,1.055),1.02,('#ce3345','#f28679')[i],631+i)


def shops(sk):
    # A market stall in the recessed edge of the pedestrian road, clear of the avenue.
    for i,x in enumerate((6.02,7.15,8.28)):
        z=.024
        m=T(x,28.026,z)
        for dx in (-.45,.45):
            for dy in (-.16,.16):
                sk.g.merge(rbox(.055,.055,.52,.006,'WOOD',hexc('#775232'),(dx,dy,.26)),m)
        for j in range(4):
            sk.g.merge(rbox(1.10,.113,.04,.004,'WOOD',hexc('#ae794c'),(0,-.18+.12*j,.54)),m)
        for j in range(2):
            kind=('tomatoes','lemons','oranges','peaches','tomatoes','oranges')[i*2+j]
            sk.g.merge(pr.fruit_crate(kind,820+i*2+j,w=.51,d=.42,h=.19),m@T(.535*j-.268,0,.563))
    for i,x in enumerate((3.96,7.30)):
        sk.g.merge(pr.awning(width=3.20,depth=1.03,drop=.17,slope=12,stripe_w=.20,
                    stripes=('#efe1bc','#43766c'),seed=95+i),T(x,28.33,2.70))
    add_plant(sk,plants.climber(1.64,3.04,seed=840,kind='bougainvillea',density=.75,coverage=.46),
              T(8.04,28.36,3.56))
    # Set-back planted roof of the low retail block, behind the stone coping.
    for i,y in enumerate((11.5,13.13,14.76,17.3,18.93,20.56)):
        window_box(sk,T(1.99,y,4.64)@Rz(-pi/2),1.38,('#c62e42','#ef8273','#f8e6c5')[i%3],732+i)
    for i,x in enumerate((3.3,5.35,7.42,9.44)):
        window_box(sk,T(x,21.20,4.64)@Rz(pi),1.45,('#d64654','#f8ca97')[i%2],773+i)
    for i,(x,y) in enumerate(((1.44,10.63),(1.46,15.48),(1.31,31.89))):
        pot(sk,T(x,y,.012),plants.lemon_tree(811+i,h=1.52+.12*i,density=.68,fruits=10),861+i,.56)
    # Alternate low aloe rosettes and warm lava stones inside the raised bed.
    for i in range(7):
        a=i*math.tau/7
        add_plant(sk,plants.agave_or_aloe(seed=730+i,kind='aloe',r=.15+.03*(i%2)),
                  T(-6+.76*math.cos(a),7.5+.76*math.sin(a),.19)@Rz(a))


def waterfront(sk):
    for i,(x,y,w,d,h) in enumerate(((-28.7,47.92,6.6,2.65,2.76),(4.4,48.35,7.8,2.30,2.72),(17.1,43.95,7.2,2.2,2.74))):
        add_plant(sk,plants.pergola_vine(w,d,h+.10,seed=930+i,density=.52),T(x,y,.003))
    for i,(x,y) in enumerate(((-30.8,47.92),(-26.6,47.92),(14.8,43.95),(19.4,43.95))):
        m=T(x,y,.749)@Rz(.10*(-1)**i)
        sk.g.merge(pr.flower_vase(932+i,'#e55641' if i%2 else '#e7c067'),m@T(.23,.20,0))
        sk.g.merge(pr.plate(.115,.016,band=hexc('#2f5787')),m@T(-.11,-.155,0))
        sk.g.merge(pr.croissant(.122),m@T(-.11,-.155,.011)@Rz(.3*i))
    for i,x in enumerate((-22.08,-13.32)):
        pot(sk,T(x,46.78,.007),plants.lemon_tree(900+i,h=1.75,density=.68,fruits=13),923+i,.55)
    # A bougainvillea climbs the service passage, with a turn around the facade corner.
    add_plant(sk,plants.climber(2.66,6.85,kind='bougainvillea',seed=891,density=.7,coverage=.44),
              T(-12.94,43.74,0)@Rz(pi/2))


def roman_balconies(sk,x,y,width,seed,angle,base=.04):
    # Retractable sun shades below the slab of the next balcony.
    m=T(x,y,base)@Rz(angle)
    colors=('#326359','#984538','#b78a4c','#4e6876')
    for j,z in enumerate((6.64,9.42)):
        offset=(-1 if j==0 else 1)*width*.235
        sk.g.merge(pr.awning(width=width*.38,depth=1.04,drop=.15,slope=18,
                    stripes=('#f1e5ca',colors[(seed+j)%4]),seed=seed+j),m@T(offset,-.04,z))
    for j in (0,1):
        add_plant(sk,plants.hanging_wisteria(width=1.8,seed=seed*10+j,density=.64,drop=.65),
                  m@T((-.25 if j else .25)*width,-1.04,4.69+3.2*j))
    add_plant(sk,plants.climber(1.25,6.72,seed=seed,kind='ivy',coverage=.50,density=.73,
              start_points=[.30]),m@T(-width/2+.08,-.086,0))


def roma(sk):
    for i,x in enumerate((-12.2,12.2)):
        roman_balconies(sk,x,-20.,13.6,122+i,pi)
    for i,x in enumerate((-16.2,16.2)):
        roman_balconies(sk,x,16.70,10.8,140+i,0)


def juvenia(sk):
    roman_balconies(sk,-14.5,-17.70,12.8,163,pi,0)
    # West elevations facing the parking area have no balconies. Deep shutters get real fabric shades.
    for i,y in enumerate((-16.5,-2.5)):
        m=T(23.1,y,0)@Rz(-pi/2)
        rng=np.random.default_rng(108+i)
        for offset in (-3.50,3.50):
            for z in (1.06,4.25,7.45):
                win=m@T(offset,-.10,z)
                sk.g.merge(arch.window_unit(1.03,1.42,hexc('#ebe0c4'),rng,lit=.38,panes=2),win)
                for side in (-1,1):
                    sk.g.merge(arch.shutter(.46,1.42,hexc('#395343'),rng),win@T(.52*side,0,0)@Rz(pi if side<0 else 0))
                sk.g.merge(rbox(1.30,.26,.086,.008,'STONE',hexc('#dbcbb3'),(0,0,-.04)),win)
                if z==4.25:
                    window_box(sk,win@T(0,-.077,0),1,'#c4454b',217+i+int(offset))
        for k in range(3):
            sk.g.merge(pr.awning(width=2.24,depth=.76,drop=.13,slope=24,
                       stripes=('#fbf0d7','#476b58' if i else '#9d5045'),seed=11+k),m@T((k-1)*3.5,0,5.96))
        add_plant(sk,plants.climber(2.5,8.86,seed=29+i,kind='ivy',coverage=.48,density=.70),
                  m@T(-5.69,-.09,.02))
    # Real scale quartz bar top, oak relief and coffee service. Avoid the logo, fruit stand and espresso machine.
    for i,y in enumerate((7.5,11.99)):
        for j in range(6):
            sk.g.merge(rbox(.038,.057,.84,.006,'WOOD',hexc('#ad7950'),(-20.978,y+.075*(j-2.5),1.23)))
    for i,y in enumerate((8.62,9.,10.44)):
        sk.g.merge(pr.espresso_cup(),T(-21.05,y,1.746)@Rz(i*.72))
    for i,(x,y) in enumerate(((-18.6,12.25),(-17.1,11.45),(-13.8,11.45),(-12.2,12.25))):
        m=T(x,y,1.416)
        sk.g.merge(pr.plate(.085,.014,band=hexc('#284b68')),m@T(.01,-.242,0))
        sk.g.merge(pr.croissant(.101),m@T(.01,-.242,.012)@Rz(.42*i))
    for i,y in enumerate((7.35,12.15)):
        pot(sk,T(-21.42,y,1.745),plants.fern(620+i,density=.72,r=.27),391+i,.24)


def light_field(name):
    # Interpolate the existing location's four lighting channels in the planet frame.
    data=np.fromfile(CACHE/(name+'.probes'),dtype='<f4').reshape(-1,13)
    kd=KDTree(len(data))
    for i,row in enumerate(data): kd.insert(row[:3],i)
    kd.balance()
    values=data[:,3:]**2
    values[:,:3]*=1.5
    values[:,7:]*=4.
    def sample(pos,*_):
        neighbors=[kd.find_n(p,5) for p in pos]
        idx=np.array([[item[1] for item in group] for group in neighbors])
        weights=np.array([[(item[2]+.1)**-2 for item in group] for group in neighbors])
        light=(values[idx]*weights[:,:,None]).sum(1)/weights.sum(1)[:,None]
        return dict(sky=np.maximum(light[:,:3],.28),lobe=np.maximum(light[:,3:4],.14),
                    bounce=light[:,4:7],lamps=np.minimum(light[:,7:],1.1))
    return sample


def export(name,frame,builder):
    print('Building',name,flush=True)
    sk=town.Sink()
    builder(sk)
    sample=light_field(name)
    v,f,uv,mat,tint=sk.g.arrays()
    v=frame.to_planet(v)
    vi=ex.corners(f)[0]
    fi=np.repeat(np.arange(len(f)),np.where(f[:,3]<0,3,4))
    normals=ex.corner_normals_np(v,f,face_normals(v,f),vi,fi)
    light={key:a[vi] for key,a in sample(v).items()}
    ex.write_static(OUTPUT/(name+'.glb'),v,f,uv,mat,tint,normals,light,lambda c:np.zeros(len(c),int))
    q=np.eye(4);q[:3,:3]=frame.Q
    rot=np.eye(4);rot[:3,:3]=frame.Rz
    for st in sk.inst.values():
        st.m=[q@bend_frame(rot@m,layout.R) for m in st.m]
    _,_,instances=ex.write_instances(OUTPUT/(name+'_inst.glb'),OUTPUT/(name+'_inst.bin'),sk.inst,sample)
    (OUTPUT/(name+'.json')).write_text(json.dumps(dict(instances=instances)))
    print(name,sk.g.tris(),'static triangles,',sum(i['count'] for i in instances),'instances',flush=True)


for name,frame,builder in [('corralejo_p5',layout.CORR,tapas),('corralejo_p6',layout.CORR,shops),
                           ('corralejo_p4',layout.CORR,waterfront),('roma_mangiatoia',layout.RESERVED['riserva_1'],roma),
                           ('roma_juvenia',layout.RESERVED['riserva_2'],juvenia)]:
    if "--" not in sys.argv or name in sys.argv[sys.argv.index("--")+1:]:
        export(name,frame,builder)
