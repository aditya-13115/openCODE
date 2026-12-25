---
name: hunyuan3d
description: "Use when one photo or picture of a product, prop, character or piece of furniture should become a textured 3D model (image to 3D, photo to GLB), or when the user names Hunyuan3D or Hunyuan3D-2."
---

# Hunyuan3D-2

Tencent's image-to-3D model: one picture in, a GLB out. It invents the sides the picture doesn't show.

## Read the licence before making anything for a client

- It doesn't cover the **European Union, the United Kingdom or South Korea**. The licence also forbids using or *displaying the results* there.
- A public website can be opened from those places. So for client or public work, tell the user this first and suggest building the object by hand in Blender from the photo and its real sizes (`sculta` for simple shapes; `poly-haven` if any similar object will do). They decide.
- More than 1 million monthly users needs Tencent's permission. Results can't be used to train other AI models.
- Tencent claims no rights in the results.

This is a summary, not legal advice: https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/LICENSE

## Which way

| Way | Memory needed | Notes |
|---|---|---|
| Online demo: https://huggingface.co/spaces/tencent/Hunyuan3D-2 | none | Shape and texture. The picture goes to a public service: ask first for client pictures. |
| This laptop (6 GB card) | 6 GB for shape alone | At the limit, no texture. Not run here yet; 3.6 GB download, so ask. |
| Rented GPU | 16 GB for shape and texture | Costs money: ask. |
| Hunyuan3D-2.1 (newer, better materials) | 10 GB shape, 29 GB both | Similar licence limits. |

On a GPU, from the repository (follow its README for the texture parts):

```
python gradio_app.py --model_path tencent/Hunyuan3D-2mini --subfolder hunyuan3d-dit-v2-mini-turbo --texgen_model_path tencent/Hunyuan3D-2 --low_vram_mode --enable_flashvdm --host 127.0.0.1
```

On a 6 GB card add `--disable_tex` (shape only). Keep `--host 127.0.0.1` here and for `api_server.py`: both are open to the whole network without it.

## Good result

1. Ask for the object's real height and width, and whether the client owns the photo and the design.
2. Picture: one object, whole, plain background, even light, seen slightly from above. Real back and side photos help; the multi-view model `Hunyuan3D-2mv` takes them.
3. Look at it from all sides. Check the back, thin parts, and any logo or text, which often come out wrong.
4. For the web: reduce and compress it, for example `npx @gltf-transform/cli optimize in.glb out.glb --texture-compress webp`, then test on a phone. Aim for under 2 MB. That command packs the shape with Meshopt, so three.js needs `loader.setMeshoptDecoder(MeshoptDecoder)`.
5. If it shows a real product, tell the user which sides are invented.

A whole room from many photos is a job for `map-anything`.
