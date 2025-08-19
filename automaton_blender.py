import bpy
import os
import sys
import importlib

# This is the yaml module for *Blender's python*, not your system one
try:
    import yaml
except ImportError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyyaml"])
    import yaml  # try again now that it's installed

project_dir = r"C:\Users\wfran\o\MA Automaton"
sys.path.append(os.path.join(bpy.path.abspath("\\"), project_dir))
import mt_blender as mtb

# Make Blender not cache the library file for development work
importlib.reload(mtb)

# Load project settings from YAML
project_config = mtb.load_yaml('project.yaml', project_dir)
stl_file_path = project_config['stl_file_path']
marker = project_config['marker']

# Deletes all existing objects in the scene
mtb.delete_all_objects()

# Loads all STL files from the specified path
mtb.load_files(stl_file_path)

# Select all newly imported objects
bpy.ops.object.select_all(action='SELECT')

# Apply scale to ensure correct proportions
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# Move all objects closer to origin
mtb.move_objects(-.384, .130, -.375)

# Set origins to the center of mass of each object
bpy.ops.object.origin_set(type='ORIGIN_CENTER_OF_MASS', center='MEDIAN')


#load in empties from environment file
mtb.apply_empties(project_config, project_dir)

# Apply predefined parent-child relationships
mtb.apply_relations(project_config, project_dir)

# Assign materials specified in YAML
mtb.apply_materials(project_config, project_dir)

# Apply linkages as defined in YAML
mtb.apply_linkages(project_config, project_dir)

# Make the viewport friendly to mm sized objects but leave the scene at meter scale
mtb.scene_to_mm_friendly()

#Worlds include the HDRI
mtb.apply_world(project_config, project_dir)

mtb.apply_cameras(project_config, project_dir)

# Switch the render engine to Cycles
bpy.context.scene.render.engine = project_config['render_engine']

# set the cycles to 300
bpy.context.scene.cycles.samples = project_config['render_samples']
