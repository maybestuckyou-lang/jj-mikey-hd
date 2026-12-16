# JJ & Mikey — "Diamond Thief" HD (unofficial fan animation)

Blender 5 rebuild of a 10-second vertical short (240 frames, 24 fps, 1080x1920).

- `scene_hd.py` builds the world, loads two copies of the **R-G MC Rig v1.0** (MIT, © 2025 Ra-gu, see `rig/LICENSE-R-G_MC_Rig.txt`) and animates them (bendy elbows/knees, rig eyes/eyelids/mouth, extra brow/tear planes).
- `fetch_tex.py` downloads Minecraft block textures from Mojang at build time (not stored here).
- Workflows: `preview.yml` (run any script in Blender 5, e.g. rig inspection or `--facetest`), `stills.yml` (preview stills + per-frame timing), `render.yml` (full render in 8 chunks + silent MP4).
- Skins: JJ = "JJ Maizen" (Planet Minecraft) https://www.planetminecraft.com/skin/jj-maizen-5965344/ (eye/mouth pixels removed so the rig draws them); Mikey = community turtle skin.

This is an unofficial video and was not created by MAIZEN. Fan content per https://maizen.com/usage-guidelines/. NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
