# How the shots are made

Each scene is built and lit in Python with [Blender](https://pypi.org/project/bpy/). Every light is rendered on its own layer, then mixed, graded and animated in `motion.py`.

Put Jost Medium and SemiBold (`jost500.ttf`, `jost600.ttf`) and JetBrains Mono Bold (`mono.ttf`) beside these files first.

```sh
pip install bpy numpy opencv-python pillow OpenEXR
mkdir -p out web
python shots.py gate 1440 48 full   # also title, array, wall and face
python points.py                    # where the overlays sit
python motion.py gate linter 15     # one looping WebP and a still
python extra.py fix 1440 56         # also line and crew, then: python stills.py
```
