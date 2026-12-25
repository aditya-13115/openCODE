---
name: map-anything
description: "Use when photos or a video of a real room, building, street or object should become a 3D scene, point cloud, depth map or camera positions, or when the user names MapAnything. Also for tracing a real space to scale in Blender."
---

# MapAnything

Meta's model that turns ordinary photos of one place into a 3D scene at real-world scale, saved as GLB. The result is a rough scan with holes: good for measuring and tracing, not a finished web model.

## Choose the licence first

| Work | Model | Where |
|---|---|---|
| Trying it out, private use | `facebook/map-anything` (CC-BY-NC, non-commercial) | the online demo |
| **Client or company work** | `facebook/map-anything-apache` (Apache-2.0) | your own or a rented GPU, with `--apache` |

**The online demo runs the non-commercial model**, so its output isn't for client work.

## Online demo

https://huggingface.co/spaces/facebook/map-anything. The photos go to a public service, so ask first when they show a client's place, people or anything private. The user uploads them and downloads the GLB.

## On a GPU

Not run on this laptop yet. The model is a 4.7 GB download and the card here has 6 GB, so expect only a few photos at a time, or a rented GPU. Ask before the download.

```
git clone https://github.com/facebookresearch/map-anything
cd map-anything
uv venv --python 3.12
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install -e .
uv run --no-sync python scripts/demo_images_only_inference.py --image_folder <photos> --apache --save_glb --output_path scene.glb
```

`cu128` is the CUDA version: pick the one pytorch.org/get-started suggests for the graphics card. The script already uses its memory-saving settings, so if memory runs out, use fewer photos.

## Good photos

10 to 30 sharp photos of each room, each sharing at least half its view with the next one. Walk around; don't stand still and turn. Avoid mirrors, glass and moving people.

## After

1. Measure one real length, such as a door, and scale the scene to it. The model's own scale is an estimate.
2. In Blender, use it as a guide and build clean shapes over it (`mcp-for-blender`). For a property website, first draw a floor plan with sizes from the scan: `3d-property-site` starts from a plan, not from photos or a scan.
3. Compare from the same viewpoints as the photos. Look for double walls, holes and bent corners.

One object from one photo is a job for `hunyuan3d`.
