import bpy, os, json, time
O = os.path.join(os.getcwd(), "out"); os.makedirs(O, exist_ok=True)
f = os.path.join(os.getcwd(), "rig/R-G_MC_Rig_v1.0/R-G_Rig_v1.0.blend")
bpy.ops.wm.open_mainfile(filepath=f)
L = []
p = L.append
p(f"VERSION {bpy.app.version_string}")
for sc in bpy.data.scenes: p(f"SCENE {sc.name} engine={sc.render.engine} res={sc.render.resolution_x}x{sc.render.resolution_y}")
for c in bpy.data.collections: p(f"COL {c.name} children={[x.name for x in c.children]} objs={[o.name for o in c.objects]}")
for o in bpy.data.objects:
    p(f"OBJ {o.name} type={o.type} parent={o.parent.name if o.parent else None} ptype={o.parent_type} pbone={o.parent_bone} loc={tuple(round(v,3) for v in o.location)} dims={tuple(round(v,3) for v in o.dimensions)} hide_r={o.hide_render} props={ {k: str(o[k])[:60] for k in o.keys()} }")
    if o.type == 'MESH':
        p(f"  mesh verts={len(o.data.vertices)} mats={[m.name if m else None for m in o.data.materials]} vgroups={[g.name for g in o.vertex_groups][:40]} shapekeys={[k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else None}")
    for m in o.modifiers: p(f"  MOD {m.name} {m.type} " + (f"obj={getattr(m,'object',None).name if getattr(m,'object',None) else None}"))
    for c in o.constraints: p(f"  CON {c.name} {c.type}")
    if o.animation_data:
        for d in o.animation_data.drivers: p(f"  DRV {d.data_path}[{d.array_index}] expr={d.driver.expression} vars={[(v.name, [(t.id.name if t.id else None, t.data_path, t.bone_target, t.transform_type) for t in v.targets]) for v in d.driver.variables]}")
    if o.type == 'ARMATURE':
        for b in o.data.bones:
            pb = o.pose.bones[b.name]
            p(f"  BONE {b.name} parent={b.parent.name if b.parent else None} deform={b.use_deform} head={tuple(round(v,3) for v in b.head_local)} tail={tuple(round(v,3) for v in b.tail_local)} rotmode={pb.rotation_mode} coll={[c.name for c in b.collections]} lockrot={tuple(pb.lock_rotation)} props={ {k: str(pb[k])[:40] for k in pb.keys()} } cons={[(c.type, getattr(c,'subtarget','')) for c in pb.constraints]}")
        if o.data.animation_data:
            for d in o.data.animation_data.drivers: p(f"  ADRV {d.data_path} expr={d.driver.expression}")
for m in bpy.data.materials:
    if m.node_tree:
        p(f"MAT {m.name} nodes={[(n.type, n.name, n.image.name if getattr(n,'image',None) else '') for n in m.node_tree.nodes]}")
        if m.node_tree.animation_data:
            for d in m.node_tree.animation_data.drivers: p(f"  MDRV {d.data_path} expr={d.driver.expression} vars={[(v.name,[(t.id.name if t.id else None,t.data_path) for t in v.targets]) for v in d.driver.variables]}")
for i in bpy.data.images: p(f"IMG {i.name} {i.filepath} size={tuple(i.size)} packed={bool(i.packed_file)}")
for t in bpy.data.texts: p(f"TEXT {t.name}\n{t.as_string()[:3000]}")
for a in bpy.data.actions: p(f"ACTION {a.name}")
for ng in bpy.data.node_groups: p(f"NODEGROUP {ng.name} {ng.bl_idname}")
open(os.path.join(O, "rig_dump.txt"), "w").write("\n".join(L))
print("\n".join(L)[:20000])
# test renders: whatever is in file, front camera
sc = bpy.context.scene
cam = bpy.data.objects.new("tcam", bpy.data.cameras.new("tcam")); sc.collection.objects.link(cam)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
import mathutils
bb = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
cam.location = (0, -6, 1.2); cam.rotation_euler = (1.5708, 0, 0); sc.camera = cam
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 50
for eng in ["BLENDER_EEVEE", "CYCLES"]:
    try:
        sc.render.engine = eng
        if eng == "CYCLES": sc.cycles.samples = 16
        t = time.time(); sc.render.filepath = os.path.join(O, f"default_{eng}.png"); bpy.ops.render.render(write_still=True)
        print(f"RENDER {eng} {time.time()-t:.1f}s")
    except Exception as e: print("RENDERFAIL", eng, e)
