import sys
import math
import os
import bpy

print("[BLENDER CLOUD] Initializing scene...")

# 1. Clean existing scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# 2. Render & Output Settings (Vertical 9:16 Shorts)
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 90 # 3 seconds test clip

# Engine: Cycles on CPU with fast preview samples
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.cycles.preview_samples = 8

# Output format: PNG Sequence (Render farm standard)
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
os.makedirs("frames", exist_ok=True)
scene.render.filepath = os.path.abspath("frames/frame_")

# 3. Materials
def create_mat(name, color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

mat_fur = create_mat("Fur", (0.35, 0.18, 0.08, 1.0), roughness=0.8)
mat_skin = create_mat("Skin", (0.75, 0.55, 0.35, 1.0), roughness=0.6)
mat_brass = create_mat("Brass", (0.95, 0.75, 0.15, 1.0), roughness=0.2, metallic=0.9)
mat_cap = create_mat("Cap", (0.15, 0.25, 0.10, 1.0), roughness=0.7)
mat_ground = create_mat("Ground", (0.22, 0.18, 0.14, 1.0), roughness=0.9)
mat_metal = create_mat("Metal", (0.15, 0.15, 0.18, 1.0), roughness=0.4, metallic=0.7)

# 4. Environment & Camera
cam_data = bpy.data.cameras.new("MainCamera")
cam_obj = bpy.data.objects.new("MainCamera", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj
cam_obj.location = (0, -7.5, 2.2)
cam_obj.rotation_euler = (math.radians(78), 0, 0)

# Sun Light (Warm Golden WW2 Sunset)
sun_data = bpy.data.lights.new("Sun", type='SUN')
sun_data.energy = 4.0
sun_data.color = (1.0, 0.85, 0.65)
sun_obj = bpy.data.objects.new("Sun", sun_data)
scene.collection.objects.link(sun_obj)
sun_obj.rotation_euler = (math.radians(45), math.radians(-30), math.radians(20))

# Ambient War Fire Glow
fire_data = bpy.data.lights.new("FireGlow", type='POINT')
fire_data.energy = 40.0
fire_data.color = (1.0, 0.35, 0.05)
fire_obj = bpy.data.objects.new("FireGlow", fire_data)
scene.collection.objects.link(fire_obj)
fire_obj.location = (2.5, -1.0, 0.8)

# Ground Plane
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
ground = bpy.context.active_object
ground.data.materials.append(mat_ground)

# Background Artillery Cannon
bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=3.2, location=(-2.4, 2.0, 1.2))
barrel = bpy.context.active_object
barrel.rotation_euler = (math.radians(35), math.radians(-20), 0)
barrel.data.materials.append(mat_metal)

bpy.ops.mesh.primitive_cylinder_add(radius=0.55, depth=0.2, location=(-2.8, 1.4, 0.55))
wheel = bpy.context.active_object
wheel.rotation_euler = (0, math.radians(90), 0)
wheel.data.materials.append(mat_metal)

# 5. Wojtek The Bear (Hierarchical Character)
root = bpy.data.objects.new("WojtekRoot", None)
scene.collection.objects.link(root)

# Torso
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.75, location=(0, 0, 1.2))
torso = bpy.context.active_object
torso.scale = (0.9, 0.75, 1.05)
torso.parent = root
torso.data.materials.append(mat_fur)

# Head
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.48, location=(0, -0.2, 2.15))
head = bpy.context.active_object
head.parent = root
head.data.materials.append(mat_fur)

# Snout
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, location=(0, -0.6, 2.05))
snout = bpy.context.active_object
snout.scale = (0.9, 1.1, 0.8)
snout.parent = head
snout.data.materials.append(mat_skin)

# Soldier Beret
bpy.ops.mesh.primitive_cylinder_add(radius=0.34, depth=0.15, location=(0.08, -0.15, 2.55))
cap = bpy.context.active_object
cap.rotation_euler = (math.radians(15), math.radians(10), 0)
cap.parent = head
cap.data.materials.append(mat_cap)

# Ears
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(-0.35, -0.15, 2.5))
ear_l = bpy.context.active_object
ear_l.parent = head
ear_l.data.materials.append(mat_fur)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(0.35, -0.15, 2.5))
ear_r = bpy.context.active_object
ear_r.parent = head
ear_r.data.materials.append(mat_fur)

# 3D Legs
bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.85, location=(-0.35, 0, 0.45))
leg_l = bpy.context.active_object
leg_l.parent = root
leg_l.data.materials.append(mat_fur)

bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.85, location=(0.35, 0, 0.45))
leg_r = bpy.context.active_object
leg_r.parent = root
leg_r.data.materials.append(mat_fur)

# Giant 3D Brass Artillery Shell
bpy.ops.mesh.primitive_cylinder_add(radius=0.20, depth=1.4, location=(0, -0.65, 1.25))
shell = bpy.context.active_object
shell.rotation_euler = (0, math.radians(90), 0)
shell.parent = root
shell.data.materials.append(mat_brass)

bpy.ops.mesh.primitive_cone_add(radius1=0.20, depth=0.45, location=(0.85, -0.65, 1.25))
cone = bpy.context.active_object
cone.rotation_euler = (0, math.radians(90), 0)
cone.parent = root
cone.data.materials.append(mat_brass)

# Arms
bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=0.75, location=(-0.65, -0.35, 1.35))
arm_l = bpy.context.active_object
arm_l.rotation_euler = (math.radians(-35), math.radians(20), 0)
arm_l.parent = root
arm_l.data.materials.append(mat_fur)

bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=0.75, location=(0.65, -0.35, 1.35))
arm_r = bpy.context.active_object
arm_r.rotation_euler = (math.radians(-35), math.radians(-20), 0)
arm_r.parent = root
arm_r.data.materials.append(mat_fur)

# 6. Keyframed Animation (Sprint Cycle & Forward Traversal)
print("[BLENDER CLOUD] Keyframing sprint and camera motion...")
for f in range(scene.frame_start, scene.frame_end + 1):
    t = f / scene.render.fps
    phase = t * 9.0
    
    prog = (f - scene.frame_start) / (scene.frame_end - scene.frame_start)
    pos_y = -3.0 + prog * 4.5
    bounce_z = abs(math.sin(phase)) * 0.12
    root.location = (math.sin(t * 2) * 0.25, pos_y, bounce_z)
    root.rotation_euler = (math.radians(16), 0, math.sin(t * 3) * 0.08)
    root.keyframe_insert(data_path="location", frame=f)
    root.keyframe_insert(data_path="rotation_euler", frame=f)

    leg_l.rotation_euler = (math.sin(phase) * 0.75, 0, 0)
    leg_r.rotation_euler = (math.sin(phase + math.pi) * 0.75, 0, 0)
    leg_l.keyframe_insert(data_path="rotation_euler", frame=f)
    leg_r.keyframe_insert(data_path="rotation_euler", frame=f)

    ear_bob = math.sin(phase) * 0.08
    ear_l.location.z = 2.5 + ear_bob
    ear_r.location.z = 2.5 - ear_bob
    ear_l.keyframe_insert(data_path="location", frame=f)
    ear_r.keyframe_insert(data_path="location", frame=f)

    cam_shake = math.sin(t * 24) * 0.03
    cam_obj.location.z = 2.2 + cam_shake
    cam_obj.keyframe_insert(data_path="location", frame=f)

print("[BLENDER CLOUD] Scene setup complete! Rendering PNG frames...")
bpy.ops.render.render(animation=True)
print(f"[BLENDER CLOUD] Frames successfully rendered into {scene.render.filepath}")
