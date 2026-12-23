# How the pictures are made

Every scene is built and rendered in Python with [Blender](https://pypi.org/project/bpy/). Put Unbounded ExtraBold (`title.ttf`) and JetBrains Mono Bold (`mono.ttf`) beside these files first.

```sh
pip install bpy pillow
mkdir -p out web
python film.py linter            # also api, skills, deck and profile
python join.py linter web/linter # one looping WebP and a still
python extra.py repair 32        # also flow and agents
```
