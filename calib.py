import bpy, os
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.getcwd(), "rig/R-G_MC_Rig_v1.0/R-G_Rig_v1.0.blend"))
arm = bpy.data.objects["R-G MC Rig v1.0"]
mw = arm.matrix_world.to_3x3().normalized()
for n in ["Root_Main","Root_Second","Root_Third","Pelvis","Chest","head","R_Arm","DEF_R_Arm","R_Arm_Bottom","L_Arm","L_Arm_Bottom","R_Leg","R_Leg_Bottom","L_Leg","L_Leg_Bottom","Eye_Open","Lip","R_Eye","R_Upper_Eyelid","R_Lower_Eyelid","L_Upper_Eyelid","Pupils_Position","R_Arm_Item","Mouse_edit"]:
    b = arm.data.bones[n]; m = mw @ b.matrix_local.to_3x3()
    ax = [tuple(round(v,2) for v in m.col[i]) for i in range(3)]
    print(f"AX {n} X={ax[0]} Y={ax[1]} Z={ax[2]} head_w={tuple(round(v,3) for v in arm.matrix_world @ b.head_local)} len={round(b.length,2)}")
