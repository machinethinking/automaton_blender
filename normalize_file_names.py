import os
import sys

# Add the local directory to the paths to load the module
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.append(script_dir)

import mt_blender as mtb

# Load project settings from YAML
project_config = mtb.load_yaml('project.yaml')
stl_file_path = project_config['stl_file_path']
marker = project_config['marker']

def extract_from_last_marker(filename, marker):
    """Extracts substring from the last occurrence of a marker."""
    index = filename.rfind(marker)
    return filename[index:] if index != -1 else None

def rename_stl_files(stl_file_path, marker):
    """Rename STL files based on the last occurrence of a marker."""
    stl_files = mtb.get_file_names(stl_file_path)

    for stl in stl_files:
        if not stl.lower().endswith('.stl'):
            continue

        new_name_part = extract_from_last_marker(stl, marker)
        if not new_name_part:
            print(f"Skipping {stl}: No '{marker}' found.")
            continue

        # Create new file name ensuring it ends with ".stl"
        base_name, _ = os.path.splitext(new_name_part.split()[0])
        new_name_part = base_name + ".stl"
        
        old_file = os.path.join(stl_file_path, stl)
        new_file = os.path.join(stl_file_path, new_name_part)

        if old_file == new_file:
            print(f"No renaming needed for {old_file}")
            continue

        try:
            print(f"Renaming {old_file} to {new_file}")
            os.rename(old_file, new_file)
        except OSError as e:
            print(f"Error renaming {old_file}: {e}")

if __name__ == "__main__":

    rename_stl_files(stl_file_path, marker)
