# OBJ-002 · Smiling computer

`smile.png` is a painted portrait, 1254 × 1254, made with an image model. The mint eyes look left. Never add a keyboard to it, and never use it for a warning.

`computer.glb` is a separate 3D version, built in code. Its shape and screen differ a little from the portrait. To rebuild it with Blender 5.3, from this folder:

    blender -b -t 6 -P model.py -- /path/to/an/empty/folder 32

That makes the 3D file and 32 views. The pictures in `turn/` are those views saved with `cwebp -q 86`.
