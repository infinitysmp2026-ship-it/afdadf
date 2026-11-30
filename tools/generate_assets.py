#!/usr/bin/env python3
"""
Generates the two entity textures (128x128 PNG) for PIXY WEREWOLF.
The cuboid UV layout here MUST match BeastModel.java / WerewolfModel.java.
Run:  python3 tools/generate_assets.py   (needs: pip install pillow numpy)
"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources",
                   "assets", "pixywerewolf", "textures", "entity")
os.makedirs(OUT, exist_ok=True)
rng = np.random.RandomState(1234)


def fur(base, var=18, streak=0.5):
    """Return a function (x, y) -> RGBA with fur-like vertical streaking."""
    col_bias = rng.randint(-int(var * streak), int(var * streak) + 1, size=256)

    def f(x, y):
        n = rng.randint(-var, var + 1) + col_bias[x % 256]
        return tuple(int(max(0, min(255, c + n))) for c in base) + (255,)
    return f


def solid(c):
    return lambda x, y: tuple(c) + (255,)


def faces(u, v, w, h, d):
    """Pixel rectangles (x, y, width, height) of each cuboid face (standard Minecraft unwrap)."""
    return {
        "top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d),
        "right": (u, v + d, d, h), "front": (u + d, v + d, w, h),
        "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h),
    }


def paint(img, u, v, w, h, d, base, per_face=None):
    per_face = per_face or {}
    px = img.load()
    for name, (fx, fy, fw, fh) in faces(u, v, w, h, d).items():
        fn = per_face.get(name, base)
        for yy in range(fh):
            for xx in range(fw):
                px[fx + xx, fy + yy] = fn(fx + xx, fy + yy)


def put(img, x, y, c):
    img.load()[x, y] = tuple(c) + (255,)


# ------------------------------------------------------------------ BEAST
def beast():
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    brown = fur((92, 64, 44), 16)
    dkbrown = fur((70, 52, 40), 14)
    grey = fur((62, 60, 64), 12)
    dk = fur((44, 42, 46), 10)
    bone = solid((232, 228, 210))

    # torso: brown back, dark-grey belly
    paint(img, 0, 0, 12, 12, 22, brown, {"bottom": dk, "left": fur((78, 70, 64), 14), "right": fur((78, 70, 64), 14)})
    paint(img, 0, 36, 14, 8, 10, grey)                       # shoulder hump (dark grey)
    # head
    paint(img, 70, 0, 10, 10, 9, brown, {"top": dkbrown, "bottom": dk})
    fx, fy, _, _ = faces(70, 0, 10, 10, 9)["front"]
    for (cx, cy) in [(1, 2), (2, 2), (1, 3), (2, 3), (7, 2), (8, 2), (7, 3), (8, 3)]:
        put(img, fx + cx, fy + cy, (255, 28, 24))            # glowing red eyes
    for (cx, cy) in [(1, 2), (8, 2)]:
        put(img, fx + cx, fy + cy, (255, 150, 90))           # hot core
    for cx in (0, 3, 6, 9):                                   # angry brow
        put(img, fx + cx, fy + 1, (30, 24, 24))
    paint(img, 70, 20, 6, 4, 8, fur((112, 84, 60), 12), {"bottom": fur((80, 50, 46), 10)})
    sx, sy, _, _ = faces(70, 20, 6, 4, 8)["front"]
    put(img, sx + 2, sy, (10, 10, 10)); put(img, sx + 3, sy, (10, 10, 10))   # nose
    paint(img, 100, 0, 2, 3, 2, grey); paint(img, 108, 0, 2, 3, 2, grey)    # ears
    for fu, fv in [(100, 20), (104, 20), (100, 24), (104, 24)]:
        paint(img, fu, fv, 1, 2, 1, bone)                    # fangs
    # jaw: dark flesh outside, red mouth interior (top face)
    paint(img, 70, 34, 5, 2, 14, fur((74, 48, 44), 10), {"top": fur((130, 28, 34), 12)})
    # legs and claws
    for i, u in enumerate((0, 20, 40, 60)):
        paint(img, u, 70, 5, 12, 5, brown if i < 2 else dkbrown, {"bottom": dk})
        paint(img, u, 88, 5, 2, 3, bone)
    paint(img, 0, 100, 4, 4, 12, grey)                       # tail
    return img


# ------------------------------------------------------------------ WEREWOLF (all-fours predator stance)
# Part tree. Box = (x, y, z, w, h, d, material, decor). This list generates BOTH the texture and
# WerewolfModelData.java, so UV layout can never get out of sync.
GREY, LIGHT, DARK, WHITE, MUZZLE, BONE = "grey", "light", "dark", "white", "muzzle", "bone"

def eyes(img, u, v, w, h, d):                 # skull front face is 8x8
    fx, fy, _, _ = faces(u, v, w, h, d)["front"]
    for (cx, cy) in [(1, 2), (2, 2), (1, 3), (2, 3), (5, 2), (6, 2), (5, 3), (6, 3)]:
        put(img, fx + cx, fy + cy, (235, 28, 24))      # glowing red eyes
    for (cx, cy) in [(1, 2), (6, 2)]:
        put(img, fx + cx, fy + cy, (255, 170, 30))     # hot core
    for cx in range(8):
        put(img, fx + cx, fy + 1, (20, 22, 22))        # angry brow

def nose(img, u, v, w, h, d):
    fx, fy, _, _ = faces(u, v, w, h, d)["front"]
    put(img, fx + 1, fy, (6, 6, 8)); put(img, fx + 2, fy, (6, 6, 8))

def mouth(img, u, v, w, h, d):                # red mouth interior on the jaw's top face
    fx, fy, fw, fh = faces(u, v, w, h, d)["top"]
    for yy in range(fh):
        for xx in range(fw):
            put(img, fx + xx, fy + yy, (190 + (xx * 7) % 30, 45, 55))

def B(x, y, z, w, h, d, mat, decor=None):
    return (x, y, z, w, h, d, mat, decor)

def front_leg(side, sx):
    return [
        (side + "_arm", None, (sx * 7, 4.5, -7), [B(-2.5, 0, -2.5, 5, 8, 5, GREY)]),
        (side + "_fore", side + "_arm", (0, 8, 0), [B(-2, 0, -2, 4, 9, 4, DARK)]),
        (side + "_paw", side + "_fore", (0, 9, 0),
         [B(-3, 0, -4, 6, 3, 7, DARK)] + [B(cx, 2, -6, 1, 2, 2, BONE) for cx in (-3, -1, 1, 2)]),
    ]

def hind_leg(side, sx):
    return [
        (side + "_leg", None, (sx * 5, 10, 7), [B(-3, 0, -3, 6, 8, 7, GREY)]),
        (side + "_shin", side + "_leg", (0, 8, 2), [B(-2, 0, -2, 4, 8, 4, DARK)]),
        (side + "_foot", side + "_shin", (0, 8, 0),
         [B(-2.5, 0, -6, 5, 2, 8, DARK)] + [B(cx, 0, -8, 1, 2, 2, BONE) for cx in (-2, 0, 2)]),
    ]

PARTS = [
    ("body", None, (0, 8, 2), [B(-6, -6, -12, 12, 12, 10, GREY), B(-5, -5, -2, 10, 10, 10, DARK),
                                B(-7, -8, -13, 14, 5, 8, WHITE)]),
    ("mane", "body", (0, -7, -8), [B(-3, -5, -1, 6, 5, 8, LIGHT), B(-2, -9, 1, 4, 4, 6, WHITE),
                                    B(-1, -12, 3, 2, 3, 3, WHITE)]),
    ("mane2", "body", (0, -6, 2), [B(-2, -4, 0, 4, 4, 8, LIGHT), B(-1, -7, 3, 2, 3, 4, WHITE)]),
    ("head", "body", (0, -3, -12), [B(-4, -4, -7, 8, 8, 7, GREY, eyes), B(-2, 0, -13, 4, 3, 6, MUZZLE, nose),
                                     B(-4, -7, -3, 2, 3, 2, DARK), B(2, -7, -3, 2, 3, 2, DARK),
                                     B(-2, 3, -13, 1, 2, 1, BONE), B(1, 3, -13, 1, 2, 1, BONE)]),
    ("jaw", "head", (0, 3, -6), [B(-2, 0, -7, 4, 2, 7, MUZZLE, mouth), B(-2, -2, -7, 1, 2, 1, BONE),
                                  B(1, -2, -7, 1, 2, 1, BONE)]),
] + front_leg("right", -1) + front_leg("left", 1) + hind_leg("right", -1) + hind_leg("left", 1) + [
    ("tail", None, (0, 7, 9), [B(-2, -2, 0, 4, 4, 9, GREY)]),
    ("tail_tip", "tail", (0, 0, 9), [B(-3, -3, 0, 6, 6, 8, WHITE)]),
]

MATS = {
    GREY: lambda: fur((108, 114, 112), 14),
    LIGHT: lambda: fur((172, 178, 176), 12),
    DARK: lambda: fur((50, 54, 54), 10),
    WHITE: lambda: fur((228, 231, 229), 12),
    MUZZLE: lambda: fur((36, 38, 40), 8),
    BONE: lambda: solid((232, 230, 214)),
}

def pack(boxes, size):
    """Shelf-pack all cuboid nets into size x size; returns list of (u, v) or None."""
    order = sorted(range(len(boxes)), key=lambda i: -(boxes[i][5] + boxes[i][4]))
    pos = [None] * len(boxes)
    x = y = shelf = 0
    for i in order:
        _, _, _, w, h, d, _, _ = boxes[i]
        bw, bh = 2 * d + 2 * w, d + h
        if x + bw > size:
            x, y, shelf = 0, y + shelf, 0
        if y + bh > size:
            return None
        pos[i] = (x, y)
        x += bw
        shelf = max(shelf, bh)
    return pos

def fmt(v):
    return ("%g" % v) + "f"

def werewolf():
    boxes = [b for p in PARTS for b in p[3]]
    size = 64
    while True:
        pos = pack(boxes, size)
        if pos:
            break
        size *= 2
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mat_fns = {k: v() for k, v in MATS.items()}
    for (x, y, z, w, h, d, mat, decor), (u, v) in zip(boxes, pos):
        paint(img, u, v, w, h, d, mat_fns[mat])
        if decor:
            decor(img, u, v, w, h, d)
    # ---- emit Java model data ----
    lines = []
    it = iter(pos)
    for name, parent, piv, bs in PARTS:
        b = ".".join(
            "uv(%d, %d).cuboid(%s, %s, %s, %s, %s, %s)" % ((*next(it),) + tuple(fmt(c) for c in bx[:6])) for bx in bs)
        owner = "root" if parent is None else parent
        lines.append('        ModelPartData %s = %s.addChild("%s", ModelPartBuilder.create().%s, at(%s, %s, %s));'
                     % (name, owner, name, b, fmt(piv[0]), fmt(piv[1]), fmt(piv[2])))
    java = """package com.pixy.werewolf.client.render;

import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;

/** GENERATED by tools/generate_assets.py - do not edit by hand (edit the PARTS list in the script). */
final class WerewolfModelData {
    private WerewolfModelData() {}

    private static ModelTransform at(float x, float y, float z) {
        return ModelTransform.of(x, y, z, 0f, 0f, 0f);
    }

    static TexturedModelData create() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();
%s
        return TexturedModelData.of(data, %d, %d);
    }
}
""" % ("\n".join(lines), size, size)
    jf = os.path.join(os.path.dirname(__file__), "..", "src", "main", "java", "com", "pixy", "werewolf",
                      "client", "render", "WerewolfModelData.java")
    open(jf, "w").write(java)
    return img


if __name__ == "__main__":
    beast().save(os.path.join(OUT, "werewolf_beast.png"))
    werewolf().save(os.path.join(OUT, "pixy_werewolf.png"))
    print("textures + WerewolfModelData.java written")
