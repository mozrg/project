"""Author the Tech Foundry garage refit in Blender and export a Roblox GLB."""

import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_workspace_pack import add_box, add_cyl, add_strut, make_mat, new_mesh_obj


OUTPUT = Path(__file__).resolve().parent / "garage_refit"
STUD = 0.28
FINISHES = {
    "Zinc": ((151, 159, 160), 0.72, 0.48, "Metal"),
    "Steel": ((73, 85, 88), 0.63, 0.49, "Metal"),
    "Graphite": ((43, 46, 49), 0.32, 0.40, "Metal"),
    "Carbon": ((30, 33, 35), 0.10, 0.63, "SmoothPlastic"),
    "Aluminum": ((135, 142, 141), 0.65, 0.36, "Metal"),
    "Amber": ((219, 166, 86), 0.06, 0.50, "SmoothPlastic"),
    "Light": ((208, 224, 210), 0.00, 0.46, "Neon"),
    "Board": ((55, 83, 65), 0.16, 0.49, "SmoothPlastic"),
    "Glass": ((71, 86, 87), 0.03, 0.24, "SmoothPlastic"),
    "Powder": ((38, 41, 44), 0.12, 0.48, "SmoothPlastic"),
    "Trim": ((50, 54, 56), 0.18, 0.45, "SmoothPlastic"),
    "Mesh": ((45, 48, 50), 0.16, 0.55, "SmoothPlastic"),
    "Circuit": ((28, 39, 37), 0.05, 0.57, "SmoothPlastic"),
    "Trace": ((65, 74, 59), 0.16, 0.54, "SmoothPlastic"),
    "Blade": ((63, 69, 70), 0.04, 0.52, "SmoothPlastic"),
    "Guard": ((57, 66, 68), 0.19, 0.58, "SmoothPlastic"),
    "Gunmetal": ((90, 101, 104), 0.31, 0.49, "SmoothPlastic"),
    "Copper": ((123, 88, 53), 0.38, 0.48, "SmoothPlastic"),
    "RedPaint": ((166, 34, 36), 0.15, 0.39, "SmoothPlastic"),
    "Ivory": ((213, 206, 182), 0.00, 0.69, "SmoothPlastic"),
    "Vermilion": ((143, 66, 49), 0.47, 0.49, "Metal"),
    "BlueGray": ((79, 121, 129), 0.06, 0.53, "SmoothPlastic"),
    "Olive": ((102, 111, 83), 0.04, 0.58, "SmoothPlastic"),
    "Cardboard": ((155, 126, 87), 0.00, 0.82, "Cardboard"),
    "Paper": ((212, 201, 167), 0.00, 0.78, "SmoothPlastic"),
    "Rubber": ((37, 38, 38), 0.02, 0.85, "Rubber"),
}


def to_blender(world):
    x, y, z = world
    return Vector((x, -z, y))


def to_world(local):
    x, y, z = local
    return (x, z, -y)


def plane_point(center, axis, depth, u, v):
    x, y, z = center
    if axis == "x":
        return (x + depth, y + v, z + u)
    if axis == "y":
        return (x + u, y + depth, z + v)
    return (x + u, y + v, z + depth)


def chamfered_rect(width, height, corner):
    a, b = width / 2, height / 2
    return [(-a + corner, -b), (a - corner, -b), (a, -b + corner), (a, b - corner),
            (a - corner, b), (-a + corner, b), (-a, b - corner), (-a, -b + corner)]


def circle(radius, segments):
    return [(radius * math.cos(math.tau * i / segments), radius * math.sin(math.tau * i / segments))
            for i in range(segments)]


class ModelKit:
    """Batch small fittings by finish while keeping articulated meshes separate."""

    def __init__(self):
        self.meshes = {}
        self.rotors = {}

    def batch(self, region, finish):
        key = (region, finish)
        if key not in self.meshes:
            self.meshes[key] = bmesh.new()
        return self.meshes[key]

    def box(self, region, finish, center, size, bevel=0.012, spin=None):
        size = (size[0], size[2], size[1])
        rotation = None if spin is None else Matrix.Rotation(spin[1], 3, to_blender(spin[0])).to_euler()
        add_box(self.batch(region, finish), size, to_blender(center), bevel, rotation)

    def cylinder(self, region, finish, center, radius, depth, axis=(0, 1, 0), segments=24, bevel=0.0):
        rotation = Vector((0, 0, 1)).rotation_difference(to_blender(axis).normalized()).to_euler()
        add_cyl(self.batch(region, finish), radius, depth, segs=segments, center=to_blender(center),
                rot_euler=rotation, bevel_caps=bevel)

    def strut(self, region, finish, p1, p2, radius=0.025, segments=8):
        add_strut(self.batch(region, finish), to_blender(p1), to_blender(p2), radius, segments, joint_ends=False)

    def connect_profiles(self, region, finish, profiles, cap=True, closed=False):
        mesh = self.batch(region, finish)
        rings = [[mesh.verts.new(to_blender(vertex)) for vertex in profile] for profile in profiles]
        if cap:
            mesh.faces.new(rings[0][::-1])
            mesh.faces.new(rings[-1])
        for first, second in zip(rings, rings[1:] + rings[:1] if closed else rings[1:]):
            for i in range(len(first)):
                j = (i + 1) % len(first)
                mesh.faces.new([first[i], first[j], second[j], second[i]])

    def housing(self, region, finish, cx, cz, rings):
        self.connect_profiles(region, finish, [
            [plane_point((cx, y, cz), "y", 0, u, v)
             for u, v in chamfered_rect(width, depth, .025)]
            for y, width, depth in rings
        ])

    def plate(self, region, finish, center, axis, thickness, profile):
        self.connect_profiles(region, finish, [
            [plane_point(center, axis, side, u, v) for u, v in profile]
            for side in (-thickness / 2, thickness / 2)
        ])

    def frame(self, region, finish, center, axis, thickness, outer, inner):
        assert len(outer) == len(inner)
        self.connect_profiles(region, finish, [
            [plane_point(center, axis, depth, u, v) for u, v in outline]
            for depth, outline in ((-thickness/2, outer), (thickness/2, outer),
                                   (thickness/2, inner), (-thickness/2, inner))
        ], cap=False, closed=True)

    def vented_plate(self, region, center, axis, columns, rows, pitch):
        mesh = self.batch(region, "Mesh")
        # The solid web joins adjacent cells, with an actual opening through each cell.
        square = [(u / max(abs(u), abs(v)), v / max(abs(u), abs(v))) for u, v in circle(1, 8)]
        hole = circle(pitch * .335, 8)
        for row in range(rows):
            v = (row - (rows - 1) / 2) * pitch
            for col in range(columns):
                u = (col - (columns - 1) / 2) * pitch
                rim = [mesh.verts.new(to_blender(plane_point(center, axis, 0, u + a*pitch/2, v + b*pitch/2)))
                       for a, b in square]
                loops = [[mesh.verts.new(to_blender(plane_point(center, axis, -depth, u+a, v+b)))
                          for a, b in hole] for depth in (0, .005)]
                for i in range(8):
                    j = (i + 1) % 8
                    mesh.faces.new([rim[i], rim[j], loops[0][j], loops[0][i]])
                    mesh.faces.new([loops[0][i], loops[0][j], loops[1][j], loops[1][i]])
        bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=.00003)

    def round_profile(self, region, finish, center, axis, rings, segments=32):
        self.connect_profiles(region, finish, [
            [plane_point(center, axis, depth, u, v) for u, v in circle(radius, segments)]
            for depth, radius in rings
        ])

    def pipe(self, region, finish, path, radius, segments=10):
        points = [Vector(p) for p in path]
        profiles = []
        for i, point in enumerate(points):
            tangent = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            up = (Vector((0, 0, 1)) if abs(tangent.z) < .9 else Vector((1, 0, 0)))
            across = tangent.cross(up).normalized()
            up = across.cross(tangent).normalized()
            profiles.append([point + across * u + up * v for u, v in circle(radius, segments)])
        self.connect_profiles(region, finish, profiles)

    def rotor(self, name, center, radius, axis, blades):
        self.rotors[f"TF_{name}_Blade"] = (center, {"x": (1,0,0), "y": (0,1,0), "z": (0,0,1)}[axis])
        self.round_profile(name, "Blade", center, axis, [
            (-radius*.13, radius*.31), (radius*.10, radius*.31), (radius*.18, radius*.265)
        ], 28)
        for n in range(blades):
            angle = math.tau * n / blades
            outline = [(math.cos(angle + a) * radius * r, math.sin(angle + a) * radius * r)
                       for r, a in ((.27,-.34),(.59,-.25),(.87,-.06), (1,.18),(.94,.40),
                                    (.78,.43),(.52,.31),(.28,.20))]
            self.connect_profiles(name, "Blade", [
                [plane_point(center, axis, depth + u*.1, u, v) for u, v in outline]
                for depth in (-.012, .012)
            ])


def make_ducts(kit):
    y, z = 10.62, -11.40
    join_x = 10.64
    seams = (-15.51, -12.34, -9.17, -6.00, -2.83, .34, 3.51, 6.68, join_x)
    for start, end in zip(seams, seams[1:]):
        kit.plate("HVACTrunk", "Zinc", ((start + end) / 2, y, z), "x",
                  end - start - .008, chamfered_rect(1.12, .94, .031))
    for x in seams[1:]:
        kit.frame("HVACFlanges", "Gunmetal", (x, y, z), "x", .076,
                  chamfered_rect(1.20, 1.02, .045), chamfered_rect(1.111, .933, .031))
        for side in (-1, 1):
            kit.cylinder("HVACFasteners", "Aluminum", (x, y - .508, z + side*.51), .025, .024, segments=8)
    for x in (-13.93, -7.55, -1.16, 5.17, 9.62):
        kit.box("HVACSupports", "Guard", (x, 10.114, z), (.135, .074, 1.50), .012)
        for side in (-.679, .679):
            kit.cylinder("HVACSupports", "Guard", (x, 11.308, z + side), .025, 2.36, segments=12)
            kit.box("HVACFasteners", "Aluminum", (x, 12.493, z + side), (.29, .059, .18), .012)
            kit.cylinder("HVACFasteners", "Aluminum", (x, 10.076, z + side), .051, .060, segments=8)

    kit.housing("HVACTransition", "Zinc", .65, z, [(8.39,.78,.68),(10.17,.78,.68)])
    kit.frame("HVACFlanges", "Gunmetal", (.65,10.136,z), "y", .07,
              chamfered_rect(.94,.86,.055), chamfered_rect(.77,.675,.025))
    kit.housing("ExtractorHood", "Gunmetal", .65, z,
                [(7.91,2.18,1.43),(8.03,2.18,1.43),(8.48,.80,.70)])
    kit.frame("ExtractorRim", "Gunmetal", (.65,7.885,z), "y", .074,
              chamfered_rect(2.17,1.42,.025), chamfered_rect(1.95,1.21,.026))
    kit.box("ExtractorFilter", "Carbon", (.65,7.864,z), (1.97,.025,1.24))
    for i in range(13):
        kit.box("ExtractorFilter", "Guard", (-.25 + i*.15,7.846,z), (.035,.023,1.20), .005)

    radius = .84
    elbow = []
    for n in range(9):
        angle = math.pi/2 * n/8
        x = join_x + radius * math.sin(angle)
        height = y - radius + radius * math.cos(angle)
        half_profile = chamfered_rect(1.12 - .21*n/8, .94 - .16*n/8, .031)
        elbow.append([(x+v*math.sin(angle), height+v*math.cos(angle), z+u) for u,v in half_profile])
    kit.connect_profiles("VentElbow", "Zinc", elbow)
    fan_x, fan_y = join_x + radius, 8.39
    kit.connect_profiles("VentDrop", "Zinc", [
        [plane_point((fan_x, height, depth), "y", 0, u, v) for u,v in chamfered_rect(w,d,.031)]
        for height,depth,w,d in ((9.81,z,.78,.91),(9.58,-11.52,.78,.87),
                                 (9.24,-12.43,.87,.62),(9.166,-12.43,.87,.62))
    ])
    kit.frame("VentGasket", "Gunmetal", (fan_x,9.184,-12.43), "y", .06,
              chamfered_rect(1.04,.76,.048), chamfered_rect(.84,.603,.031))

    guard_center = (fan_x, fan_y, -12.112)
    kit.plate("VentBack", "Guard", (fan_x,fan_y,-13.058), "z", .115, chamfered_rect(1.72,1.60,.077))
    kit.frame("VentCabinet", "Gunmetal", (fan_x,fan_y,-12.581), "z", .958,
              chamfered_rect(1.68,1.58,.068), chamfered_rect(1.55,1.44,.061))
    outer = [(u/max(abs(u),abs(v))*.839, v/max(abs(u),abs(v))*.788) for u,v in circle(1,48)]
    kit.frame("VentFace", "Gunmetal", guard_center, "z", .073, outer, circle(.659,48))
    kit.frame("VentCollar", "Guard", (fan_x,fan_y,-12.234), "z", .163, circle(.688,48), circle(.595,48))
    kit.rotor("VentRotor", (fan_x,fan_y,-12.214), .576, "z", 7)
    for r in (.16,.268,.376,.485,.594):
        z_guard = -12.061 - r*.024
        kit.frame("VentGuard", "Guard", (fan_x,fan_y,z_guard), "z", .025,
                  circle(r+.010,48), circle(r-.010,48))
    for i in range(4):
        theta = math.pi/4 + math.tau*i/4
        u,v = math.cos(theta), math.sin(theta)
        kit.strut("VentGuard", "Guard", (fan_x+.068*u,fan_y+.068*v,-12.051),
                  (fan_x+.70*u,fan_y+.70*v,-12.075), .013, 8)
    kit.cylinder("VentGuard", "Guard", (fan_x,fan_y,-12.052), .071,.027,(0,0,1),24)
    for dx in (-.691,.691):
        for dy in (-.642,.642):
            kit.cylinder("VentFasteners", "Aluminum", (fan_x+dx,fan_y+dy,-12.071), .032,.022,(0,0,1),10)
    kit.box("VentStatus", "Amber", (fan_x+.56,fan_y-.698,-12.067), (.074,.022,.022), .005)


def make_computer(kit):
    x, y, z = -11.76, 4.27, -5.53

    def pos(dx, dy, dz):
        return (x + dx, y + dy, z + dz)

    def box(region, finish, location, size, bevel=.012):
        kit.box("PC" + region, finish, pos(*location), size, bevel)

    # Folded chassis with a bottom PSU compartment and a flush glass panel.
    box("Chassis", "Powder", (0,-.724,0), (1.65,.082,.825), .02)
    box("Chassis", "Powder", (-.794,-.374,0), (.046,.776,.825), .015)
    box("Chassis", "Powder", (-.004,0,-.390), (1.58,1.49,.049), .012)
    kit.frame("PCRearPanel", "Powder", pos(-.794,.384,0), "x", .046,
              chamfered_rect(.825,.751,.027), chamfered_rect(.380,.418,.026))
    kit.vented_plate("PCRearMesh", pos(-.812,.384,0), "x", 10, 11, .039)
    for i in range(4):
        box("RearSlots", "Gunmetal", (-.823,-.09-i*.074,.062), (.020,.044,.480), .008)
        box("RearSlotMouths", "Carbon", (-.835,-.09-i*.074,.062), (.018,.019,.408), .003)
    box("RearPowerSocket", "Carbon", (-.825,-.626,.190), (.024,.091,.126), .009)
    box("RearPowerSwitch", "Gunmetal", (-.828,-.626,.055), (.025,.060,.041), .005)
    psu_hole_x, psu_hole_z = .350, .043
    psu_cover = chamfered_rect(1.55,.765,.027)
    psu_hole = [(u+psu_hole_x+.035,v+psu_hole_z) for u,v in chamfered_rect(.223,.172,.027)]
    kit.frame("PCPSUCover", "Trim", pos(-.035,-.474,0), "y", .025, psu_cover, psu_hole)
    for dz in (-.370,.370):
        box("PSUSide", "Powder", (-.035,-.574,dz), (1.53,.195,.024), .006)
    box("PSUSide", "Powder", (.725,-.574,0), (.024,.195,.745), .006)
    kit.frame("PCPSUGrommet", "Rubber", pos(psu_hole_x,-.458,psu_hole_z), "y", .024,
              chamfered_rect(.240,.188,.029), chamfered_rect(.176,.122,.019))
    kit.frame("PCSideFrame", "Powder", pos(-.008,.09,.389), "z", .061,
              chamfered_rect(1.593,1.388,.033), chamfered_rect(1.465,1.224,.027))
    box("LowerRail", "Powder", (-.011,-.634,.381), (1.589,.266,.064), .012)
    kit.plate("PCWindow", "Glass", pos(-.008,.09,.416), "z", .019,
              chamfered_rect(1.483,1.244,.028))
    for dx in (-.65,.63):
        for dz in (-.28,.28):
            box("FootMold", "Powder", (dx,-.787,dz), (.242,.073,.155), .016)
            box("Feet", "Rubber", (dx,-.832,dz), (.198,.029,.131), .006)

    # One recessed perforated panel, with the two intake fans mounted behind it.
    kit.frame("PCFrontBezel", "Powder", pos(.813,.075,0), "x", .099,
              chamfered_rect(.828,1.365,.034), chamfered_rect(.686,1.232,.029))
    kit.frame("PCFrontLip", "Trim", pos(.830,.075,0), "x", .025,
              chamfered_rect(.711,1.259,.025), chamfered_rect(.674,1.214,.020))
    kit.vented_plate("PCFrontMesh", pos(.833,.075,0), "x", 18, 32, .038)
    kit.plate("PCFrontLower", "Powder", pos(.816,-.646,0), "x", .100, chamfered_rect(.827,.222,.027))
    box("Badge", "Trim", (.869,-.643,.238), (.012,.019,.109), .004)

    def fan(number, location):
        center = pos(*location)
        outer = [(u/max(abs(u),abs(v))*.212, v/max(abs(u),abs(v))*.212) for u,v in circle(1,40)]
        mount_name = "PCRearFanFrame" if number == 3 else "PCFrontFanFrames"
        kit.frame(mount_name, "Carbon", center, "x", .080, outer, circle(.186,40))
        kit.rotor(f"PCFan{number}", center, .174, "x", 7)
        screw_x = location[0] - .069 if number == 3 else location[0] + .068
        for dy in (-.177,.177):
            for dz in (-.177,.177):
                kit.cylinder("PCFanScrews", "Gunmetal", pos(screw_x,location[1]+dy,location[2]+dz),
                             .014,.055,(1,0,0),12)

    fan(1,(.678,-.199,0))
    fan(2,(.678,.305,0))
    fan(3,(-.732,.384,0))
    for dz in (-.236,.236):
        box("FrontFanRail", "Powder", (.744,.052,dz), (.060,1.012,.060), .006)
    mount_profile = [(u/max(abs(u),abs(v))*.249, v/max(abs(u),abs(v))*.218) for u,v in circle(1,40)]
    for dy in (-.199,.305):
        kit.frame("PCFrontFanMount", "Trim", pos(.729,dy,0), "x", .028, mount_profile, circle(.189,40))

    # Recessed top vent and a separate I/O strip with actual dark socket mouths.
    kit.frame("PCTopCover", "Powder", pos(-.114,.766,0), "y", .070,
              chamfered_rect(1.444,.830,.037), chamfered_rect(1.027,.583,.028))
    kit.frame("PCTopLip", "Trim", pos(-.114,.782,0), "y", .024,
              chamfered_rect(1.073,.630,.027), chamfered_rect(1.017,.558,.023))
    kit.vented_plate("PCTopMesh", pos(-.114,.782,0), "y", 27, 15, .038)
    box("TopIO", "Powder", (.728,.765,0), (.254,.078,.818), .024)
    for dz,width in ((-.246,.091),(-.103,.091),(.051,.078)):
        kit.frame("PCPortRims", "Gunmetal", pos(.732,.802,dz), "y", .013,
                  chamfered_rect(.048,width,.009), chamfered_rect(.031,width-.024,.006))
        box("PortMouths", "Carbon", (.732,.800,dz), (.032,.018,width-.021), .005)
        if dz < 0:
            box("PortTongues", "Board", (.736,.807,dz), (.011,.018,width-.031), .003)
    kit.cylinder("PCButtonRing", "Gunmetal", pos(.731,.801,.262), .055,.020,segments=24)
    kit.cylinder("PCButton", "Powder", pos(.731,.811,.262), .044,.020,segments=24)
    kit.cylinder("PCLed", "Light", pos(.732,.821,.262), .013,.018,segments=16)

    box("BoardTray", "Trim", (-.187,.103,-.337), (1.074,1.140,.028), .006)
    for dx in (-.683,.322):
        box("BoardTrayMount", "Powder", (dx,.108,-.356), (.052,1.092,.040), .005)
    box("Board", "Circuit", (-.196,.125,-.285), (1.024,1.048,.036))
    for dx in (-.655,.265):
        for dy in (-.326,.116,.579):
            kit.cylinder("PCBoardStandoffs", "Copper", pos(dx,dy,-.313), .015,.022,(0,0,1),12)
            kit.cylinder("PCBoardScrews", "Gunmetal", pos(dx,dy,-.263), .012,.018,(0,0,1),12)
    box("BoardPorts", "Gunmetal", (-.734,.425,-.266), (.084,.397,.078), .010)
    for dy in (.294,.382,.477,.558):
        box("BoardPortFaces", "Trim", (-.780,dy,-.266), (.018,.054,.058), .003)
    box("CableFlange", "Trim", (.454,-.112,-.337), (.216,.632,.032), .005)
    box("CableFlange", "Trim", (.454,.537,-.337), (.216,.270,.032), .005)
    kit.frame("PCCableFlange", "Trim", pos(.454,.311,-.337), "z", .032,
              chamfered_rect(.216,.245,.025), chamfered_rect(.159,.186,.026))
    kit.frame("PCATXGrommet", "Rubber", pos(.454,.311,-.316), "z", .028,
              chamfered_rect(.180,.202,.027), chamfered_rect(.134,.155,.024))
    box("VRM", "Powder", (-.342,.619,-.211), (.459,.125,.105), .014)
    for i in range(8):
        box("VRM", "Gunmetal", (-.519+i*.051,.624,-.150), (.027,.075,.023), .004)

    # Air cooler, DIMMs and the edge of a finned graphics card.
    box("CoolerBase", "Copper", (-.217,.353,-.226), (.244,.240,.108), .015)
    for i in range(10):
        box("CoolerFins", "Gunmetal", (-.215,.195+i*.034,-.160), (.354,.019,.255), .004)
    box("CoolerCap", "Trim", (-.215,.353,-.011), (.366,.357,.025), .017)
    kit.frame("PCCoolerHub", "Carbon", pos(-.215,.353,.019), "z", .036, circle(.152,32), circle(.120,32))
    kit.rotor("PCCoolerRotor", pos(-.215,.353,.026), .114, "z", 7)
    for dx in (.082,.156):
        box("Memory", "Powder", (dx,.352,-.202), (.049,.399,.137), .007)
        box("MemoryCaps", "Gunmetal", (dx,.351,-.131), (.038,.345,.023), .005)
    box("BoardDetail", "Trim", (-.244,.088,-.233), (.552,.086,.059), .010)
    box("BoardDetail", "Gunmetal", (-.221,.091,-.194), (.473,.027,.022), .005)
    box("BoardDetail", "Trim", (.126,-.027,-.226), (.137,.137,.070), .009)
    for i in range(5):
        box("BoardDetail", "Gunmetal", (.079+i*.024,-.027,-.183), (.015,.110,.016), .002)
    for dx,dy in ((-.556,.124),(-.587,.047),(-.381,-.052),(-.209,-.014),(.244,.163)):
        box("BoardDetails", "Carbon", (dx,dy,-.252), (.039,.030,.025), .004)
        for direction in (-1,1):
            box("BoardContacts", "Gunmetal", (dx+direction*.023,dy,-.251), (.009,.019,.012), .002)
    for i in range(5):
        start = -.506 + i*.019
        outline = [(start,-.055),(start+.006,-.055),(start+.006,.000),
                   (start+.077,.060),(start+.138,.060),(start+.138,.065),
                   (start+.075,.065),(start,.004)]
        kit.plate("PCBoardTraces", "Trace", pos(0,0,-.266), "z", .003, outline)
    box("ATXHeader", "Carbon", (.280,.378,-.242), (.064,.171,.053), .006)
    box("ATXPlug", "Rubber", (.326,.378,-.228), (.058,.128,.055), .008)
    box("ATXLatch", "Trim", (.305,.378,-.194), (.041,.042,.015), .003)
    box("PCIeSocket", "Carbon", (-.328,-.176,-.248), (.656,.047,.048), .003)

    box("GPUBoard", "Circuit", (-.145,-.176,-.025), (1.096,.024,.467), .006)
    box("GPUBackplate", "Powder", (-.147,-.153,-.012), (1.103,.060,.477), .018)
    for i in range(20):
        box("GPUFins", "Gunmetal", (-.629+i*.051,-.2285,.073), (.017,.081,.325), .003)
    for index, dx in enumerate((-.4195, .1395), 1):
        outer = [(u * s, v * s) for u, v in circle(1, 48)
                 for s in [min(.2795 / max(abs(u), 1e-6), .2335 / max(abs(v), 1e-6))]]
        kit.frame("PCGPUShroud", "Powder", pos(dx,-.297,.001), "y", .056, outer, circle(.215,48))
        kit.frame("PCGPUIntakeRim", "Trim", pos(dx,-.325,.001), "y", .009, circle(.222,48), circle(.215,48))
        kit.rotor(f"PCGPUFan{index}", pos(dx,-.306,.001), .200, "y", 9)
        kit.cylinder("PCGPUAxles", "Gunmetal", pos(dx,-.275,.001), .030, .040, (0,1,0), 20)
        for angle in (0, math.tau/3, 2*math.tau/3):
            kit.strut("PCGPUMotorMount", "Carbon", pos(dx,-.265,.001),
                      pos(dx+.219*math.cos(angle),-.265,.001+.219*math.sin(angle)), .006, 8)
    box("GPUEdge", "Trim", (-.155,-.243,.240), (1.085,.050,.027), .006)
    box("GPUAccent", "Copper", (-.351,-.244,.254), (.245,.019,.018), .004)
    box("GPUSlotBracket", "Gunmetal", (-.774,-.229,-.018), (.027,.222,.467), .007)
    box("GPUSlotBracket", "Gunmetal", (-.724,-.175,-.018), (.114,.025,.430), .005)
    for dz in (-.180,.178):
        kit.cylinder("PCBracketScrews", "Gunmetal", pos(-.790,-.128,dz), .017,.024,(1,0,0),12)
    box("GPUBrace", "Powder", (-.14,-.451,.171), (.119,.023,.097), .004)
    box("GPUBrace", "Trim", (-.14,-.394,.171), (.050,.102,.043), .004)
    box("GPUBrace", "Rubber", (-.14,-.335,.171), (.080,.022,.067), .004)
    box("GPUConnector", "Carbon", (.314,-.179,.210), (.152,.052,.076), .006)
    box("GPUPlug", "Rubber", (.314,-.181,.257), (.145,.055,.045), .007)
    box("GPULatch", "Trim", (.314,-.150,.248), (.058,.015,.032), .003)
    for i in range(4):
        dx = i*.032
        kit.pipe("PCCables", "Rubber", [pos(a+dx,b,c) for a,b,c in
                 ((.266,-.182,.268),(.269,-.201,.290),(.274,-.233,.300),(.282,-.274,.289),
                  (.293,-.318,.259),(.304,-.357,.214),(.306,-.389,.164),(.306,-.419,.113),
                  (.307,-.455,.069),(.307,-.490,.045),(.307,-.535,.040))], .012)
    for i in range(4):
        dy = i*.029
        kit.pipe("PCCables", "Rubber", [pos(a,b+dy,c) for a,b,c in
                 ((.344,.334,-.220),(.372,.331,-.198),(.398,.317,-.191),(.421,.299,-.202),
                  (.440,.278,-.225),(.450,.267,-.263),(.452,.265,-.301),(.452,.265,-.365))], .011)


def make_storage(kit):
    x, z = 14.0, 2.0
    for xx in (12.93, 15.07):
        for zz in (-0.77, 4.77):
            kit.box("RackUprights", "Steel", (xx, 3.87, zz), (0.14, 6.45, 0.14), 0.022)
            kit.box("RackFeet", "Rubber", (xx, 0.66, zz), (0.26, 0.12, 0.31), 0.018)
    for height in (1.32, 3.92, 6.52):
        kit.box("RackShelves", "Zinc", (x, height, z), (2.33, 0.11, 5.82), 0.021)
        for xx in (12.855, 15.145):
            kit.box("RackBeams", "Steel", (xx, height - 0.09, z), (0.10, 0.17, 5.86), 0.018)
        for zz in (0.75, 3.23):
            kit.box("RackLabels", "Paper", (12.792, height - 0.07, zz), (0.014, 0.076, 0.49), 0.007)
    for a, b in (((15.13, 1.38, -0.72), (15.13, 6.52, 4.72)), ((15.13, 1.38, 4.72), (15.13, 6.52, -0.72))):
        kit.strut("RackBraces", "Steel", a, b, 0.043, 8)

    def bin_at(y, zz, width, depth, material):
        kit.housing("ShelfTotes", material, x, zz, [(y, width - 0.13, depth - 0.12),
                    (y + 0.52, width, depth), (y + 0.62, width, depth)])
        kit.box("ShelfLids", "Graphite", (x, y + 0.665, zz), (width + 0.045, 0.093, depth + 0.04), 0.033)
        kit.box("ShelfLidPulls", "Steel", (x - width / 2 - 0.026, y + 0.51, zz), (0.095, 0.11, depth * 0.43), 0.021)
        kit.box("ShelfLabels", "Paper", (x - width / 2 + 0.009, y + 0.305, zz), (0.024, 0.14, depth * 0.42), 0.013)

    def box_at(y, zz, size):
        w, h, d = size
        kit.box("ShelfBoxes", "Cardboard", (x, y + h / 2, zz), size, 0.024)
        kit.box("ShelfTape", "Paper", (x, y + h + 0.008, zz), (w - 0.011, 0.019, 0.12), 0.006)
        kit.box("ShelfLabels", "Paper", (x - w / 2 - 0.003, y + h * 0.58, zz + 0.12), (0.013, h * 0.33, d * 0.38), 0.009)

    bin_at(1.38, 0.38, 1.77, 1.92, "BlueGray")
    bin_at(1.38, 2.60, 1.90, 1.79, "Olive")
    box_at(1.38, 4.20, (1.65, 0.76, 0.90))
    box_at(3.98, 0.41, (1.87, 1.03, 1.71))
    bin_at(3.98, 2.91, 1.73, 2.0, "BlueGray")
    box_at(6.58, 0.68, (1.5, 0.74, 1.55))
    box_at(6.58, 2.61, (1.5, 0.74, 1.55))

    cx, cz = 12.2, -8.8
    kit.box("CartBody", "Vermilion", (cx, 2.43, cz), (3.56, 2.74, 1.96), 0.073)
    kit.box("CartRubberTop", "Rubber", (cx, 3.84, cz), (3.59, 0.103, 2.04), 0.023)
    kit.box("CartRecess", "Graphite", (cx, 2.42, cz + 0.990), (3.34, 2.44, 0.065), 0.026)
    for y, h in ((1.51, 0.56), (2.07, 0.44), (2.56, 0.44), (3.03, 0.43), (3.49, 0.41)):
        kit.box("CartDrawers", "Vermilion", (cx, y, cz + 1.039), (3.21, h, 0.074), 0.023)
        kit.box("CartHandles", "Aluminum", (cx, y + h * 0.22, cz + 1.10), (2.54, 0.05, 0.14), 0.019)
    for dx in (-1.44, 1.44):
        for dz in (-0.70, 0.70):
            kit.box("CartCasters", "Steel", (cx + dx, 0.98, cz + dz), (0.27, 0.17, 0.26), 0.019)
            kit.cylinder("CartWheels", "Rubber", (cx + dx, 0.773, cz + dz), 0.166, 0.155, (0, 0, 1), 24, 0.018)
    for dz in (-0.63, 0.63):
        kit.strut("CartHandles", "Aluminum", (cx - 1.76, 3.60, cz + dz), (cx - 2.03, 3.60, cz + dz), 0.055)
    kit.strut("CartHandles", "Aluminum", (cx - 2.03, 3.60, cz - 0.63), (cx - 2.03, 3.60, cz + 0.63), 0.056)


def make_extinguisher(kit):
    x, z = 11.45, 11.847

    def pos(dx, y, dz):
        return (x + dx, y, z + dz)

    kit.round_profile("ExtTank", "RedPaint", pos(0,2.54,0), "y",
                      [(0,.173),(.025,.198),(.054,.203),(.963,.203),(1.012,.197),
                       (1.052,.156),(1.078,.093),(1.091,.062),(1.131,.062)], 40)
    kit.cylinder("ExtBase", "Rubber", pos(0,2.563,0), .204,.054,segments=40,bevel=.012)
    kit.frame("ExtMountBand", "Carbon", pos(0,3.004,0), "y", .068, circle(.218,40),circle(.194,40))
    kit.box("ExtBracket", "Guard", pos(0,3.082,.229), (.278,.695,.057), .018)
    kit.box("ExtBracket", "Guard", pos(0,2.595,.098), (.261,.067,.235), .014)
    kit.cylinder("ExtValve", "Aluminum", pos(0,3.711,0), .084,.126,segments=24,bevel=.015)
    kit.plate("ExtHandle", "Gunmetal", pos(0,3.754,0), "z", .072,
              [(-.065,-.018),(.027,-.022),(.128,-.050),(.239,-.086),(.278,-.101),(.264,-.052),
               (.214,-.029),(.079,.018),(-.060,.044)])
    kit.plate("ExtLever", "Aluminum", pos(0,3.793,0), "z", .058,
              [(-.045,-.016),(.115,.027),(.269,.074),(.278,.095),(.247,.107),
               (.125,.077),(.028,.066),(-.052,.043)])
    kit.frame("ExtPin", "Aluminum", pos(.065,3.818,-.061), "z", .017, circle(.044,24),circle(.033,24))
    kit.cylinder("ExtGauge", "Aluminum", pos(0,3.701,-.079), .065,.049,(0,0,1),24,bevel=.009)
    kit.cylinder("ExtDial", "Ivory", pos(0,3.701,-.107), .048,.018,(0,0,1),24)
    kit.box("ExtNeedle", "RedPaint", pos(.006,3.708,-.117), (.035,.015,.018), .002,
            spin=((0,0,1),.66))
    kit.pipe("ExtHose", "Rubber", [pos(a,b,c) for a,b,c in
             ((-.067,3.724,0),(-.159,3.731,0),(-.232,3.713,0),(-.283,3.676,0),
              (-.314,3.616,0),(-.329,3.534,0),(-.324,3.423,-.005),(-.300,3.312,-.011),
              (-.269,3.199,-.021),(-.255,3.092,-.033),(-.255,3.034,-.042))], .031, 14)
    kit.cylinder("ExtHoseCollar", "Aluminum", pos(-.255,3.038,-.042), .041,.059,segments=20)
    kit.round_profile("ExtNozzle", "Carbon", pos(-.255,3.023,-.041), "y",
                      [(-.285,.064),(-.271,.064),(-.060,.042),(0,.033)], 22)
    kit.box("ExtClip", "Guard", pos(-.205,3.024,-.023), (.129,.046,.089), .009)

    def label_strip(finish, y0, y1, a0, a1, radius):
        angles = [a0 + (a1-a0)*i/18 for i in range(19)]
        mesh = kit.batch("ExtLabel", finish)
        vertices = [[mesh.verts.new(to_blender(pos(math.sin(a)*radius,h,-math.cos(a)*radius)))
                     for a in angles] for h in (y0,y1)]
        for i in range(len(angles)-1):
            mesh.faces.new([vertices[0][i],vertices[0][i+1],vertices[1][i+1],vertices[1][i]])

    label_strip("Ivory",3.094,3.421,-1.13,1.13,.205)
    label_strip("Carbon",3.350,3.402,-1.09,1.09,.2065)
    for i in range(3):
        label_strip("Guard",3.274-i*.055,3.287-i*.055,-.47,.88,.2065)
    for i in range(3):
        label_strip("RedPaint",3.255-i*.052,3.300-i*.052,-.89,-.64,.2065)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    kit = ModelKit()
    make_ducts(kit)
    make_computer(kit)
    make_storage(kit)
    make_extinguisher(kit)

    objects = []
    groups = {}
    manifest = {"metersPerStud": STUD, "meshes": {}}
    for (region, finish), grouped_mesh in kit.meshes.items():
        rgb, metal, roughness, roblox_material = FINISHES[finish]
        name = f"TF_{region}_{finish}"
        midpoint = Vector([(max(v.co[i] for v in grouped_mesh.verts) + min(v.co[i] for v in grouped_mesh.verts)) / 2
                           for i in range(3)])
        extent = Vector([max(v.co[i] for v in grouped_mesh.verts) - min(v.co[i] for v in grouped_mesh.verts)
                         for i in range(3)])
        for vertex in grouped_mesh.verts:
            vertex.co = (vertex.co - midpoint) * STUD
        mat = make_mat(finish, rgb, metal, roughness)
        if finish == "Glass":
            mat.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.12
        obj = new_mesh_obj(name, grouped_mesh, mat, roblox_material, rgb)
        obj.location = midpoint * STUD
        if region.startswith(("HVAC", "Extractor", "Vent")):
            area = "Ventilation"
        elif region.startswith("PC"):
            area = "Computer"
        elif region.startswith("Ext"):
            area = "Safety"
        else:
            area = "Storage"
        if area not in groups:
            groups[area] = bpy.data.collections.new(area)
            bpy.context.scene.collection.children.link(groups[area])
        groups[area].objects.link(obj)
        bpy.context.scene.collection.objects.unlink(obj)
        obj.data.calc_loop_triangles()
        triangles = len(obj.data.loop_triangles)
        if triangles > 20_000:
            raise ValueError(f"{name} exceeds Roblox's per-mesh triangle budget: {triangles}")
        spec = {
            "position": [round(v, 5) for v in to_world(midpoint)],
            "size": [round(v, 5) for v in (extent.x, extent.z, extent.y)],
            "triangles": triangles, "rgb": rgb, "material": roblox_material,
            "transparency": 0.88 if finish == "Glass" else 0,
        }
        if name in kit.rotors:
            spec["rotorCenter"], spec["rotorAxis"] = kit.rotors[name]
        if finish == "Mesh" or region == "ExtLabel":
            spec["doubleSided"] = True
        manifest["meshes"][name] = spec
        objects.append(obj)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "tech_foundry_garage.blend"))
    bpy.ops.export_scene.gltf(filepath=str(OUTPUT / "tech_foundry_garage.glb"), export_format="GLB",
                              use_selection=True, export_apply=True, export_yup=True)
    (OUTPUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    total = sum(part["triangles"] for part in manifest["meshes"].values())
    print(f"Garage export: {len(objects)} meshes, {total} triangles")


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)
    build()
