# Downloads the needed block/item textures from Mojang's official client jar at build time (not stored in this repo).
import json, urllib.request, zipfile, io, os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)
m = json.load(urllib.request.urlopen("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
rel = m["latest"]["release"]; v = [x for x in m["versions"] if x["id"] == rel][0]
vj = json.load(urllib.request.urlopen(v["url"]))
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(vj["downloads"]["client"]["url"]).read()))
for w in ["block/grass_block_top", "block/grass_block_side", "block/dirt", "block/stone", "block/diamond_ore", "block/oak_log", "block/oak_log_top", "block/oak_leaves", "item/diamond", "item/iron_pickaxe", "block/short_grass", "block/poppy", "block/dandelion",
          "block/oak_planks", "block/water_still", "item/iron_axe", "item/cod", "block/torch", "block/sand", "block/dark_oak_planks",
          "block/snow", "block/spruce_planks", "block/spruce_log", "block/spruce_log_top", "block/spruce_leaves", "block/cobblestone", "block/cake_top", "block/cake_side", "block/cake_bottom", "block/pink_wool", "block/red_wool"]:
    open(os.path.join(D, w.split("/")[1] + ".png"), "wb").write(z.read("assets/minecraft/textures/" + w + ".png"))
for n, t in [("grass_block_top", (124, 189, 84)), ("oak_leaves", (92, 158, 52)), ("short_grass", (124, 189, 84)), ("spruce_leaves", (97, 153, 97))]:
    im = Image.open(os.path.join(D, n + ".png")).convert("RGBA"); px = im.load()
    for x in range(im.width):
        for y in range(im.height):
            r, g, b, a = px[x, y]; px[x, y] = (r*t[0]//255, g*t[1]//255, b*t[2]//255, a)
    im.save(os.path.join(D, n + "_t.png"))
w = Image.open(os.path.join(D, "water_still.png")).convert("RGBA"); w.crop((0, 0, 16, 16)).save(os.path.join(D, "water_tile.png"))
print("textures ok", rel)
