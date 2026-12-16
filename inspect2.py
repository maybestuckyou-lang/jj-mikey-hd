import bpy, os, time, math
O = os.path.join(os.getcwd(), "out"); os.makedirs(O, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.getcwd(), "rig/R-G_MC_Rig_v1.0/R-G_Rig_v1.0.blend"))
L = []; p = L.append
arm = bpy.data.objects["R-G MC Rig v1.0"]; S = bpy.data.objects["_設定"]
p(f"ARM matrix {arm.matrix_world} scale={arm.scale[:]} rot={arm.rotation_euler[:]} loc={arm.location[:]}")
for o in bpy.data.objects: p(f"OW {o.name} rot={tuple(round(v,3) for v in o.rotation_euler)} scale={tuple(round(v,3) for v in o.scale)} mw_t={tuple(round(v,3) for v in o.matrix_world.translation)}")
p("SETTINGS " + str({k: (S[k] if not hasattr(S[k], 'to_list') else S[k].to_list()) for k in S.keys() if k not in ('cycles','scatter5')}))
for pb in arm.pose.bones:
    props = {}
    for k in pb.keys():
        v = pb[k]; props[k] = v.to_list() if hasattr(v, 'to_list') else (v if isinstance(v,(int,float,str,bool)) else str(v)[:30])
    cons = []
    for c in pb.constraints:
        d = {"t": c.type, "inf": round(c.influence,2), "space": getattr(c,'owner_space','')}
        for a in ("min_x","max_x","min_y","max_y","min_z","max_z","use_min_x","use_max_x","use_limit_x","use_limit_y","use_limit_z","use_min_y","use_max_y","use_min_z","use_max_z","chain_count","pole_angle"):
            if hasattr(c, a): d[a] = round(getattr(c,a),3) if isinstance(getattr(c,a),float) else getattr(c,a)
        cons.append(d)
    p(f"PB {pb.name} loc={tuple(round(v,3) for v in pb.location)} rq={tuple(round(v,3) for v in pb.rotation_quaternion)} re={tuple(round(v,3) for v in pb.rotation_euler)} sc={tuple(round(v,3) for v in pb.scale)} props={props} cons={cons}")
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys:
        k = o.data.shape_keys
        p(f"SK {o.name} " + str([(b.name, round(b.value,2), b.slider_min, b.slider_max) for b in k.key_blocks]))
        if k.animation_data:
            for d in k.animation_data.drivers: p(f"  SKDRV {d.data_path} expr={d.driver.expression} vars={[(v.name, v.type, [(t.id.name if t.id else None, t.data_path, t.bone_target, t.transform_type, t.transform_space) for t in v.targets]) for v in d.driver.variables]}")
for m in bpy.data.materials:
    if m.name.startswith(("Pupils", "R_eye", "Mouse", "マテリアル.002")):
        for n in m.node_tree.nodes:
            p(f"MATN {m.name} {n.type} {n.name} " + str([(i.name, str(getattr(i,'default_value',''))[:40], i.is_linked) for i in n.inputs]))
            if n.type == 'GROUP': p(f"  GROUP {n.node_tree.name} nodes={[(x.type,x.name) for x in n.node_tree.nodes]}")
for ng in bpy.data.node_groups:
    if ng.bl_idname == "GeometryNodeTree": continue
    p(f"NG {ng.name} {[ (x.type, x.name, x.image.name if getattr(x,'image',None) else '') for x in ng.nodes]}")
open(os.path.join(O, "rig_dump2.txt"), "w").write("\n".join(L)); print("\n".join(L)[:3000])

# ---- test renders
sc = bpy.context.scene
sc.render.image_settings.media_type = 'IMAGE' if hasattr(sc.render.image_settings, 'media_type') else None
sc.render.image_settings.file_format = 'PNG'
img = bpy.data.images["blenderSteve.png"]
img.unpack(method='REMOVE') if img.packed_file else None
img.filepath = os.path.join(os.getcwd(), "assets/jj_skin_noeyes.png"); img.reload()
for pbn in ("R_eye_edit", "L_eye_edit"):
    pb = arm.pose.bones[pbn]
    if "カラー" in pb.keys(): pass
cam = bpy.data.objects.new("tcam", bpy.data.cameras.new("tcam")); sc.collection.objects.link(cam)
cam.data.lens = 50
sc.camera = cam
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 50
bpy.ops.object.light_add(type='SUN', rotation=(0.8, 0.2, 0.6)); bpy.context.object.data.energy = 3
def shot(name, camloc, target, eng="BLENDER_EEVEE", samples=16):
    from mathutils import Vector
    cam.location = camloc
    d = Vector(target) - Vector(camloc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = eng
    if eng == "CYCLES": sc.cycles.samples = samples; sc.cycles.use_denoising = True
    t = time.time(); sc.render.filepath = os.path.join(O, name + ".png")
    try:
        bpy.ops.render.render(write_still=True); print(f"RENDER {name} {eng} {time.time()-t:.1f}s")
    except Exception as e: print("RENDERFAIL", name, e)
# front from +X and from -Y to find facing
shot("t1_fromPosX", (6, 0, 1.2), (0, 0, 1.1))
shot("t2_fromNegY", (0, -6, 1.2), (0, 0, 1.1))
shot("t2c_fromNegY_cycles", (0, -6, 1.2), (0, 0, 1.1), "CYCLES", 16)
P = arm.pose.bones
for n in ("R_Arm_Bottom","L_Arm_Bottom","R_Leg_Bottom","L_Leg_Bottom","R_Arm","L_Arm","R_Leg","L_Leg","head"): P[n].rotation_mode = 'XYZ'
P["R_Arm"].rotation_euler = (math.radians(-60), 0, 0); P["R_Arm_Bottom"].rotation_euler = (math.radians(-70), 0, 0)
P["L_Arm"].rotation_euler = (math.radians(40), 0, 0); P["L_Arm_Bottom"].rotation_euler = (math.radians(70), 0, 0)
P["R_Leg"].rotation_euler = (math.radians(-40), 0, 0); P["R_Leg_Bottom"].rotation_euler = (math.radians(60), 0, 0)
P["L_Leg"].rotation_euler = (math.radians(30), 0, 0); P["L_Leg_Bottom"].rotation_euler = (math.radians(-60), 0, 0)
P["Eye_Open"].location.x = 1.0
P["Lip"].location = (0, 0, -0.5); P["Lip"].scale = (1, 1.5, 1.5)
shot("t3_pose_a", (4.5, -4.5, 1.6), (0, 0, 1.1))
P["Eye_Open"].location.x = -1.0
P["Pupils_Position"].scale = (0.5, 0.5, 0.5)
P["R_Upper_Eyelid"].location.x = 1.0; P["L_Upper_Eyelid"].location.x = 1.0
P["Lip"].location = (0, 0.5, 0); P["Lip"].scale = (1, 1, 1)
shot("t4_face_b", (3.0, 0.0, 1.7), (0, 0, 1.65))
print("DONE")
