# Automaton Blender

## Description
These repo is meant to be used with the Machine Thinking Automaton Project.  It will take raw STL file output from Autodesk Fusion Automaton files and then apply materials, drivers, HDRIs, cameras, etc as defined by config files such that a fully finished scene can be rendered in Blender.

## Installation

Install Blender 4.5.x LTS from Blender.org
It's recommended you have Python 3.11.11 installed locally as that is the internal version of Python inside Blender  4.5
Checkout the gitrepo
In the Machine Thinking Discord #automaton-chat channel as for the link to the binary .blend files for materials.  
Edit the project.yaml file to reflect the absolute path of these files. 
Edit the automaton_blender.py project_dir variable to relect the location of these files. This is necessary because Blender executes from the context of Blender's directories.

## Usage

Export STLs files from Fusion into an empty directory. You should export them at the Assembly Module level (ie, not the Full Assembly but one level down). You will need to export each Module Assembly into your directory. 

To export from Fusion, for each Module Assembly:

* Right click at the top of the parts browser and select Save As Mesh
* In the Save As Mesh dialog box, make sure you select 
    - Preparation Type -> Export 
    - Format -> STL (Binary)
    - Unit -> Meter
    - Structure -> One body per file

Once your files are exported, the filenames need to be normalized.  

* Edit the project.yaml file
* Change the stl_file_path to the absolutle path to your STL files
* You should not need to edit the marker variable 
* Run the normalize_file_name.py script
* Verify that the filenames are shorter and now are the usual part name (with possibly a body name)

For running the script, you can open it in Blender, or use VS Code. It takes some setting up to use VS Code, but if you're going to do development work it's worth it. I'll put a link at the end of how to set it up.

In Blender's Scripting workspace, open automaton_blender.py and run it. This should load the STL files and apply all of the Blender specific items.

If there are issues, please contact Will Francis on the Machine Thinking discord server.

How to setup VS Code for Blender:
https://youtu.be/YUytEtaVrrc


## Contributing
Please joing the Machine Thinking Discord server and contribute to the MT Group Projects channels

## License
The Automaton Project is under the Creative Commons CC Zero license