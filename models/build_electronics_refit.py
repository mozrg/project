"""Original board-level electronics, local coordinates in studs (X, up, depth)."""
import bpy, math, json, tempfile
from pathlib import Path
from mathutils import Vector
from collections import defaultdict
from math import pi, sin, cos

out=Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
rgb={"mask":(32,83,71),"navy":(35,59,81),"carbon":(44,50,53),"ceramic":(201,189,160),
     "plastic":(54,64,68),"tin":(164,176,179),"nickel":(119,127,132),"gold":(193,156,76),
     "jade":(85,131,123),"cream":(215,214,197),"umber":(127,82,52),"insulator":(39,41,44),
     "oxide":(73,78,83),"copper":(146,109,75),"linen":(185,178,145),"mint":(152,205,184)}
mats={}
for k,v in rgb.items():
    mat=bpy.data.materials.new(k)
    mat.diffuse_color=tuple(((c/255+.055)/1.055)**2.4 for c in v)+(1,)
    mats[k]=mat
parts=defaultdict(list)
spec=defaultdict(list)
section="Base"
dimensions=json.loads((out/"electronics_dimensions.json").read_text(encoding="utf-8-sig"))

def rect(w,h,r=0):
    if not r: return [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    r=min(r,w*.499,h*.499)
    pts=[]
    for sx,sy,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for i in range(6):
            a=math.radians(start+i*18)
            pts.append((sx*(w/2-r)+r*cos(a),sy*(h/2-r)+r*sin(a)))
    return pts

def circle(r,n=32):
    return [(r*cos(i*2*pi/n),r*sin(i*2*pi/n)) for i in range(n)]

def shift(poly,x,z):
    return [(u+x,v+z) for u,v in poly]

def profile(name,pos,outline,depth,mat,axis="Y",holes=(),angle=0):
    # A filled 2D spline with clockwise inner loops gives actual drilled openings.
    cu=bpy.data.curves.new(name,"CURVE")
    cu.dimensions="2D";cu.fill_mode="BOTH";cu.extrude=depth/2
    for j,loop in enumerate([outline,*holes]):
        area=sum(a*d-b*c for (a,b),(c,d) in zip(loop,loop[1:]+loop[:1]))
        seq=loop if (area>0)==(j==0) else loop[::-1]
        spline=cu.splines.new("POLY");spline.points.add(len(seq)-1)
        for p,(u,v) in zip(spline.points,seq): p.co=(u,v,0,1)
        spline.use_cyclic_u=True
    obj=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(obj)
    deps=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    bpy.data.objects.remove(obj,do_unlink=True);bpy.data.curves.remove(cu)
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    for vert in mesh.vertices:
        u,v,t=vert.co
        u,v=u*cos(angle)-v*sin(angle),u*sin(angle)+v*cos(angle)
        x,y,z={"Y":(u,-t,v),"X":(-t,v,u),"Z":(u,v,t)}[axis]
        vert.co=(pos[0]+x,-pos[2]-z,pos[1]+y)


    ob.data.materials.append(mats[mat])
    parts[(item,section,mat)].append(ob)
    spec[item].append([section,name,pos,outline,depth,mat,axis,holes,angle])

def plate(name,x,y,z,w,d,h,mat,r=0,axis="Y",holes=(),angle=0):
    profile(name,(x,y,z),rect(w,d,r),h,mat,axis,holes,angle)

def disk(name,x,y,z,r,h,mat,axis="Y",hole=0,n=32):
    profile(name,(x,y,z),circle(r,n),h,mat,axis,[circle(hole)] if hole else [])

def strip(name,a,b,y,width,h,mat):
    x,z=a;u,v=b
    plate(name,(x+u)/2,y,(z+v)/2,math.hypot(x-u,z-v)+width,width,h,mat,width*.44,angle=math.atan2(v-z,u-x))

def drills(points,r):
    return [shift(circle(r,20),x,z) for x,z in points]

def shell(name,rings,mat,wall):
    """Matched inner/outer profiles give a continuous moulded wall and rim."""
    verts=[]; faces=[]
    loops=[(w,d,r,y) for w,d,r,y in rings]
    loops += [(w-2*wall,d-2*wall,max(.012,r-wall),y) for w,d,r,y in reversed(rings)]
    for w,d,r,y in loops:
        span=rect(w,d,r)
        verts.extend((u,-v,y) for u,v in span)
    count=len(span)
    for j in range(len(loops)):
        for i in range(count):
            a=j*count+i;b=j*count+(i+1)%count
            c=((j+1)%len(loops))*count+(i+1)%count;d=((j+1)%len(loops))*count+i
            faces.append((a,d,c,b))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mats[mat]);parts[(item,section,mat)].append(ob)
    return ob

def carve(ob,name,pos,outline,depth,axis):
    profile(name,pos,outline,depth,"insulator",axis)
    cutter=parts[(item,section,"insulator")].pop()
    cutter.data.validate()
    op=ob.modifiers.new("Connector opening","BOOLEAN");op.operation="DIFFERENCE";op.object=cutter
    bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=op.name)
    bpy.data.objects.remove(cutter,do_unlink=True)

def legend(label,x,y,z,scale,mat):
    cu=bpy.data.curves.new("Screen print","FONT");cu.body=label;cu.size=scale;cu.align_x="CENTER"
    obj=bpy.data.objects.new("Screen print",cu);bpy.context.collection.objects.link(obj)
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj,do_unlink=True);bpy.data.curves.remove(cu)
    for v in mesh.vertices:v.co+=Vector((x,-z,y))
    ob=bpy.data.objects.new("Ink",mesh);bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mats[mat]);parts[(item,section,mat)].append(ob)

# Width, depth, corner radius, mount rectangle and board-space scale.
sizes={"Powerbank":(2.55,1.24,.22,1.08,.45,1,.81),
       "AudioAmp":(2.43,1.24,.085,1.04,.50,1,.89),
       "MiniUPS":(2.44,1.55,.105,1.06,.64,1,1),
       "GaN100W":(1.92,1.51,.15,.79,.59,.80,1),
       "DroneFC":(1.91,1.87,.30,.72,.73,.79,1.22)}
layouts=json.loads((out/"electronics_footprints.json").read_text(encoding="utf-8-sig"))
for dev,(w,d,r,mx,mz,ax,az) in sizes.items():
    mounts=[(sx*mx,sz*mz) for sz in (-1,1) for sx in (-1,1)]
    item="PCB_"+dev;section="Base"
    mask={"DroneFC":"carbon","GaN100W":"navy","MiniUPS":"mask","Powerbank":"mask","AudioAmp":"navy"}[dev]
    slots=drills(mounts,.064)
    if dev=="GaN100W": slots.append(shift(rect(.042,.44,.02),-.07,-.25))
    edge=rect(w,d,r)
    if dev=="DroneFC":
        # Narrow waist between four vibration-isolated mounting ears.
        q=[(.0,-.81),(.53,-.81),(.63,-.925),(.815,-.925),(.942,-.78),
           (.942,-.59),(.83,-.48),(.83,-.21),(.955,-.15),(.955,.15),
           (.83,.21),(.83,.48),(.942,.59),(.942,.78),(.815,.925),
           (.63,.925),(.53,.81),(0,.81)]
        edge=q+[(-x,z) for x,z in reversed(q[1:-1])]
    elif dev=="GaN100W":
        edge=[(-.96,-.51),(-.73,-.755),(.63,-.755),(.63,-.68),
              (.88,-.68),(.96,-.58),(.96,.53),(.74,.755),(-.63,.755),
              (-.63,.67),(-.88,.67),(-.96,.53)]
    elif dev=="AudioAmp":
        edge=[(-1.215,-.45),(-1.08,-.62),(.97,-.62),(1.09,-.46),
              (1.09,-.20),(1.215,-.12),(1.215,.45),(1.06,.62),(-1.08,.62),(-1.215,.48)]
    elif dev=="MiniUPS":
        edge=[(-1.22,-.70),(-1.145,-.775),(.80,-.775),(.80,-.70),(1.13,-.70),
              (1.22,-.61),(1.22,.64),(1.09,.775),(-1.14,.775),(-1.22,.69)]
    profile("Routed laminate",(0,.020,0),edge,.052,mask,holes=slots)
    for x,z in mounts: disk("Plated mounting eye",x,.047,z,.091,.004,"gold",hole=.064)
    layout=layouts[dev]
    factor=dimensions[item]["scale"]
    for px,pz,sid,label in layout["pads"]:
        x,z,component=layout["sockets"][sid]
        if component=="Battery18650": px=x+(.5*65/(280*factor)+.055)*(1 if px>x else -1)
        a=(x*ax,z*az);b=(px*ax,pz*az)
        elbow=(a[0]+(b[0]-a[0])*.42,a[1])
        for p,q in ((a,elbow),(elbow,b)):
            if math.dist(p,q)>.008:strip("Copper under mask",p,q,.047,.018,.002,"jade")
    # Populate footprints with metal lands visible around the installed parts.
    for x,z,component in layout["sockets"].values():
        x*=ax;z*=az
        ratio=dimensions[component]["scale"]/factor
        if component=="ControllerIC":
            for side in (-1,1):
                for k in range(8): plate("SOIC land",x+(k-3.5)*.047*ratio,.049,z+side*.13*ratio,.028*ratio,.075*ratio,.004,"tin")
        elif component=="GyroIMU":
            for side in (-1,1):
                for k in range(4):plate("LGA land",x+(k-1.5)*.042*ratio,.049,z+side*.095*ratio,.024*ratio,.041*ratio,.004,"gold")
    # An edge header on the flight controller and power terminals on the UPS.
    if dev=="DroneFC":
        for k in range(8):disk("Harness eyelet",-.54+k*.145,.048,-.79,.051,.005,"gold",hole=.024)
    if dev=="MiniUPS":
        plate("DC jack block",1.09,.145,.40,.25,.28,.19,"insulator",.035)
        disk("Barrel jack",1.23,.15,.40,.102,.10,"nickel","X",.066)
    # Decoupling banks and ground stitching in unused edge lanes.
    lanes={"AudioAmp":(-.42,.50),"DroneFC":(-.32,.68),"Powerbank":(-.40,.48),
           "MiniUPS":(-.42,.61),"GaN100W":(-.38,.60)}
    lx,lz=lanes[dev]
    for j in range(5):
        xx=lx+j*.11
        plate("MLCC",xx,.065,lz,.052,.086,.034,"linen",.007)
        for sign in (-1,1):
            plate("End terminal",xx,.065,lz+sign*.038,.055,.02,.036,"tin",.004)
    for j in range(9):
        disk("Ground stitching",lx+j*.062,.047,lz+.065,.017,.002,"gold",hole=.009,n=12)
    if dev=="DroneFC":
        plate("Harness shroud",-.18,.111,-.648,.49,.15,.127,"ceramic",.018,
              holes=[rect(.415,.093,.009)])
        for k in range(6):plate("Harness pin",-.346+k*.066,.082,-.649,.018,.055,.067,"gold")
    text={"Powerbank":"2S   /   CHARGE","DroneFC":"FC   /   IMU","AudioAmp":"LINE   /   OUT",
          "GaN100W":"PD   /   SEC","MiniUPS":"DC   /   BACKUP"}[dev]
    legend(text,.03,.051,-mz+.037,.053,"cream")
    # Local regulator networks. Reserve the tool-access area around each test pad.
    used=[(x*ax,z*az,{"Battery18650":.43,"TransformerHF":.29}.get(c,.22)) for x,z,c in layout["sockets"].values()]
    used += [(x*ax,z*az,.106) for x,z,_,_ in layout["pads"]]+[(x,z,.15) for x,z in mounts]
    for gz in range(-2,3):
        for gx in range(-4,5):
            x=gx*.213;z=gz*.195
            if any(math.hypot(x-a,z-b)<radius+.056 for a,b,radius in used):continue
            if abs(z-lz)<.13 and lx-.08<x<lx+.56:continue
            plate("Bias resistor",x,.063,z,.074,.040,.028,"carbon",.004)
            for side in (-1,1):plate("Termination",x+side*.034,.063,z,.014,.042,.030,"tin")
            strip("Signal track",(x+.035,z),(x+.10,z+.065),.047,.009,.002,"jade")
    item="Case_"+dev;section="Base"
    # Perimeter and mounting points follow the device, not a common enclosure.
    W,D=w+.17,d+.16
    outer=rect(W,D,min(.35,r+.055))
    inner=rect(W-.12,D-.12,max(.035,r-.005))
    H={"DroneFC":.49,"GaN100W":.84,"AudioAmp":.53,"MiniUPS":.56,"Powerbank":.45}[dev]
    if dev=="DroneFC":
        # An open vibration-isolated stack; no battery-box side walls.
        for x,z in mounts:
            disk("Isolation bush",x,.095,z,.128,.20,"insulator",hole=.061)
            disk("Hex spacer",x,.295,z,.089,.30,"umber",hole=.044,n=6)
        section="Cover"
        for x,z in mounts:
            strip("Fork arm",(.16*(1 if x>0 else -1),0),(x,z),H-.03,.13,.06,"oxide")
            disk("Mount collar",x,H-.03,z,.115,.06,"oxide",hole=.05)
        profile("Sensor guard",(0,H-.03,0),[(-.40,-.15),(-.18,-.30),(.27,-.20),(.46,0),(.24,.20),(-.18,.30),(-.40,.13)],.06,"carbon",holes=[rect(.31,.12,.05)])
    else:
        if dev!="Powerbank":profile("Base tray",(0,-.035,0),outer,.075,"oxide")
        # Separate port endplate with a punched connector aperture.
        port=layout["sockets"].get("USBC1",layout["sockets"].get("Jack1"))
        portz=port[1]*az
        py=.048+(3.58 if dev=="AudioAmp" else 1.60)/(280*factor)
        apertures=[shift(circle(3.60/(280*factor)),portz,py-H/2)] if dev=="AudioAmp" else [shift(rect(9.35/(280*factor),3.8/(280*factor),1.65/(280*factor)),portz,py-H/2)]
        if dev=="MiniUPS":apertures.append(shift(circle(.101),.4,.15-H/2))
        side={"AudioAmp":"carbon","Powerbank":"nickel","MiniUPS":"linen","GaN100W":"cream"}[dev]
        # Long side rails, joined with a radiused back and removable connector bezel.
        if dev=="Powerbank":
            cross=rect(D,H,.21)
            profile("Extruded sleeve",(0,H/2,0),cross,W-.10,side,"X",[rect(D-.10,H-.085,.17)])
            profile("Tail plug",(-W/2+.032,H/2,0),cross,.064,"carbon","X")
            section="Cover"
            profile("I/O gasket",(W/2-.025,H/2,0),cross,.050,"carbon","X",apertures)
        else:
            # Open-front U section with a punched endplate in the remaining gap.
            if dev=="AudioAmp":
                for k in (-1,1):plate("Side rail",0,H/2,k*(D/2-.04),W-.085,.085,H,side,.033)
                plate("Rear wall",-W/2+.035,H/2,0,.07,D-.09,H,side,.025)
                profile("Connector face",(W/2-.03,H/2,0),rect(D,H,.04),.060,side,"X",apertures)
            if dev in ("MiniUPS","GaN100W"):
                corner=.25 if dev=="GaN100W" else .14
                shellbody=shell("Formed housing",[(W-.09,D-.09,corner,-.014),(W,D,corner,.072),
                    (W,D,corner,H-.095),(W-.065,D-.065,corner,H-.035)],side,.065)
                for a in apertures:
                    carve(shellbody,"End opening",(W/2,H/2,0),a,.25,"X")
                if dev=="MiniUPS":
                    shell("Impact bumper",[(W+.018,D+.018,.15,.036),(W+.018,D+.018,.15,.108)],"oxide",.041)
            section="Cover"
            if dev=="AudioAmp":
                profile("Heatsink base",(0,H-.032,0),outer,.064,"carbon",holes=drills(mounts,.05))
                for sidewall in (-1,1):
                    for j in range(4):plate("Side cooling flange",0,.10+j*.111,sidewall*(D/2+.030),W-.18,.14,.037,"oxide",.015)
                for k in range(13):
                    profile("Extrusion fin",((k-6)*.167,H+.062,0),[(-D*.32,-.064),(D*.32,-.064),(D*.29,.057),(-D*.29,.057)],.040,"oxide","X")
                disk("Volume dial",-.68,.23,D/2+.132,.175,.24,"nickel","Z")
                plate("Pointer",-.68,.335,D/2+.257,.022,.082,.009,"carbon",axis="Z")
            if dev=="MiniUPS":
                vents=[shift(rect(.046,.56,.021),.29+k*.103,0) for k in range(7)]
                profile("Vented service deck",(0,H-.03,0),rect(W-.061,D-.061,.14),.06,"linen",holes=drills(mounts,.05)+vents)
                plate("Battery access hatch",-.57,H+.008,0,.88,1.14,.028,"jade",.10)
                for k in (-1,1):
                    for j in (-1,1):
                        profile("Wall lug",(k*(W/2+.07),-.048,j*.45),rect(.31,.25,.11),.048,"oxide",holes=[shift(circle(.046),k*.065,0)])
            if dev=="GaN100W":
                profile("Moulded lid",(0,H-.029,0),rect(W-.069,D-.069,.25),.058,"cream",holes=drills(mounts,.05))
                legend("100 W   /   PD",0,H+.003,.43,.079,"oxide")
                for z in (-.32,.32):
                    disk("Plug insulation", -W/2-.08,.37,z,.077,.18,"insulator","X")
                    disk("Plug pin",-W/2-.35,.37,z,.062,.43,"nickel","X")
        if dev=="Powerbank":
            legend("CELL   /   2S",-.68,H+.003,.13,.063,"carbon")
            for k in range(4):disk("Charge indicator",.71+k*.095,H+.003,-.16,.023,.008,"mint")
        for x,z in mounts:
            section="Base"
            disk("Threaded standoff",x,H/2,z,.085,H-.04,"nickel",hole=.046)

# SOIC-16: formed gull-wing leads, mould draft, and a pin-one dimple.
item="ControllerIC";section="Base"
plate("Mould compound",0,-.003,0,.39,.155,.074,"carbon",.021)
disk("Pin one",-.146,.036,-.046,.014,.003,"oxide")
for side in (-1,1):
    for i in range(8):
        # Profile seen from the end: shoulder, bent lead and solder foot.
        leg=[(.065,.008),(.096,.008),(.108,-.031),(.14,-.031),(.14,-.041),(.10,-.041),(.088,-.003),(.065,-.003)]
        profile("Formed lead",((i-3.5)*.047,-.011,0),[(side*z,y) for z,y in leg],.020,"tin","X")

item="GyroIMU"
plate("MEMS substrate",0,.008,0,.220,.175,.028,"mask",.008)
plate("LGA cap",0,.033,0,.196,.150,.030,"tin",.018)
disk("Index",-.072,.050,-.045,.012,.003,"carbon")
for side in (-1,1):
    for k in range(4):plate("Castellated terminal",(k-1.5)*.044,-.003,side*.082,.022,.023,.022,"gold")

item="GaNFet"
plate("Leadless thermal package",0,.026,0,.30,.193,.064,"carbon",.020)
plate("Drain paddle",0,-.010,0,.23,.123,.010,"copper",.01)
for side in (-1,1):
    for i in range(4):plate("Contact",(i-1.5)*.064,-.006,side*.096,.043,.044,.017,"tin",.004)
disk("Gate index",-.11,.060,-.06,.012,.003,"oxide")

item="SMDFuse"
plate("Ceramic element",0,.041,0,.198,.089,.085,"ceramic",.014)
for side in (-1,1):plate("Wrap termination",side*.095,.041,0,.045,.095,.089,"tin",.009)
plate("Fuse index",0,.086,0,.027,.052,.003,"jade")

# Retain original meshes with sound package geometry; add formed terminals and fittings.
item="Battery18650"
disk("Positive insulator",-.338,-.0067,0,.083,.009,"cream","X",.050)
item="Capacitor"
disk("Scored aluminium vent",0,.140,0,.083,.005,"tin")
for k in range(3):
    a=k*2*pi/3;strip("Pressure relief score",(0,0),(.067*cos(a),.067*sin(a)),.144,.006,.002,"oxide")
item="MosfetTO220"
for x in (-.081,0,.081):plate("Solder foot",x,.034,.026,.024,.074,.013,"tin",.003)
item="ToroidCoil"
for x in (-.083,.083):plate("Tinned winding end",x,.040,.024,.039,.090,.016,"tin",.008)
item="USBC"
for z in (-.143,.143):
    for x in (-.070,.070):plate("Shell anchor",x,-.001,z,.049,.052,.018,"tin",.008)
item="AudioJack35"
disk("Panel nut",.176,.085,0,.095,.026,"nickel","X",.064,n=6)
item="TransformerHF"
plate("Insulation tape",0,.328,0,.326,.22,.021,"linen",.012)

# Bench stereoscope. Units here are world studs (280 mm per stud).
item="WorkshopScope";section="Stand"
plate("Weighted foot",0,.045,0,.61,.69,.09,"oxide",.09)
for x in (-.21,.21):
    for z in (-.25,.25):disk("Elastomer foot",x,.013,z,.055,.026,"insulator")
disk("Pillar socket",0,.11,0,.112,.105,"carbon")
disk("Ground column",0,.615,0,.046,1.00,"nickel")
disk("Retaining cap",0,1.117,0,.057,.032,"oxide")
disk("Height stop",0,.78,0,.079,.065,"carbon",hole=.046)
section="Carriage"
plate("Boom slider",.035,.875,0,.20,.18,.16,"oxide",.03)
for z in (-.041,.041):disk("Boom rail",.36,.892,z,.026,.66,"nickel","X")
plate("Focus gearbox",.659,.86,0,.20,.205,.23,"cream",.045)
for z in (-.133,.133):
    disk("Coarse focus",.648,.863,z,.089,.066,"carbon","Z")
    disk("Fine focus",.648,.863,z*1.32,.043,.033,"nickel","Z")
disk("Objective carrier",.70,.71,0,.116,.25,"cream")
disk("Objective barrel",.70,.56,0,.100,.105,"carbon")
disk("Illuminator ring",.70,.500,0,.115,.032,"nickel",hole=.063)
disk("Front element",.70,.512,0,.061,.013,"jade")
plate("Stereo prism head",.70,.895,0,.32,.23,.19,"cream",.076)
def eyepiece(x,z):
    from mathutils import Matrix
    for h,length,r,finish in ((.0,.22,.047,"oxide"),(.15,.13,.053,"carbon"),(.217,.023,.061,"insulator"),(.232,.008,.039,"jade")):
        disk("Ocular",0,0,0,r,length,finish)
        ob=parts[(item,section,finish)][-1]
        mat=Matrix.Translation(Vector((x,-z,.98))) @ Matrix.Rotation(math.radians(-28),4,"X") @ Matrix.Translation(Vector((0,0,h+.07)))
        for v in ob.data.vertices:v.co=mat @ v.co
for x in (.62,.78):eyepiece(x,.025)

item="DesolderWick";section="Tool"
# The free end is the local origin. A two-flange reel sits behind the working tip.
for side in (-1,1):disk("Spool flange",-.104,.058,side*.020,.060,.009,"jade","Z",.018)
disk("Copper winding",-.104,.058,0,.053,.031,"copper","Z",.018)
profile("Woven ribbon",(-.048,.006,0),[(-.057,.012),(-.055,.019),(.048,-.002),(.048,-.006)],.014,"copper","Z")

# Group geometry by material. One draw mesh per finish and assembly group.
manifest={}
for (item,section,mat),obs in parts.items():
    bpy.ops.object.select_all(action="DESELECT")
    if not obs:continue
    for ob in obs:ob.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1:bpy.ops.object.join()
    ob=obs[0];ob.name=item+"__"+section+"__"+mat;ob.data.name=ob.name
    coords=[v.co for v in ob.data.vertices]
    lo=Vector([min(v[i] for v in coords) for i in range(3)])
    hi=Vector([max(v[i] for v in coords) for i in range(3)])
    mid=(lo+hi)/2;dim=hi-lo
    manifest[ob.name]=[list((mid.x,mid.z,-mid.y)),list((dim.x,dim.z,dim.y)),rgb[mat]]
bpy.ops.export_scene.gltf(filepath=str(out/"electronics_refit.glb"),export_format="GLB",export_yup=True)
Path(tempfile.gettempdir(),"tf_electronics_parts.json").write_text(json.dumps(spec))
Path(tempfile.gettempdir(),"tf_electronics_meshes.json").write_text(json.dumps(manifest))



# Keep an editable Blender scene arranged by device for inspection and further work.
# Reassemble retained Blender meshes with their fitted geometry before saving the metric scene.
from mathutils import Matrix
for filename in ("tf_components_hq_v3.glb","tf_components_v4.glb","tf_components_v5.glb"):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(out/filename))
    for ob in set(bpy.data.objects)-before:
        if ob.type!="MESH":continue
        original=ob.data.name.split(".")[0]
        match=next(((key,d["legacy"][original]) for key,d in dimensions.items()
                    if original in d["legacy"] and not bpy.data.objects.get(key+"__Source__"+original)),None)
        if not match:
            bpy.data.objects.remove(ob,do_unlink=True);continue
        key,(center,size)=match
        coords=[ob.matrix_world @ vert.co for vert in ob.data.vertices]
        lo=Vector([min(v[i] for v in coords) for i in range(3)])
        hi=Vector([max(v[i] for v in coords) for i in range(3)])
        mid=(lo+hi)/2; ext=hi-lo
        for vert,v in zip(ob.data.vertices,coords):
            x,y,z=[(v[i]-mid[i])/max(.000001,ext[i]) for i in range(3)]
            vert.co=(center[0]+x*size[0],-center[2]+y*size[2],center[1]+z*size[1])
        ob.parent=None;ob.matrix_world=Matrix.Identity(4);ob.name=key+"__Source__"+original
bpy.context.scene.unit_settings.system="METRIC"
bpy.context.scene.unit_settings.length_unit="MILLIMETERS"
for index, item_name in enumerate(dict.fromkeys(key[0] for key in parts)):
    collection=bpy.data.collections.new(item_name)
    bpy.context.scene.collection.children.link(collection)
    for obj in [o for o in bpy.context.scene.objects if o.name.startswith(item_name+"__")]:
        for parent in list(obj.users_collection): parent.objects.unlink(obj)
        collection.objects.link(obj)
        obj.scale*=.28*dimensions.get(item_name,{"scale":1})["scale"]
        obj.location.x=(index%4)*.36
        obj.location.y=-(index//4)*.31
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        view=area.spaces.active
        view.region_3d.view_distance=2.1
        view.region_3d.view_location=(.55,-.74,0)
        view.shading.color_type="MATERIAL"
        view.overlay.show_floor=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/"electronics_refit.blend"))




