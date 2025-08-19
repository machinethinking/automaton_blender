import bpy
import time
import os
import yaml
import time
import traceback

#import subprocess
#import sys
#subprocess.check_call([sys.executable, "-m", "pip", "install", "pyyaml"])

asset_library = "F:\PROJECTS\FI Automaton\BLENDER\ASSET LIBRARY\MATERIALS\materials.blend"

def scene_to_mm_friendly():
    """
    Set the scene and 3D view overlays to millimeter-friendly units and grid.
    Safe in interactive mode.
    """
    scene = bpy.context.scene
    unit_settings = scene.unit_settings

    # Adjust clipping for all 3D Viewports (if in interactive context)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.clip_start = 0.01
                    space.clip_end = 100000
                    space.overlay.grid_scale = 0.001

    print("📏 Scene is now millimeter friendly")

def move_objects(x, y, z):
    
    # Translate all selected objects by the specified X, Y, Z values
    bpy.ops.transform.translate(value=(x, y, z), orient_type='GLOBAL', orient_matrix=((1, 0, 0), (0, 1, 0), (0, 0, 1)), orient_matrix_type='GLOBAL', mirror=False, use_proportional_edit=False, proportional_edit_falloff='SMOOTH', proportional_size=1, use_proportional_connected=False, use_proportional_projected=False, snap=False, snap_elements={'INCREMENT'}, use_snap_project=False, snap_target='CLOSEST', use_snap_self=True, use_snap_edit=True, use_snap_nonedit=True, use_snap_selectable=False)

def delete_all_objects():
    # remove default objects
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

def get_file_names(stl_file_path):
    """
    Returns a list of file names in the specified directory
    """
    file_names = []
    for entry in os.listdir(stl_file_path):
        full_path = os.path.join(stl_file_path, entry)
        if os.path.isfile(full_path):
            file_names.append(entry)
    return file_names

def load_stl_files(stl_files, stl_file_path, max_vertices: int = 5_000_000):
    """Import a list of STL files located under *stl_file_path*."""
    
    def delete_object(obj):
        """Safely delete an object from the scene."""
        if obj and obj.name in bpy.data.objects:
            bpy.data.objects.remove(obj, do_unlink=True)

    for stl_name in stl_files:
        stl_full = os.path.join(stl_file_path, stl_name)

        if not os.path.isfile(stl_full):
            print(f"⚠️ File not found: {stl_full}")
            continue

        try:
            bpy.ops.wm.stl_import(filepath=stl_full)
            obj = bpy.context.selected_objects[0] if bpy.context.selected_objects else None

            if obj is None or obj.type != 'MESH':
                print(f"⚠️ Import produced no mesh: {stl_name}")
                delete_object(obj)
                continue

            vert_count = len(obj.data.vertices)
            if vert_count > max_vertices:
                print(f"🚫 Skipping '{stl_name}': {vert_count} vertices > {max_vertices}")
                delete_object(obj)
                continue

            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            print(f"✅ Imported: {stl_full}")

        except Exception as e:
            print(f"💥 Error importing STL file '{stl_full}': {e}")
            traceback.print_exc()
            continue

        time.sleep(.25)

def load_files(stl_file_path):
    # Convenience function 
    # Get the files and loads them in one go

    stl_files = get_file_names(stl_file_path)
    load_stl_files(stl_files, stl_file_path)

def parent_to_object(kid, dad):

    child = bpy.data.objects[kid]
    parent = bpy.data.objects[dad]

    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()

def select_single_object(target_name):

    # Get the object reference
    obj = bpy.data.objects.get(target_name)

    if obj is not None:
        # Switch to Object Mode (important if you're in Edit or Pose Mode)
        if bpy.ops.object.mode_set.poll():
            bpy.ops.object.mode_set(mode='OBJECT')

        # Deselect all
        bpy.ops.object.select_all(action='DESELECT')

        # Select only the target object
        obj.select_set(True)

        # Make it the active object
        bpy.context.view_layer.objects.active = obj
    else:
        print(f"Object '{target_name}' not found")

def assign_material(material_name, object_name, materials_library):

    select_single_object(object_name)

    # Load the material datablock from the external file
    with bpy.data.libraries.load(materials_library, link=False) as (data_from, data_to):
        if material_name in data_from.materials:
            data_to.materials = [material_name]

    # Assign the material to an object
    target_obj = bpy.data.objects[object_name]
    material = bpy.data.materials.get(material_name)

    if material and target_obj:
        if target_obj.data.materials:
            target_obj.data.materials[0] = material
        else:
            target_obj.data.materials.append(material)

    # Do a Smart UV Project. Just have to guess This will work well for most parts
    # We may want to specify in the materials.yaml what kind of projection to do
    # for each part.
    # This should probably be moved out to a UV map function
    bpy.ops.object.editmode_toggle()
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project()
    bpy.ops.object.editmode_toggle()

    # Automatically shade the object smoothly.  Not sure this should be here
    bpy.ops.object.shade_auto_smooth()

def load_yaml(file_path, directory=None):
    """Load a YAML file with UTF-8 encoding, with fallback to 'latin1' if needed."""
    # If a directory is provided, construct the full path
    if directory:
        file_path = os.path.join(directory, file_path)
    
    encodings = ['utf-8', 'latin1', 'cp1252']
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                return yaml.safe_load(file)
        except UnicodeDecodeError:
            continue
    raise RuntimeError(f"Could not decode file: {file_path} with any known encoding.")

def apply_materials(project_config, project_dir):

    print (project_config)
    materials_name = project_config['materials_file_name']
    materials_file_name = load_yaml(materials_name, project_dir)
    materials_library = project_config['materials_library']

    for material, parts in materials_file_name.items():
        for part in parts:
            assign_material(material, part, materials_library)
            bpy.data.objects[part].select_set(True)
            
def apply_relations(project_config, project_dir):

    relations_path=project_config['relations_file_name']

    relations=load_yaml(relations_path, project_dir)

    for parent, children in relations.items():
        for child in children:
            parent_to_object(child, parent)


def apply_linkages(project_config, project_dir):

    linkages_file_path = project_config['linkages_file_name']
    linkages = load_yaml(linkages_file_path, project_dir)

    for entry in linkages.get("drivers", []):
        source_name = entry["source"]
        target_name = entry["target"]
        axis = entry["axis"].lower()
        multiplier = entry.get("multiplier", 1.0)
        offset = entry.get("offset", 0.0)

        source = bpy.data.objects.get(source_name)
        target = bpy.data.objects.get(target_name)

        if not source or not target:
            print(f"Could not find objects: {source_name} or {target_name}")
            continue

        # Map axis to rotation index
        axis_map = {"x": 0, "y": 1, "z": 2}
        idx = axis_map.get(axis)
        if idx is None:
            print(f"Invalid axis: {axis}")
            continue

        # Add driver
        fcurve = target.driver_add("rotation_euler", idx)
        driver = fcurve.driver
        driver.type = 'SCRIPTED'
    
        var = driver.variables.new()
        var.name = "rot"
        var.targets[0].id = source
        var.targets[0].data_path = f"rotation_euler[{idx}]"

        driver.expression = f"{multiplier} * rot + {offset}"

def append_world_from_library(library_path, world_name):
    # Link or append the world from the library
    # An HDRI is contained in a world. 
    with bpy.data.libraries.load(library_path, link=False) as (data_from, data_to):
        if world_name in data_from.worlds:
            data_to.worlds.append(world_name)
        else:
            print(f"World '{world_name}' not found in library.")

def apply_world(project_file, project_dir):
    environment = load_yaml(project_file['environment_file_name'], project_dir)
    world = environment['world']
    z_rotation = environment['world_z_rotation']
    world_file_path = environment['environment_library']

    append_world_from_library(world_file_path, world)

    if world in bpy.data.worlds:
        bpy.context.scene.world = bpy.data.worlds[world]
        print(f"World '{world}' successfully loaded and applied.")

        # Handle Z rotation
        z_rotation_radians = z_rotation * (3.14159265 / 180.0)  # Convert degrees to radians

        # Adjust the mapping node for rotation
        nodes = bpy.context.scene.world.node_tree.nodes
        mapping_node = None

        # Find the Mapping node
        for node in nodes:
            if node.type == 'MAPPING':
                mapping_node = node
                break
        
        if mapping_node:
            mapping_node.inputs['Rotation'].default_value[2] = z_rotation_radians
            print(f"Rotated HDRI by {z_rotation} degrees on Z-axis.")
        else:
            print(f"No Mapping node found in world '{world}'.")
    else:
        print(f"Failed to load world '{world}'.")


def apply_empties(project_config, project_dir):
    environment = load_yaml(project_config['environment_file_name'], project_dir)

    # Create empties as defined in the YAML
    for empty_config in environment.get('empties', []):
        bpy.ops.object.empty_add(type='PLAIN_AXES', location=empty_config['location'])
        empty = bpy.context.active_object
        empty.name = empty_config.get('name', 'Empty')

def apply_cameras(project_config, project_dir):

    environment = load_yaml(project_config['environment_file_name'], project_dir)

    for camera_config in environment['cameras']:
        # Add a new camera
        bpy.ops.object.camera_add(location=camera_config['location'])
        camera = bpy.context.active_object
        camera.name = camera_config.get('name', 'Camera')

        # Set the camera's focal length
        camera.data.lens = camera_config['focal_length']
        
        # Point the camera to target object
        target_name = camera_config['target_object']
        target_object = bpy.data.objects.get(target_name)
        
        if target_object:
            direction = target_object.location - camera.location
            camera.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

        # Configure depth of field
        if camera_config['depth_of_field']['enabled']:
            camera.data.dof.use_dof = True
            camera.data.dof.focus_object = target_object
            camera.data.dof.aperture_fstop = camera_config['depth_of_field']['f_stop']


if __name__ == "__main__":
    pass