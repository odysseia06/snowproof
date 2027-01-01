"""Fairweather: three stills from an invented game about a mail airship above the clouds.

Everything is built and lit procedurally, without any outside files. Run with Blender 5.3 or later:

    blender -b --factory-startup -P fairweather.py -- <morning|noon|storm> <out.png> [--width 2560] [--samples N]

    --no-ship         leave the airship out
    --regrade         develop the last render of this mood again without rendering
    --zoom F X Y      magnify by F around a point given in 2560x1080 pixels

Cloud grids and the raw render go to a "cache" folder beside this script.
One unit is a metre. The camera sits at the origin, looks along +Y and slightly down.
"""

import bpy, sys, os, math, time, argparse
import numpy as np
import openvdb
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
PI, TAU = math.pi, math.tau
f32 = np.float32

# Half the horizontal view as a slope: 0.46 covers the centred 16:9 crop.
CROP_SLOPE = 0.46
FULL_SLOPE = CROP_SLOPE * 2560 / 1920
HORIZON_PX = 345  # height of the horizon in the 1080 px tall frame


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- shader nodes

class Nodes:
    """Small helper that turns node wiring into plain expressions."""

    def __init__(self, tree, clear=True):
        self.t = tree
        if clear:
            tree.nodes.clear()

    def new(self, kind, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        elif v is not None:
            if sock.type == "RGBA" and len(v) == 3:
                v = (*v, 1)
            sock.default_value = v

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.new("ShaderNodeMath", operation=op, use_clamp=clamp)
        for s, v in zip(n.inputs, (a, b, c)):
            self.put(s, v)
        return n.outputs[0]

    def add(self, a, b): return self.math("ADD", a, b)
    def sub(self, a, b): return self.math("SUBTRACT", a, b)
    def mul(self, a, b): return self.math("MULTIPLY", a, b)
    def div(self, a, b): return self.math("DIVIDE", a, b)
    def pow(self, a, b): return self.math("POWER", a, b)

    def step(self, x, lo, hi, a=0.0, b=1.0):
        n = self.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for s, v in zip(n.inputs, (x, lo, hi, a, b)):
            self.put(s, v)
        return n.outputs[0]

    def vec(self, op, a, b=None):
        n = self.new("ShaderNodeVectorMath", operation=op)
        self.put(n.inputs[0], a)
        if b is not None:
            self.put(n.inputs[1], b)
        return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs[0]

    def scale(self, a, k):
        n = self.new("ShaderNodeVectorMath", operation="SCALE")
        self.put(n.inputs[0], a)
        self.put(n.inputs["Scale"], k)
        return n.outputs[0]

    def mix(self, f, a, b, blend="MIX"):
        n = self.new("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        self.put(n.inputs[0], f)
        self.put(n.inputs[6], a)
        self.put(n.inputs[7], b)
        return n.outputs[2]

    def sep(self, v):
        n = self.new("ShaderNodeSeparateXYZ")
        self.put(n.inputs[0], v)
        return n.outputs

    def comb(self, x, y, z):
        n = self.new("ShaderNodeCombineXYZ")
        for s, v in zip(n.inputs, (x, y, z)):
            self.put(s, v)
        return n.outputs[0]

    def noise(self, v, scale, detail=3, rough=0.5, distort=0.0):
        n = self.new("ShaderNodeTexNoise")
        self.put(n.inputs["Vector"], v)
        for k, x in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", distort)):
            self.put(n.inputs[k], x)
        return n.outputs[0]

    def pos(self): return self.new("ShaderNodeNewGeometry").outputs["Position"]
    def normal(self): return self.new("ShaderNodeNewGeometry").outputs["Normal"]
    def obj(self): return self.new("ShaderNodeTexCoord").outputs["Object"]

    def attr(self, name, out="Color"):
        return self.new("ShaderNodeAttribute", attribute_name=name).outputs[out]


def haze_colour(n, direction, mood):
    """Colour of far air: warm towards the sun, cool away from it."""
    flat = n.vec("NORMALIZE", n.vec("MULTIPLY", direction, (1, 1, 0)))
    side = mood.get("warm_side", mood["sun"])
    s = unit([side[0], side[1], 0])
    d = n.math("MULTIPLY_ADD", n.vec("DOT_PRODUCT", flat, tuple(s)), 0.5, 0.5, clamp=True)
    return n.mix(n.pow(d, mood["haze_focus"]), mood["haze_away"], mood["haze_sun"])


def haze(n, mood):
    """Aerial perspective as (amount, colour), measured from the camera at the origin."""
    p = n.pos()
    dist = n.vec("LENGTH", p)
    near, far = mood["haze_range"]
    z = n.sep(p)[2]
    thin = n.step(z, 0, mood["haze_top"], 1.0, mood["haze_thin"])
    depth = n.mul(n.div(n.math("MAXIMUM", n.sub(dist, near), 0.0), far), thin)
    fac = n.sub(1.0, n.math("EXPONENT", n.mul(depth, -1.0)))
    fac = n.mul(fac, mood["haze_max"])
    return fac, haze_colour(n, n.vec("NORMALIZE", p), mood)


def finish_surface(n, shader, mood, hazy=True):
    """Blend a surface shader into the far air and wire the output."""
    out = n.new("ShaderNodeOutputMaterial")
    if hazy:
        fac, col = haze(n, mood)
        em = n.new("ShaderNodeEmission")
        n.put(em.inputs[0], col)
        mixer = n.new("ShaderNodeMixShader")
        n.put(mixer.inputs[0], fac)
        n.t.links.new(shader, mixer.inputs[1])
        n.t.links.new(em.outputs[0], mixer.inputs[2])
        shader = mixer.outputs[0]
    n.t.links.new(shader, out.inputs["Surface"])


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, Nodes(m.node_tree)


def principled(n, colour, rough=0.7, normal=None, **inputs):
    b = n.new("ShaderNodeBsdfPrincipled")
    n.put(b.inputs["Base Color"], colour)
    n.put(b.inputs["Roughness"], rough)
    if normal is not None:
        n.put(b.inputs["Normal"], normal)
    for k, v in inputs.items():
        n.put(b.inputs[k.replace("_", " ")], v)
    return b.outputs[0]


def bump(n, height, strength=0.5, distance=0.1):
    b = n.new("ShaderNodeBump")
    n.put(b.inputs["Strength"], strength)
    n.put(b.inputs["Distance"], distance)
    n.put(b.inputs["Height"], height)
    return b.outputs[0]


# ---------------------------------------------------------------- sky and light

def build_sky(scene, mood):
    world = bpy.data.worlds.new("sky")
    scene.world = world
    world.use_nodes = True
    n = Nodes(world.node_tree)
    d = n.vec("NORMALIZE", n.new("ShaderNodeTexCoord").outputs["Generated"])
    z = n.sep(d)[2]
    low = haze_colour(n, d, mood)
    lo, mid, hi = mood["sky_steps"]
    col = n.mix(n.step(z, 0.0, mid), low, mood["sky_mid"])
    col = n.mix(n.step(z, lo, hi), col, mood["sky_top"])
    dot = n.math("MAXIMUM", n.vec("DOT_PRODUCT", d, tuple(unit(mood["sun"]))), 0.0)
    for power, colour in mood["glow"]:
        col = n.mix(n.pow(dot, power), col, colour, "ADD")
    below = n.step(z, -0.25, 0.0)
    col = n.mix(below, mood["below"], col)
    if mood.get("sky_noise"):
        k, tint = mood["sky_noise"]
        wisps = n.noise(n.vec("MULTIPLY", d, (2.0, 2.0, 7.0)), 1.6, 5, 0.55, 0.8)
        col = n.mix(n.mul(n.step(wisps, 0.42, 0.75), k), col, tint)
    bg = n.new("ShaderNodeBackground")
    n.put(bg.inputs[0], col)
    cam = n.new("ShaderNodeLightPath").outputs["Is Camera Ray"]
    n.put(bg.inputs[1], n.add(n.mul(cam, 1.0 - mood["ambient"]), mood["ambient"]))
    out = n.new("ShaderNodeOutputWorld")
    n.t.links.new(bg.outputs[0], out.inputs[0])
    world.cycles.sampling_method = "AUTOMATIC"

    sun_lamp(scene, mood["sun"], mood["sun_power"], mood["sun_colour"], mood.get("sun_size", 1.5))
    for where, power, size in mood.get("flashes", []):  # lightning inside a cloud
        point_lamp(scene, where, power, mood["flash_colour"], size)


def sun_lamp(scene, towards, power, colour, size):
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.color, l.angle = power, colour, math.radians(size)
    ob = bpy.data.objects.new("sun", l)
    ob.rotation_euler = Vector(towards).to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(ob)
    return ob


def point_lamp(scene, where, power, colour, size, parent=None):
    l = bpy.data.lights.new("lamp", "POINT")
    l.energy, l.color, l.shadow_soft_size = power, colour, size
    ob = bpy.data.objects.new("lamp", l)
    ob.location, ob.parent, ob.visible_camera = where, parent, False
    scene.collection.objects.link(ob)
    return ob


def build_camera(scene):
    cam = bpy.data.cameras.new("camera")
    cam.sensor_width = 36
    cam.lens = 18 / FULL_SLOPE
    cam.clip_end = 60000
    ob = bpy.data.objects.new("camera", cam)
    pitch = math.atan((540 - HORIZON_PX) / 1280 * FULL_SLOPE)
    ob.rotation_euler = (PI / 2 - pitch, 0, 0)
    scene.collection.objects.link(ob)
    scene.camera = ob
    return ob


# ---------------------------------------------------------------- noise

def worley_tile(cells, res, seed):
    """Tileable 3D distance to the nearest point, in cell units."""
    pts = np.random.default_rng(seed).random((cells,) * 3 + (3,)).astype(f32)
    g = (np.arange(res, dtype=f32) + 0.5) / res * cells
    c = np.floor(g).astype(int)
    fr = g - c
    best = np.full((res,) * 3, 9, f32)
    r = (-1, 0, 1)
    for i in r:
        for j in r:
            for k in r:
                q = pts[np.ix_((c + i) % cells, (c + j) % cells, (c + k) % cells)]
                dx = q[..., 0] + i - fr[:, None, None]
                dy = q[..., 1] + j - fr[None, :, None]
                dz = q[..., 2] + k - fr[None, None, :]
                np.minimum(best, dx * dx + dy * dy + dz * dz, out=best)
    return np.sqrt(best)


def value_tile(res, seed):
    """Tileable smooth 2D noise in 0..1 with one feature per cell of 8 texels."""
    a = np.random.default_rng(seed).random((res, res)).astype(f32)
    k = np.fft.fftfreq(res) * res
    f = np.exp(-(k[:, None] ** 2 + k[None, :] ** 2) / (res / 9) ** 2)
    a = np.fft.ifft2(np.fft.fft2(a) * f).real
    return ((a - a.min()) / (a.max() - a.min())).astype(f32)


def sample(tile, *coords):
    """Linear lookup into a periodic tile; coords in texels."""
    r = tile.shape[0]
    idx, fr = [], []
    for c in coords:
        b = np.floor(c)
        fr.append((c - b).astype(f32))
        idx.append(b.astype(np.int32) % r)
    out = 0
    for corner in np.ndindex(*(2,) * len(coords)):
        w, ix = 1, []
        for a, i, t in zip(corner, idx, fr):
            w = w * (t if a else 1 - t)
            ix.append((i + a) % r)
        out = out + w * tile[tuple(ix)]
    return out


# ---------------------------------------------------------------- clouds

def ramp_width(voxel):
    """Metres over which a grid stores the cloud edge, wide enough to interpolate well."""
    return max(7.0, voxel * 3.0)


class CloudField:
    """Cloud sea as a height above which the air is clear, folded by 3D billows."""

    def __init__(self, mood):
        self.m = mood
        self.w = worley_tile(7, 112, 3)
        self.v = [value_tile(128, s) for s in (11, 12, 13)]

    def base(self, x, y):
        m = self.m
        h = np.full(np.broadcast(x, y).shape, m["sea"], f32)
        for (size, amp), tile in zip(m["swell"], self.v):
            s = 8 / size
            h += amp * (sample(tile, x * s + 31, y * s * 1.25 + 7) - 0.5) * 2
        for cx, cy, rx, ry, turn, top in m["banks"]:
            c, s = math.cos(turn), math.sin(turn)
            u = ((x - cx) * c + (y - cy) * s) / rx
            v = (-(x - cx) * s + (y - cy) * c) / ry
            h += top * np.exp(-(u * u + v * v))
        calm = smooth(*m["calm"], y)
        return h, 0.4 + 0.6 * calm

    def billow(self, x, y, z, voxel):
        out = 0
        for i, (size, amp) in enumerate(self.m["billows"]):
            if size < voxel * 2.5:
                continue
            s = 16 / size
            o = i * 37.7
            f = sample(self.w, x * s + o, y * s + o * 2, z * s * 1.15 + o)
            out = out + amp * (0.62 - f * f * 1.25)
        return out

    def grid(self, lo, hi, voxel, path):
        m = self.m
        x = np.arange(lo[0], hi[0], voxel, dtype=f32)
        y = np.arange(lo[1], hi[1], voxel, dtype=f32)
        z = np.arange(lo[2], hi[2], voxel, dtype=f32)
        X, Y = np.meshgrid(x, y, indexing="ij")
        base, rough = self.base(X, Y)
        # Keep only what the camera can see, with room for shadows.
        seen = np.abs(X) < Y * FULL_SLOPE * 1.12 + 90
        reach = sum(a for _, a in m["billows"]) * 0.75
        soft = ramp_width(voxel)
        vol = np.zeros((len(x), len(y), len(z)), f32)
        for k, zz in enumerate(z):
            d = base - zz
            full = d > reach + soft
            tow = np.full_like(d, -1e3)
            for tx, ty, tz, rx, ry, rz in m["towers"]:
                i0, i1 = np.searchsorted(x, (tx - rx * 1.5, tx + rx * 1.5))
                j0, j1 = np.searchsorted(y, (ty - ry * 1.5, ty + ry * 1.5))
                if abs(zz - tz) > rz * 1.5 or i0 == i1 or j0 == j1:
                    continue
                box = np.s_[i0:i1, j0:j1]
                q = np.sqrt(((X[box] - tx) / rx) ** 2 + ((Y[box] - ty) / ry) ** 2 + ((zz - tz) / rz) ** 2)
                tow[box] = smax(tow[box], (1 - q) * min(rx, ry, rz), 8.0)
            todo = seen & ~full & ((d > -reach) | (tow > -reach))
            layer = full.astype(f32)
            if todo.any():
                px, py = X[todo], Y[todo]
                b = self.billow(px, py, zz, voxel)
                f = np.maximum(d[todo] + b * rough[todo], tow[todo] + b * m["tower_rough"])
                layer[todo] = np.clip(f / soft, 0, 1)  # a wide ramp; the shader cuts the edge
            vol[:, :, k] = layer * seen
        vol *= smooth(lo[2] - 1, lo[2] + voxel * 4, z)[None, None, :]
        g = openvdb.FloatGrid()
        g.copyFromArray(vol, tolerance=0.004)
        g.name = "density"
        t = openvdb.createLinearTransform(voxelSize=float(voxel))
        t.postTranslate(tuple(float(v) for v in lo))
        g.transform = t
        openvdb.write(path, grids=[g])
        return vol.size


def cloud_material(mood, voxel):
    """Cuts a crisp, slightly torn edge out of the stored ramp, then fades it into the air."""
    m, n = material("cloud")
    dens = n.new("ShaderNodeVolumeInfo").outputs["Density"]
    size = max(4.5, voxel * 3.0)
    torn = n.noise(n.pos(), 1 / size, 1, 0.5)
    edge = n.mul(n.sub(torn, 0.5), mood["tatter"] * size / ramp_width(voxel))
    cut = ramp_width(voxel) / max(mood["soft"], voxel * 1.2)
    dens = n.math("MULTIPLY_ADD", n.add(n.sub(dens, 0.45), edge), cut, 0.5, clamp=True)
    fac, col = haze(n, mood)
    dens = n.mul(dens, mood["thickness"])
    sc = n.new("ShaderNodeVolumeScatter")
    n.put(sc.inputs["Color"], mood["cloud"])
    n.put(sc.inputs["Density"], n.mul(dens, n.sub(1.0, fac)))
    n.put(sc.inputs["Anisotropy"], mood["aniso"])
    ab = n.new("ShaderNodeVolumeAbsorption")
    n.put(ab.inputs["Color"], (0, 0, 0))
    n.put(ab.inputs["Density"], n.mul(dens, fac))
    em = n.new("ShaderNodeEmission")
    n.put(em.inputs[0], n.mix(fac, mood["cloud_fill"], col))
    n.put(em.inputs[1], dens)
    a1, a2 = n.new("ShaderNodeAddShader"), n.new("ShaderNodeAddShader")
    n.t.links.new(sc.outputs[0], a1.inputs[0])
    n.t.links.new(ab.outputs[0], a1.inputs[1])
    n.t.links.new(a1.outputs[0], a2.inputs[0])
    n.t.links.new(em.outputs[0], a2.inputs[1])
    out = n.new("ShaderNodeOutputMaterial")
    n.t.links.new(a2.outputs[0], out.inputs["Volume"])
    return m


def build_clouds(scene, mood, name):
    field = CloudField(mood)
    for i, (lo, hi, voxel) in enumerate(mood["grids"]):
        t = time.time()
        path = f"{HERE}/cache/{name}_{i}.vdb"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        size = field.grid(lo, hi, voxel, path)
        v = bpy.data.volumes.new(f"cloud{i}")
        v.filepath = path
        v.render.space = "WORLD"
        v.materials.append(cloud_material(mood, voxel))
        scene.collection.objects.link(bpy.data.objects.new(f"cloud{i}", v))
        print(f"cloud grid {i}: {size/1e6:.1f}M voxels, {time.time()-t:.1f}s", flush=True)


def build_bolt(scene, mood):
    """A forked bolt dropping out of the lit cloud."""
    m, n = material("lightning")
    e = n.new("ShaderNodeEmission")
    n.put(e.inputs[0], mood["flash_colour"])
    n.put(e.inputs[1], mood["bolt_power"])
    finish_surface(n, e.outputs[0], mood, hazy=False)
    rng = np.random.default_rng(mood["bolt_seed"])
    k = Kit()

    def fork(a, b, width, depth):
        p = np.array([a, b], float)
        rough = np.linalg.norm(p[1] - p[0]) * 0.16
        for _ in range(6):
            mid = (p[1:] + p[:-1]) / 2 + rng.normal(0, rough, (len(p) - 1, 3)) * (1, 0.3, 0.45)
            q = np.empty((len(p) * 2 - 1, 3))
            q[::2], q[1::2] = p, mid
            p, rough = q, rough * 0.52
        k.tube("bolt", p, np.linspace(width, width * 0.45, len(p)), 5)
        if depth:
            for s in rng.choice(np.arange(8, 50), 3, replace=False):
                d = (p[-1] - p[0]) * rng.uniform(0.25, 0.45)
                d[0] += rng.choice((-1, 1)) * np.linalg.norm(d) * rng.uniform(0.4, 0.9)
                fork(p[s], p[s] + d, width * 0.5, depth - 1)

    fork(*mood["bolt"], 0.42, 2)
    k.build(scene, "bolt", {"bolt": m})
# ---------------------------------------------------------------- mesh building

class Kit:
    """Collects simple parts and turns them into one object per material."""

    def __init__(self, seed=1):
        self.parts = {}
        self.rng = np.random.default_rng(seed)

    def add(self, mat, verts, faces, place=None, tone=None):
        v = np.asarray(verts, float).reshape(-1, 3)
        if place is not None:
            m = np.array(place)
            v = v @ m[:3, :3].T + m[:3, 3]
        if tone is None:
            tone = self.rng.random()
        p = self.parts.setdefault(mat, [[], [], [], 0])
        p[0].append(v)
        p[1].extend(tuple(int(i) + p[3] for i in f) for f in faces)
        p[2].append(np.full(len(v), tone) if np.isscalar(tone) else np.asarray(tone))
        p[3] += len(v)

    def grid(self, mat, pts, place=None, close_u=False, close_v=False, tone=None, keep=None):
        """pts is an array (nu, nv, 3); neighbouring points become quads."""
        pts = np.asarray(pts, float)
        nu, nv = pts.shape[:2]
        iu, iv = np.arange(nu if close_u else nu - 1), np.arange(nv if close_v else nv - 1)
        a, b = np.meshgrid(iu, iv, indexing="ij")
        a2, b2 = (a + 1) % nu, (b + 1) % nv
        q = np.stack([a * nv + b, a2 * nv + b, a2 * nv + b2, a * nv + b2], -1).reshape(-1, 4)
        if keep is not None:
            q = q[keep[a, b].ravel()]
        t = tone.ravel() if isinstance(tone, np.ndarray) else tone
        self.add(mat, pts.reshape(-1, 3), q, place, t)

    def box(self, mat, centre, size, place=None, tone=None, taper=1.0):
        x, y, z = np.array(size) / 2
        v = [(sx * x * (taper if sz > 0 else 1), sy * y * (taper if sz > 0 else 1), sz * z)
             for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        self.add(mat, np.array(v) + centre, f, place, tone)

    def tube(self, mat, path, radius, sides=8, place=None, tone=None, caps=True):
        p = np.asarray(path, float)
        r = np.broadcast_to(np.asarray(radius, float), (len(p),))
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        ref = np.array([0, 0, 1.0]) if abs(t[0][2]) < 0.9 else np.array([1.0, 0, 0])
        n = np.cross(t, ref)
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        b = np.cross(t, n)
        a = np.linspace(0, TAU, sides, endpoint=False)
        ring = (n[:, None] * np.cos(a)[None, :, None] + b[:, None] * np.sin(a)[None, :, None])
        pts = p[:, None] + ring * r[:, None, None]
        self.grid(mat, pts, place, close_v=True, tone=tone)
        if caps:
            for e, s in ((0, 1), (-1, -1)):
                self.add(mat, pts[e], [tuple(range(sides))[::s]], place, tone)

    def lathe(self, mat, profile, place=None, sides=24, tone=None):
        """Spin (height, radius) pairs around the local x axis."""
        pr = np.asarray(profile, float)
        a = np.linspace(0, TAU, sides, endpoint=False)
        pts = np.empty((len(pr), sides, 3))
        pts[..., 0] = pr[:, None, 0]
        pts[..., 1] = pr[:, None, 1] * np.cos(a)
        pts[..., 2] = pr[:, None, 1] * np.sin(a)
        self.grid(mat, pts, place, close_v=True, tone=tone)

    def ball(self, mat, centre, radius, place=None, tone=None, n=12):
        a = np.linspace(0, PI, n)
        r = np.broadcast_to(radius, 3)
        u = np.linspace(0, TAU, n * 2, endpoint=False)
        pts = np.stack([np.sin(a)[:, None] * np.cos(u), np.sin(a)[:, None] * np.sin(u),
                        np.cos(a)[:, None] * np.ones_like(u)], -1) * r + np.asarray(centre)
        self.grid(mat, pts, place, close_v=True, tone=tone)

    def build(self, scene, name, mats, parent=None, angle=35):
        obs = []
        for key, (v, f, tone, _) in self.parts.items():
            me = bpy.data.meshes.new(f"{name}-{key}")
            me.from_pydata(np.concatenate(v), [], f)
            at = me.attributes.new("tone", "FLOAT", "POINT")
            at.data.foreach_set("value", np.concatenate(tone).astype(f32))
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(angle))
            me.materials.append(mats[key])
            ob = bpy.data.objects.new(me.name, me)
            ob.parent = parent
            scene.collection.objects.link(ob)
            obs.append(ob)
        return obs


def at(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    return Matrix.LocRotScale(Vector((x, y, z)), Euler((rx, ry, rz)), Vector((s, s, s)))


# ---------------------------------------------------------------- the airship
# Local axes: x to the nose, y to port, z up, origin in the middle of the envelope.

NOSE, TAIL, GIRTH, GORES = 12.8, -14.4, 3.45, 16
RINGS = [10.6, 7.9, 4.9, 1.7, -1.6, -4.7, -7.6, -10.4]
BAND = (-6.9, -3.9)


def hull_radius(x):
    """Radius of the envelope: full shoulders, long fine tail."""
    t = (NOSE - np.asarray(x, float)) / (NOSE - TAIL)
    peak = 0.38
    f = np.clip(1 - t / peak, 0, 1)
    b = np.clip((t - peak) / (1 - peak), 0, 1)
    return GIRTH * np.where(t < peak, (1 - f ** 2.25) ** 0.56, (1 - b ** 1.85) ** 1.02)


def cloth_radius(x, a):
    """Envelope radius with the cloth swelling between gores and sagging between rings."""
    r = hull_radius(x)
    gore = np.abs(np.sin(a * GORES / 2)) ** 0.75
    gap = np.min([np.abs(x - q) for q in RINGS], axis=0)
    sag = smooth(0, 1.5, gap)
    return r * (1 + 0.020 * gore - 0.016 * sag * (0.4 + 0.6 * gore))


TEAR = dict(x=3.6, a=-PI / 2 + 0.22, length=3.3, width=1.25, turn=0.42)


def tear_mask(x, a):
    """Below zero inside the torn hole. Angles run from up (0) to port (+) and starboard (-)."""
    u = x - TEAR["x"]
    v = ((a - TEAR["a"] + PI) % TAU - PI) * GIRTH
    c, s = math.cos(TEAR["turn"]), math.sin(TEAR["turn"])
    p, q = u * c + v * s, -u * s + v * c
    jag = 0.20 * np.sin(p * 3.7 + 1) + 0.13 * np.sin(p * 8.3 + q * 3) + 0.05 * np.sin(p * 21 + 2)
    wide = TEAR["width"] * (0.75 + 0.35 * np.sin(p * 1.1 + 0.6))
    return np.hypot(p / TEAR["length"], (q + jag * 0.8) / wide) - 1


def cloth_shader(mood):
    m, n = material("envelope cloth")
    p = n.obj()
    x, y, z = n.sep(p)
    a = n.math("ARCTAN2", y, z)
    r = n.math("SQRT", n.add(n.mul(y, y), n.mul(z, z)))
    g = n.mul(a, GORES / TAU)
    off = n.sub(g, n.math("ROUND", g))
    seam = n.mul(n.math("ABSOLUTE", off), n.mul(r, TAU / GORES))
    ring = None
    for q in RINGS:
        d = n.math("ABSOLUTE", n.sub(x, q))
        ring = d if ring is None else n.math("MINIMUM", ring, d)
    near = n.math("MINIMUM", seam, ring)
    tape = n.step(near, 0.10, 0.13, 1.0, 0.0)
    stitch = n.step(n.math("ABSOLUTE", n.sub(near, 0.115)), 0.012, 0.035, 1.0, 0.0)
    shade = n.step(near, 0.0, 0.75, 1.0, 0.0)
    cell = n.comb(n.math("FLOOR", g), n.math("FLOOR", n.mul(x, 0.32)), 0.0)
    w = n.new("ShaderNodeTexWhiteNoise")
    n.put(w.inputs["Vector"], cell)
    col = n.mix(w.outputs["Value"], hexc("efe5cf"), hexc("e0d0ae"))
    col = n.mix(n.mul(shade, 0.22), col, hexc("a58d68"))
    stain = n.step(n.noise(n.vec("MULTIPLY", p, (0.35, 1, 1)), 0.7, 5, 0.6), 0.45, 0.8)
    col = n.mix(n.mul(stain, 0.14), col, hexc("b3a07e"))
    # Airmail border: red and blue bars leaning across a cream band.
    turn = n.add(n.mul(a, 7 / TAU), n.mul(x, 0.25))
    f = n.math("FRACT", turn)
    red = n.mul(n.step(f, 0.0, 0.006), n.step(f, 0.285, 0.291, 1, 0))
    blue = n.mul(n.step(f, 0.5, 0.506), n.step(f, 0.785, 0.791, 1, 0))
    lo, hi = BAND
    inside = n.mul(n.step(x, lo + 0.22, lo + 0.25), n.step(x, hi - 0.25, hi - 0.22, 1, 0))
    line = n.math("MINIMUM", n.math("ABSOLUTE", n.sub(x, lo)), n.math("ABSOLUTE", n.sub(x, hi)))
    line = n.step(line, 0.07, 0.10, 1, 0)
    worn = n.sub(1.0, n.mul(n.step(n.noise(p, 2.2, 5, 0.65), 0.52, 0.72), 0.25))
    between = n.mul(n.step(x, lo - 0.1, lo - 0.07), n.step(x, hi + 0.07, hi + 0.1, 1, 0))
    col = n.mix(n.mul(between, 0.75), col, hexc("f4ead2"))
    col = n.mix(n.mul(n.mul(red, inside), worn), col, hexc("b92c24"))
    col = n.mix(n.mul(n.mul(blue, inside), worn), col, hexc("24549c"))
    col = n.mix(n.mul(line, worn), col, hexc("1f3f78"))
    col = n.mix(n.mul(tape, 0.22), col, hexc("fff3d6"))
    col = n.mix(n.mul(stitch, 0.45), col, hexc("6f5534"))
    wrinkle = n.noise(n.vec("MULTIPLY", p, (0.9, 2.4, 2.4)), 1.0, 4, 0.55, 0.6)
    height = n.add(n.mul(wrinkle, 0.16), n.mul(tape, 0.03))
    nor = bump(n, height, 0.55, 0.5)
    sh = principled(n, col, 0.78, nor, Sheen_Weight=0.15, Specular_IOR_Level=0.25)
    tr = n.new("ShaderNodeBsdfTranslucent")
    n.put(tr.inputs["Color"], n.mix(0.5, col, hexc("ffdcb0")))
    mx = n.new("ShaderNodeMixShader")
    n.put(mx.inputs[0], 0.10)
    n.t.links.new(sh, mx.inputs[1])
    n.t.links.new(tr.outputs[0], mx.inputs[2])
    finish_surface(n, mx.outputs[0], mood, hazy=False)
    return m


def plain(name, colour, rough=0.7, vary=0.25, grain=None, **kw):
    """Painted or raw material whose brightness varies part by part."""
    m, n = material(name)
    t = n.attr("tone", "Fac")
    col = n.mix(t, tuple(c * (1 - vary) for c in colour), tuple(min(1, c * (1 + vary)) for c in colour))
    nor = None
    if grain:
        g = n.noise(n.vec("MULTIPLY", n.obj(), grain), 3.0, 5, 0.6, 0.4)
        col = n.mix(n.mul(n.step(g, 0.35, 0.7), 0.5), col, tuple(c * 0.45 for c in colour))
        nor = bump(n, g, 0.25, 0.05)
    finish_surface(n, principled(n, col, rough, nor, **kw), None, hazy=False)
    return m


def glowing(name, colour, power):
    m, n = material(name)
    e = n.new("ShaderNodeEmission")
    n.put(e.inputs[0], colour)
    n.put(e.inputs[1], power)
    finish_surface(n, e.outputs[0], None, hazy=False)
    return m


def ship_materials(mood):
    lamp = mood["lamps"]
    spin, n = material("spinning blades")
    mx = n.new("ShaderNodeMixShader")
    n.put(mx.inputs[0], 0.13)
    n.t.links.new(n.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    n.t.links.new(principled(n, hexc("b98b5c"), 0.6), mx.inputs[2])
    finish_surface(n, mx.outputs[0], mood, hazy=False)
    return {
        "cloth": cloth_shader(mood),
        "fin": fin_shader(),
        "flap": plain("loose cloth", hexc("dcc79c"), 0.85, 0.15),
        "gas": plain("gas cell", hexc("6d5a44"), 0.5, 0.1),
        "strut": plain("frame wood", hexc("a9794a"), 0.6, 0.15),
        "hull": plain("hull planks", hexc("9c6638"), 0.5, 0.28, (0.35, 3, 3), Coat_Weight=0.15),
        "deck": plain("deck", hexc("c99b63"), 0.7, 0.2, (0.4, 4, 4)),
        "trim": plain("dark trim", hexc("57351f"), 0.45, 0.15),
        "cream": plain("cream paint", hexc("f1e6c8"), 0.55, 0.05),
        "cabin": plain("cabin paint", hexc("efe3c6"), 0.55, 0.06),
        "roof": plain("cabin roof", hexc("24508c"), 0.45, 0.06, Coat_Weight=0.2),
        "red": plain("red paint", hexc("c33a2c"), 0.55, 0.08),
        "blue": plain("blue paint", hexc("24508c"), 0.55, 0.08),
        "brass": plain("brass", hexc("d3a250"), 0.3, 0.1, Metallic=1.0),
        "iron": plain("iron", hexc("3a3a40"), 0.5, 0.1, Metallic=0.6),
        "rope": plain("rope", hexc("7d6344"), 0.9, 0.1),
        "sack": plain("mail sack", hexc("d2b98c"), 0.95, 0.16),
        "coat": plain("coat", hexc("2f4a6e"), 0.9, 0.05),
        "skin": plain("skin", hexc("c98d68"), 0.6, 0.02),
        "spin": spin,
        "pane": glowing("window glow", hexc("ffb65c"), lamp),
        "lamp": glowing("lantern glow", hexc("ffc472"), lamp * 3.2),
    }


def fin_shader():
    m, n = material("fin cloth")
    s = n.attr("tone", "Fac")
    p = n.obj()
    rib = n.math("ABSOLUTE", n.sub(n.math("FRACT", n.mul(s, 7.0)), 0.5))
    rib = n.step(rib, 0.04, 0.16, 1.0, 0.0)
    col = n.mix(n.noise(p, 0.9, 4, 0.6), hexc("efe5cf"), hexc("ddccaa"))
    col = n.mix(n.mul(rib, 0.25), col, hexc("9c8056"))
    col = n.mix(n.step(s, 0.74, 0.745), col, hexc("b92c24"))
    col = n.mix(n.mul(n.step(s, 0.68, 0.685), n.step(s, 0.715, 0.72, 1, 0)), col, hexc("1f3f78"))
    finish_surface(n, principled(n, col, 0.8, bump(n, rib, 0.5, 0.08)), None, hazy=False)
    return m


def build_envelope(k, torn):
    fine = 1.9 if torn else 1
    xs = NOSE - (NOSE - TAIL) * (0.5 - 0.5 * np.cos(np.linspace(0, PI, int(320 * fine)))) ** 0.97
    xs[0], xs[-1] = NOSE - 0.02, TAIL + 0.02
    a = np.linspace(-PI, PI, int(352 * fine), endpoint=False)
    X, A = np.meshgrid(xs, a, indexing="ij")
    R = cloth_radius(X, A)
    pts = np.stack([X, R * np.sin(A), R * np.cos(A)], -1)
    keep = None
    if torn:
        keep = tear_mask(X, A) > 0
        # Cloth curls outwards along the edge of the hole.
        lift = smooth(0.35, 0.0, np.abs(tear_mask(X, A))) * 0.14
        pts[..., 1:] *= (1 + lift / np.maximum(R, 0.5))[..., None]
    k.grid("cloth", pts, close_v=True, keep=keep, tone=0.5)
    if torn:
        q = pts.copy()
        q[..., 1:] *= 0.80
        k.grid("gas", q[20:-20], close_v=True, tone=0.5)
        for x in np.arange(-1.6, 8.2, 1.1):
            r = hull_radius(x) * 0.975
            c = np.linspace(0, TAU, 65)
            k.tube("strut", np.stack([np.full(65, x), r * np.sin(c), r * np.cos(c)], -1), 0.065, 6)
        for g in range(GORES * 2):
            c = g / GORES / 2 * TAU
            x = np.linspace(-2, 9, 40)
            r = hull_radius(x) * 0.985
            k.tube("strut", np.stack([x, r * math.sin(c), r * math.cos(c)], -1), 0.045, 6)
        build_flaps(k)
    # Nose cap with mooring ring, tail cone.
    cap = np.linspace(0, 1.15, 14)
    k.lathe("brass", [(NOSE + 0.06 - c, hull_radius(NOSE - c) * 1.035 + 0.03) for c in cap] + [(NOSE - 1.15, 0.5)], sides=48)
    k.lathe("brass", [(NOSE + 0.55, 0.0), (NOSE + 0.55, 0.10), (NOSE + 0.2, 0.16), (NOSE - 0.1, 0.34)], sides=20)
    ring = np.linspace(0, TAU, 25)
    k.tube("iron", np.stack([NOSE + 0.72 + 0.2 * np.cos(ring), 0 * ring, 0.2 * np.sin(ring)], -1), 0.05, 6)
    k.lathe("brass", [(TAIL + 1.3, hull_radius(TAIL + 1.3) * 1.05), (TAIL + 0.5, hull_radius(TAIL + .5) * 1.1), (TAIL - 0.25, 0.1), (TAIL - 0.55, 0.0)], sides=32)
    # Leather girdles that carry the gondola.
    for x in RINGS[1:6]:
        c = np.linspace(0, TAU, 129)
        r = cloth_radius(np.full_like(c, x), c) + 0.02
        pts = np.stack([[np.full_like(c, x + d), r * np.sin(c), r * np.cos(c)] for d in (-0.07, 0.07)], 0)
        k.grid("trim", np.moveaxis(pts, 1, 2), tone=0.6)


def build_flaps(k):
    """Loose cloth: a big flap peeled back from the aft edge and a few streaming strips."""
    rng = np.random.default_rng(5)
    def strip(x0, a0, wide, long, lift, taper, tone, skew=0.0):
        s = np.linspace(0, 1, 34)
        w = np.linspace(-0.5, 0.5, 13)
        S, W = np.meshgrid(s, w, indexing="ij")
        ph = rng.random() * 6
        rag = 1 + 0.10 * np.sin(S * 15 + ph) + 0.06 * np.sin(S * 37 + ph)
        width = wide * (1 - taper * S ** 1.5) * rag
        x = x0 + W * skew - S * long * (1 - 0.12 * np.cos(W * 9 + ph) * S)
        ang = a0 + W * width / GIRTH + 0.05 * np.sin(S * 7 + ph) * S
        out = 0.04 + lift * np.sin(np.clip(S * 1.25, 0, 1) * PI / 2) + 0.20 * np.sin(S * 9 + ph + W * 1.5) * S
        r = hull_radius(x) + out
        k.grid("flap", np.stack([x, r * np.sin(ang), r * np.cos(ang)], -1), tone=tone)
    c = TEAR["a"]
    strip(1.2, c - 0.27, 1.7, 3.3, 0.85, 0.72, 0.75, 0.7)
    strip(2.2, c + 0.16, 0.9, 3.0, 0.70, 0.75, 0.45, -0.5)
    strip(3.7, c + 0.42, 0.55, 3.0, 0.55, 0.8, 0.9)
    strip(5.4, c + 0.66, 0.50, 2.4, 0.50, 0.8, 0.6)
    strip(3.2, c - 0.42, 0.50, 2.8, 0.60, 0.8, 0.3)


def build_fins(k):
    s = np.linspace(0, 1, 40)
    c = np.linspace(0, 1, 30)
    S, C = np.meshgrid(s, c, indexing="ij")
    for turn, size in ((0, 1.0), (PI / 2 + 0.3, 0.92), (-PI / 2 - 0.3, 0.92), (PI, 0.72)):
        lead = -6.9 - 4.7 * S ** 0.72 * size
        trail = -12.9 - 1.15 * np.sin(S * PI * 0.62) * size + 0.9 * S ** 6
        tip = smooth(1.0, 0.86, S)
        mid = (lead + trail) / 2
        lead = mid + (lead - mid) * (0.35 + 0.65 * np.sqrt(tip))
        trail = mid + (trail - mid) * (0.35 + 0.65 * np.sqrt(tip))
        x = lead + (trail - lead) * C
        rad = 0.22 + S * 4.95 * size
        thick = 0.19 * np.sqrt(np.clip(np.sin(PI * np.clip(C, 0, 1) ** 0.6), 0, 1)) * (1 - 0.6 * S) + 0.02
        for side in (-1, 1):
            p = np.stack([x, side * thick, rad], -1)
            k.grid("fin", p, at(rx=-turn), tone=S.copy())
        # Hinge of the moving surface, set into the cloth.
        h = 0.68
        q = np.stack([lead[:, 0] + (trail[:, 0] - lead[:, 0]) * h, 0 * s, rad[:, 0]], -1)[2:-3]
        for side in (-1, 1):
            e = q + np.array([0, side * 0.13, 0]) * (1 - 0.55 * s[2:-3])[:, None]
            k.tube("trim", e, 0.045, 6, at(rx=-turn), tone=0.4)
        edge = np.stack([lead[:, 0], 0 * s, rad[:, 0]], -1)
        k.tube("trim", edge, 0.06, 8, at(rx=-turn), tone=0.7)


# Gondola ------------------------------------------------------------------

DECK, KEEL = -7.15, -8.75
STERN, BOW = -5.6, 5.5


def gondola_line(s):
    """Half beam, rail height and keel height along the boat; s runs stern (0) to bow (1)."""
    beam = 1.42 * (0.72 + 0.28 * np.sin(np.clip(s / 0.55, 0, 1) * PI / 2)) * np.clip(1 - np.clip((s - 0.55) / 0.45, 0, 1) ** 2.3, 0.02, 1)
    rail = DECK + 0.28 + 0.50 * np.clip((s - 0.55) / 0.45, 0, 1) ** 2 + 0.32 * np.clip((0.3 - s) / 0.3, 0, 1) ** 2
    keel = KEEL + 1.5 * np.clip((s - 0.62) / 0.38, 0, 1) ** 2.4 + 0.45 * np.clip((0.22 - s) / 0.22, 0, 1) ** 1.6
    return beam, rail, keel


def build_gondola(k):
    s = np.linspace(0, 1, 60)
    beam, rail, keel = gondola_line(s)
    x = STERN + (BOW - STERN) * s
    strakes = 7
    for side in (-1, 1):
        for j in range(strakes):
            t0, t1 = j / strakes, (j + 1) / strakes + 0.03
            def point(t, lift):
                t = np.minimum(t, 1.0)
                w = beam * np.clip(t, 0, 1) ** 0.42 * (1 + 0.05 * np.sin(t * PI)) + lift
                return np.stack([x, side * w, keel + (rail - keel) * t ** 1.25], -1)
            pts = np.stack([point(t0, 0.055), point((t0 + t1) / 2, 0.04), point(t1, 0.012)], 0)
            k.grid("blue" if j == strakes - 1 else "hull", pts)
            if j:
                seam = point(t0 + 0.02, 0.05)
                k.tube("cream" if j == strakes - 1 else "trim", seam, 0.03 if j == strakes - 1 else 0.018, 5, tone=0.4)
        k.tube("trim", np.stack([x, side * (beam + 0.05), rail + 0.02], -1), 0.085, 8, tone=0.5)
        posts = np.linspace(0.02, 0.93, 15)
        bp, rp, _ = gondola_line(posts)
        xp = STERN + (BOW - STERN) * posts
        for i in range(len(posts)):
            k.tube("trim", [(xp[i], side * bp[i], rp[i]), (xp[i], side * bp[i] * 1.01, rp[i] + 0.82)], 0.035, 6, tone=0.5)
        sel = s < 0.94
        k.tube("hull", np.stack([x, side * beam * 1.01, rail + 0.84], -1)[sel], 0.06, 8, tone=0.9)
        k.tube("rope", np.stack([x, side * beam * 1.01, rail + 0.45], -1)[sel], 0.028, 6)
    # Transom, deck, keel beam and stem post.
    w = np.linspace(0, 1, 12)
    col = beam[0] * w ** 0.42 * (1 + 0.05 * np.sin(w * PI)) + 0.03
    h = keel[0] + (rail[0] - keel[0]) * w ** 1.25
    pts = np.stack([np.stack([np.full(12, STERN), sg * col, h], -1) for sg in (-1, 1)], 0)
    k.grid("hull", pts, tone=0.25)
    dk = np.stack([np.stack([x, sg * beam * 0.97, rail - 0.26], -1) for sg in (-1, 1)], 0)
    k.grid("deck", dk, tone=0.6)
    k.tube("trim", np.stack([x, 0 * x, keel - 0.02], -1), 0.11, 8, tone=0.3)
    k.tube("trim", [(BOW - 0.05, 0, rail[-1] - 0.5), (BOW + 0.22, 0, rail[-1] + 0.3), (BOW + 0.18, 0, rail[-1] + 0.95), (BOW - 0.12, 0, rail[-1] + 1.15)], [0.12, 0.12, 0.10, 0.07], 8)
    for sg in (-1, 1):  # bow rail meets the stem
        k.tube("hull", [(x[sel][-1], sg * beam[sel][-1] * 1.01, rail[sel][-1] + 0.84), (BOW + 0.16, 0, rail[-1] + 0.86)], 0.06, 8, tone=0.9)
    build_cabin(k)
    build_cargo(k)
    build_engines(k)
    build_rigging(k)
    build_pilot(k)
    # Stern lantern on a curved post.
    c = np.linspace(0, 1, 10)
    top = rail[0] + 0.3
    k.tube("trim", np.stack([STERN - 0.05 - 0.75 * np.sin(c * PI * 0.5), 0 * c, top + 1.75 * c], -1), 0.055, 8)
    lantern(k, STERN - 0.82, 0, top + 1.45, 1.35)
    lantern(k, BOW + 0.30, 0, rail[-1] + 0.72, 0.85)


def lantern(k, x, y, z, s=1.0):
    k.lathe("lamp", [(-0.20 * s, 0.0), (-0.20 * s, 0.13 * s), (0.10 * s, 0.15 * s), (0.10 * s, 0)], at(x, y, z, ry=-PI / 2), 12)
    k.lathe("brass", [(0.10 * s, 0.20 * s), (0.17 * s, 0.17 * s), (0.28 * s, 0.05 * s), (0.34 * s, 0.03 * s)], at(x, y, z, ry=-PI / 2), 12)
    k.lathe("brass", [(-0.27 * s, 0.0), (-0.27 * s, 0.15 * s), (-0.20 * s, 0.17 * s), (-0.19 * s, 0.0)], at(x, y, z, ry=-PI / 2), 12)
    for i in range(4):
        a = i * PI / 2 + PI / 4
        q = np.array([math.cos(a), math.sin(a)]) * 0.155 * s
        k.tube("brass", [(x + q[0], y + q[1], z - 0.2 * s), (x + q[0], y + q[1], z + 0.12 * s)], 0.016 * s, 5)


CABIN = (-0.9, 2.9, 1.02, 1.95)  # aft end, fore end, half width, wall height


def build_cabin(k):
    a, f, w, h = CABIN
    z0 = DECK + 0.02
    mid, length = (a + f) / 2, f - a
    k.box("cabin", (mid, 0, z0 + h / 2), (length, 2 * w, h), tone=0.5)
    k.box("hull", (mid, 0, z0 + 0.32), (length + 0.06, 2 * w + 0.06, 0.64), tone=0.3)
    k.box("trim", (mid, 0, z0 + 0.67), (length + 0.10, 2 * w + 0.10, 0.07), tone=0.5)
    for x in (a, f):
        for y in (-w, w):
            k.box("trim", (x, y, z0 + h / 2), (0.12, 0.12, h), tone=0.5)
    # Barrel roof with an eave.
    u = np.linspace(-1, 1, 21)
    for dz, mat, grow in ((0.0, "roof", 0.0), (-0.07, "trim", 0.02)):
        pts = np.stack([np.stack([np.full(21, x), u * (w + 0.24 + grow), z0 + h + 0.46 * (1 - u * u) + dz], -1)
                        for x in (a - 0.35 - grow, f + 0.35 + grow)], 0)
        k.grid(mat, pts, tone=0.5)
    for x in (a, f):
        pts = np.stack([np.stack([np.full(21, x), u * w, z0 + h + (0.44 * (1 - u * u) if q else 0 * u)], -1) for q in (0, 1)], 0)
        k.grid("cabin", pts, tone=0.4)
    for x in np.linspace(a - 0.3, f + 0.3, 5):
        k.tube("trim", np.stack([np.full(21, x), u * (w + 0.26), z0 + h + 0.47 * (1 - u * u) + 0.02], -1), 0.035, 6, tone=0.3)
    # Windows with frames and glazing bars.
    for side in (-1, 1):
        for x in np.linspace(a + 0.55, f - 0.55, 4):
            y = side * (w + 0.015)
            k.box("pane", (x, y, z0 + 1.30), (0.58, 0.03, 0.80))
            for dx in (-0.32, 0.0, 0.32):
                k.box("trim", (x + dx, y, z0 + 1.30), (0.06 if dx else 0.035, 0.08, 0.90), tone=0.4)
            for dz in (-0.43, 0.06, 0.43):
                k.box("trim", (x, y, z0 + 1.30 + dz), (0.66, 0.08, 0.06 if abs(dz) > 0.1 else 0.035), tone=0.4)
    k.box("roof", (a - 0.02, 0.35, z0 + 0.9), (0.06, 0.72, 1.7), tone=0.4)
    k.box("pane", (a - 0.05, 0.35, z0 + 1.38), (0.05, 0.42, 0.45))
    k.box("pane", (a - 0.02, -0.52, z0 + 1.30), (0.05, 0.5, 0.7))
    k.box("pane", (f + 0.02, 0, z0 + 1.30), (0.05, 1.5, 0.75))
    k.tube("iron", [(f - 0.7, 0.45, z0 + h + 0.2), (f - 0.7, 0.45, z0 + h + 1.0)], 0.09, 10)
    k.lathe("iron", [(0, 0.17), (0.14, 0.03)], at(f - 0.7, 0.45, z0 + h + 1.02, ry=-PI / 2), 10)


def sack(k, x, y, z, size, lean=0.0, turn=0.0, tag=None):
    """A full mail sack, tied at the neck with a flared mouth."""
    prof = [(0, 0), (0.0, 0.30), (0.10, 0.46), (0.32, 0.52), (0.58, 0.46), (0.80, 0.27), (0.90, 0.12), (0.95, 0.11), (1.10, 0.24), (1.14, 0.20), (1.06, 0.0)]
    t = np.linspace(0, 1, 30)
    p = np.array(prof)
    src = np.linspace(0, 1, len(p))
    q = np.stack([np.interp(t, src, p[:, 0]), np.interp(t, src, p[:, 1])], -1)
    a = np.linspace(0, TAU, 28, endpoint=False)
    Q, A = np.meshgrid(np.arange(30), a, indexing="ij")
    r = q[Q, 1] * (1 + 0.07 * np.sin(A * 3 + turn) + 0.05 * np.sin(A * 7 + Q * 0.3))
    pts = np.stack([r * np.cos(A), r * np.sin(A) * 0.86, q[Q, 0] + 0 * A], -1)
    m = at(x, y, z, rx=lean, rz=turn, s=size)
    k.grid("sack", pts, m, close_v=True)
    k.lathe(tag or "rope", [(-0.035, 0.13), (0.0, 0.155), (0.035, 0.13)], m @ at(z=0.925, ry=-PI / 2), 12)


def build_cargo(k):
    z = DECK + 0.05
    for i, (x, y, s) in enumerate([(-2.0, -0.75, 1.0), (-2.75, -0.62, 0.92), (-1.7, 0.75, 1.0), (-2.5, 0.72, 1.1),
                                   (-3.2, 0.85, 0.9), (-2.25, -0.05, 0.95), (3.7, 0.30, 0.9), (3.6, -0.42, 0.85)]):
        sack(k, x, y, z, s, 0.10 * (-1) ** i, i * 1.3, ("red", "rope", "blue")[i % 3])
    sack(k, -2.25, 0.35, z + 0.75, 0.85, 0.35, 0.6, "red")
    k.box("deck", (-4.9, 0.62, z + 0.32), (0.75, 0.75, 0.62), at(rz=0), 0.8)
    k.box("trim", (-4.9, 0.62, z + 0.32), (0.79, 0.12, 0.66), tone=0.5)
    # Sacks slung outside the rail.
    for side, xs in ((-1, (-4.55, -3.75, -0.1, 0.75)), (1, (-4.0, 0.4))):
        for i, x in enumerate(xs):
            s = (x - STERN) / (BOW - STERN)
            b, r, _ = gondola_line(np.array([s]))
            sack(k, x, side * (b[0] + 0.36), r[0] - 0.50, 0.86, -0.12 * side, i * 2.1, ("blue", "red")[i % 2])
            for d in (-0.12, 0.12):
                k.tube("rope", [(x + d, side * (b[0] + 0.02), r[0] + 0.84), (x, side * (b[0] + 0.33), r[0] + 0.30)], 0.022, 5)


def build_engines(k):
    for side in (-1, 1):
        x, y, z = -3.1, side * 3.75, DECK + 0.1
        for dx, zz in ((0.55, DECK + 0.25), (-0.45, DECK + 0.25), (0.05, KEEL + 0.65)):
            k.tube("trim", [(x + 0.35 + dx * 1.7, side * 1.25, zz), (x + 0.3 + dx * 0.5, y, z)], 0.07, 8, tone=0.6)
        k.tube("rope", [(x + 0.3, y, z + 0.3), (x + 0.9, side * 1.3, DECK + 1.1)], 0.025, 5)
        m = at(x, y, z)
        k.lathe("red", [(1.30, 0.0), (1.27, 0.12), (1.1, 0.27), (0.8, 0.38), (0.35, 0.44)], m, 28)
        k.lathe("brass", [(0.35, 0.46), (0.22, 0.46)], m, 28)
        k.lathe("cabin", [(0.22, 0.44), (-0.2, 0.42), (-0.62, 0.33), (-0.8, 0.22)], m, 28)
        k.lathe("brass", [(-0.78, 0.25), (-0.95, 0.22), (-1.15, 0.12), (-1.22, 0.0)], m, 20)
        for j in range(3):  # exhaust stubs
            k.tube("iron", [(x + 0.5 - j * 0.28, y, z + 0.38), (x + 0.38 - j * 0.28, y, z + 0.66)], 0.05, 6)
        rad = np.linspace(0.12, 1.55, 18)
        for b in range(3):
            turn = b * TAU / 3 + (0.5 if side < 0 else 1.2)
            w = 0.17 * np.sin(np.clip(rad / 1.62, 0, 1) * PI) ** 0.5 + 0.03
            pitch = 1.15 - 0.55 * rad / 1.55
            pts = np.stack([np.stack([-0.98 + e * w * np.sin(pitch), e * w * np.cos(pitch), rad], -1) for e in (-1, -0.3, 0.4, 1)], 0)
            k.grid("hull", pts[:, :15], m @ at(rx=turn), tone=0.75)
            k.grid("red", pts[:, 14:], m @ at(rx=turn), tone=0.6)
        a = np.linspace(0, TAU, 49)
        disc = np.stack([np.stack([np.full(49, -0.98), r * np.cos(a), r * np.sin(a)], -1) for r in (0.2, 1.57)], 0)
        k.grid("spin", disc, m)


def build_rigging(k):
    def on_cloth(x, a):
        r = cloth_radius(np.array([x]), np.array([a]))[0]
        return (x, r * math.sin(a), r * math.cos(a))
    for side in (-1, 1):
        low = [(-5.2, -7.6, -4.7), (-3.2, -4.7, -1.6), (-0.9, -4.7, 1.7), (1.3, -1.6, 4.9), (3.2, 1.7, 7.9), (4.9, 4.9, 7.9)]
        for x, *ups in low:
            s = np.array([(x - STERN) / (BOW - STERN)])
            b, r, _ = gondola_line(s)
            foot = np.array([x, side * b[0], r[0] + 0.05])
            for u in ups:
                head = np.array(on_cloth(u, side * (PI - 0.98)))
                c = np.linspace(0, 1, 9)[:, None]
                line = foot + (head - foot) * c
                line[:, 2] -= 0.07 * np.sin(c[:, 0] * PI)
                k.tube("rope", line, 0.034, 6, tone=0.4)
                k.ball("trim", head, 0.10, n=6)
        # A catenary line along the envelope gathers the ropes.
        xs = np.linspace(-7.6, 7.9, 90)
        aa = np.full_like(xs, side * (PI - 0.98))
        sw = 0.10 * np.abs(np.sin((xs + 7.6) / 3.1 * PI))
        aa += side * sw
        r = cloth_radius(xs, aa) + 0.03
        k.tube("rope", np.stack([xs, r * np.sin(aa), r * np.cos(aa)], -1), 0.045, 6, tone=0.3)
    # Bow line, hanging from the nose.
    c = np.linspace(0, 1, 24)
    k.tube("rope", np.stack([NOSE + 0.75 + (BOW + 0.1 - NOSE - 0.75) * c, 0 * c, -5.75 * c - 2.0 * np.sin(c * PI) * (1 - 0.35 * c)], -1), 0.032, 6, tone=0.4)


def build_pilot(k):
    """The postmaster at the wheel, scarf in the wind."""
    x, y, z = -4.35, -0.15, DECK + 0.55
    k.box("deck", (x + 0.1, y, z - 0.27), (1.5, 1.5, 0.52), tone=0.4)
    k.lathe("coat", [(0.0, 0.0), (0.0, 0.25), (0.45, 0.24), (0.85, 0.22), (1.15, 0.25), (1.38, 0.17), (1.46, 0.08)], at(x, y, z, ry=-PI / 2), 16)
    k.ball("skin", (x + 0.03, y, z + 1.60), 0.145, n=10)
    k.lathe("trim", [(0.0, 0.165), (0.05, 0.19), (0.13, 0.18), (0.17, 0.0)], at(x + 0.01, y, z + 1.66, ry=-PI / 2 + 0.1), 14)
    for s in (-1, 1):
        k.tube("coat", [(x, y + s * 0.24, z + 1.28), (x + 0.22, y + s * 0.30, z + 1.05), (x + 0.5, y + s * 0.18, z + 1.15)], [0.085, 0.075, 0.06], 8)
    k.lathe("red", [(-0.07, 0.13), (0.0, 0.17), (0.07, 0.12)], at(x, y, z + 1.43, ry=-PI / 2), 12)
    c = np.linspace(0, 1, 18)
    for dz, l in ((0.0, 1.35), (-0.05, 1.0)):
        p = [np.stack([x - 0.1 - l * c, y + 0.10 * np.sin(c * 7 + dz * 30) * c, z + 1.43 + dz + 0.16 * np.sin(c * 5.5) * c + e * 0.10], -1) for e in (-1, 1)]
        k.grid("red", np.stack(p, 0), tone=0.6)
    a = np.linspace(0, TAU, 25)
    wx = x + 0.62
    k.tube("trim", np.stack([np.full(25, wx), y + 0.42 * np.cos(a), z + 1.05 + 0.42 * np.sin(a)], -1), 0.035, 6)
    for i in range(3):
        b = i * PI / 3
        d = np.array([0, math.cos(b), math.sin(b)]) * 0.52
        ctr = np.array([wx, y, z + 1.05])
        k.tube("trim", [ctr - d, ctr + d], 0.022, 6)
    k.box("trim", (wx + 0.12, y, z + 0.5), (0.18, 0.22, 1.0))


def build_pennant(k):
    """Swallow-tailed pennant on a staff above the top fin."""
    x0, z0 = -12.15, 5.1
    k.tube("trim", [(x0, 0, z0 - 0.6), (x0 - 0.18, 0, z0 + 1.55)], 0.05, 8)
    k.ball("brass", (x0 - 0.18, 0, z0 + 1.6), 0.09, n=8)
    s = np.linspace(0, 1, 40)
    w = np.linspace(-1, 1, 11)
    S, W = np.meshgrid(s, w, indexing="ij")
    reach = 3.3 - 0.95 * (1 - np.abs(W))
    x = x0 - 0.16 - S * reach
    wave = 0.30 * S ** 0.8 * np.sin(S * 8.0 + 0.5 * W)
    z = z0 + 1.15 + W * 0.40 * (1 - 0.35 * S) + 0.14 * np.sin(S * 6) * S - 0.25 * S ** 2
    k.grid("red", np.stack([x, wave, z], -1), tone=0.5)


def build_ship(scene, mood):
    root = bpy.data.objects.new("airship", None)
    scene.collection.objects.link(root)
    k = Kit(7)
    build_envelope(k, mood.get("torn", False))
    build_fins(k)
    build_gondola(k)
    build_pennant(k)
    k.build(scene, "ship", ship_materials(mood), root)
    x, y, z, heading, pitch, roll = mood["ship"]
    root.matrix_world = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(90 - heading), 4, "Z")
                         @ Matrix.Rotation(math.radians(-pitch), 4, "Y") @ Matrix.Rotation(math.radians(roll), 4, "X"))
    for where, power, size in mood["lamp_lights"]:
        point_lamp(scene, where, power, hexc("ffb35a"), size, root)
    if "ship_key" in mood:  # a light for the ship alone, as on a film set
        only = bpy.data.collections.new("ship only")
        for ob in root.children:
            only.objects.link(ob)
        sun_lamp(scene, *mood["ship_key"]).light_linking.receiver_collection = only
    return root


# ---------------------------------------------------------------- mountains

def erode(x, y, gx, gy, size, strength, seed, octaves=5):
    """Gullies and ribs that run down the slope (gx, gy), in -1..1 times strength."""
    rng = np.random.default_rng(seed)
    table = rng.random((64, 64, 2)).astype(f32) * 0.5
    out = np.zeros_like(x)
    amp, f = 0.5, 1 / size
    dx, dy = gy.copy(), -gx.copy()
    for _ in range(octaves):
        px, py = x * f, y * f
        ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
        fx, fy = px - ix, py - iy
        val = sx = sy = wt = 0
        for i in range(-2, 2):
            for j in range(-2, 2):
                h = table[(ix - i) % 64, (iy - j) % 64]
                qx, qy = fx + i - h[..., 0], fy + j - h[..., 1]
                w = np.exp(-2 * (qx * qx + qy * qy))
                ph = (qx * dx + qy * dy) * TAU
                wt = wt + w
                val = val + np.cos(ph) * w
                s = -np.sin(ph) * w
                sx, sy = sx + s * dx, sy + s * dy
        val, sx, sy = val / wt, sx / wt, sy / wt
        out += amp * val
        dx, dy = dx + sy * amp * 1.0, dy - sx * amp * 1.0
        amp *= 0.5
        f *= 2
    return out * strength


def smax(a, b, k):
    """Smooth maximum with blend width k."""
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0, 1)
    return b + (a - b) * h + k * h * (1 - h)


def horn(x, y, cx, cy, height, radius, arms, turn, sharp=1.0):
    """One steep summit whose unequal ridges run out from it."""
    dx, dy = x - cx, y - cy
    r = np.hypot(dx, dy) / radius
    a = np.arctan2(dy, dx)
    wide = 0
    for i in range(arms):
        d = (a - turn - TAU * (i + 0.28 * math.sin(i * 2.4 + turn * 5)) / arms + PI) % TAU - PI
        d = np.sqrt(d * d + 0.05)
        wide = np.maximum(wide, (0.75 + 0.25 * math.cos(i * 1.9 + turn * 3)) * np.exp(-d * 1.9))
    r = r * (1.32 - 0.62 * wide * smooth(0, 0.25, r))
    r = np.sqrt(r * r + 0.0016)
    return height * (1.04 - r ** sharp)


def relief(h, x, y, size, amount, seed, octaves=5):
    soft = h
    for _ in range(10):
        q = np.pad(soft, 1, mode="edge")
        soft = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4
    gx, gy = np.gradient(soft, x[:, 0], y[0, :])
    g = np.sqrt(gx * gx + gy * gy) + 1e-6
    k = np.minimum(g, 1.6) / g * 0.95
    return h + erode(x, y, gx * k, gy * k, size, 1.0, seed, octaves) * amount * smooth(0.1, 0.9, g)


def rock_material(mood, name, scale):
    """Snow on everything flat enough to hold it, banded rock on the rest."""
    m, n = material(name)
    p = n.pos()
    nz = n.sep(n.normal())[2]
    x, y, z = n.sep(p)
    rough = n.noise(p, 0.22 / scale, 6, 0.6)
    fine = n.noise(p, 1.1 / scale, 5, 0.6)
    hold = n.add(nz, n.mul(n.sub(rough, 0.5), 0.55))
    lo, hi = mood["snow_line"]
    hold = n.add(hold, n.step(z, lo, hi, -0.25, 0.10))
    snow = n.step(hold, 0.56, 0.66)
    band = n.noise(n.comb(n.mul(x, 0.15), n.mul(y, 0.15), n.mul(z, 1.0)), 0.55 / scale, 5, 0.65, 0.3)
    rock = n.mix(n.step(band, 0.35, 0.65), mood["rock"][0], mood["rock"][1])
    rock = n.mix(n.mul(n.step(fine, 0.45, 0.7), 0.35), rock, hexc("2c2a33"))
    col = n.mix(snow, rock, mood["snow"])
    b = bump(n, n.mix(snow, n.add(n.mul(fine, 1.0), n.mul(band, 0.8)), n.mul(rough, 0.35)), 0.7, 0.9 * scale)
    sh = principled(n, col, n.mix(snow, (0.85,) * 3, (0.6,) * 3), b, Specular_IOR_Level=0.3)
    fill = n.new("ShaderNodeEmission")
    n.put(fill.inputs[0], mood["snow_fill"])
    n.put(fill.inputs[1], snow)
    add = n.new("ShaderNodeAddShader")
    n.t.links.new(sh, add.inputs[0])
    n.t.links.new(fill.outputs[0], add.inputs[1])
    finish_surface(n, add.outputs[0], mood)
    return m


def land_object(scene, name, x, y, h, mat, place, cut):
    k = Kit()
    keep = np.maximum.reduce([h[:-1, :-1], h[1:, :-1], h[:-1, 1:], h[1:, 1:]]) > cut
    k.grid(name, np.stack([x, y, h], -1), keep=keep, tone=0.5)
    ob = k.build(scene, name, {name: mat}, angle=180)[0]
    ob.matrix_world = place
    return ob


def far_peak_shapes():
    """Three summit groups on a unit-free 1000 m square, as (x, y, height) grids."""
    u = np.linspace(-500, 500, 520)
    x, y = np.meshgrid(u, u, indexing="ij")
    wob = value_tile(128, 21)
    wx = x + 60 * (sample(wob, x * 0.03 + 9, y * 0.03) - 0.5)
    wy = y + 60 * (sample(wob, x * 0.03 + 60, y * 0.03 + 40) - 0.5)
    shapes = []
    for i, tops in enumerate([
        [(0, 0, 400, 400, 4, 0.5), (150, -50, 270, 330, 3, 1.1), (-170, 60, 190, 320, 4, 2.0), (70, 120, 290, 330, 3, 2.9)],
        [(-20, 10, 500, 400, 4, 1.3), (125, 50, 350, 360, 3, 0.2), (-150, -40, 210, 330, 3, 2.4)],
        [(0, 0, 320, 430, 4, 0.8), (200, 30, 260, 330, 3, 0.1), (-220, -30, 230, 340, 4, 1.7), (-90, 90, 280, 360, 3, 0.5)],
    ]):
        h = None
        for cx, cy, top, rad, arms, turn in tops:
            q = horn(wx, wy, cx, cy, top, rad, arms, turn)
            h = q if h is None else smax(h, q, 10)
        h = relief(h, x, y, 210, 60, 41 + i, 2)
        shapes.append((x, y, relief(h, x, y, 84, 20, 31 + i, 4)))
    return shapes


def build_far_peaks(scene, mood):
    mat = rock_material(mood, "far rock", 9.0)
    shapes = far_peak_shapes()
    for i, (kind, x, y, top, size, turn) in enumerate(mood["peaks"]):
        sx, sy, h = shapes[kind]
        s = size
        lift = top - h.max() * s
        place = Matrix.Translation((x, y, lift)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(s, 4)
        land_object(scene, f"peak{i}", sx, sy, h, mat, place, (mood["sea"] - 40 - lift) / s)


# ---------------------------------------------------------------- the town
# Local frame: mast foot at the origin, x right, y away from the camera, z up.

HOUSES = [  # x, y, turn, width, length, wall, roof, plaster
    (10.5, 4.5, 0.35, 5.0, 6.4, 3.6, "red", 0),
    (18.5, -2.5, -0.25, 4.6, 6.0, 3.3, "teal", 1),
    (20.0, 9.5, 0.15, 5.4, 7.0, 4.4, "blue", 2),
    (28.5, 1.5, 0.5, 4.6, 5.8, 3.4, "red", 1),
    (30.5, 12.0, -0.3, 5.2, 6.4, 3.8, "ochre", 0),
    (38.5, 3.5, 0.2, 4.8, 6.2, 3.4, "blue", 2),
    (41.0, 14.5, 0.55, 4.6, 5.6, 3.4, "teal", 0),
    (11.0, 15.0, -0.1, 4.4, 5.6, 3.3, "ochre", 1),
]
TOWER = (25.5, 17.5)


def town_ground():
    """Height grid for the town peak, finer towards the houses."""
    t = np.linspace(-1, 1, 720)
    w = 46 * t + 190 * np.sign(t) * np.abs(t) ** 4
    x, y = np.meshgrid(w + 18, w + 6, indexing="ij")
    wob = value_tile(128, 77)
    wx = x + 7 * (sample(wob, x * 0.22, y * 0.22) - 0.5)
    wy = y + 7 * (sample(wob, x * 0.22 + 50, y * 0.22 + 20) - 0.5)
    # A shoulder that climbs to the right, with cliffs in front and to the left.
    shelf = 0.2 + 7.5 * smooth(2, 46, x) + 6.5 * smooth(-2, 22, y) * smooth(4, 20, x)
    q = (np.abs((wx - 20) / 31) ** 3.2 + np.abs((wy - 3.5) / 15.5) ** 2.6) ** (1 / 2.8)
    mesa = shelf - 46 * np.clip(q - 0.86, 0, None) ** 0.92 * 1.5
    h = smax(mesa, horn(wx, wy, 52, 46, 66, 84, 4, 0.9), 5)
    h = smax(h, horn(wx, wy, 96, 30, 40, 76, 3, 2.1), 5)
    h = smax(h, horn(wx, wy, 14, 52, 14, 52, 4, 0.3), 4)
    h -= 42 * smooth(-14, -62, wx)  # the open side falls away into the clouds
    flat = smooth(1.02, 0.84, q)
    rough = relief(h, x, y, 21, 7.5, 9, 6)
    h = h * flat + rough * (1 - flat)
    for hx, hy, *_ in HOUSES + [TOWER, (0, 0)]:
        z = h[np.unravel_index(np.argmin((x - hx) ** 2 + (y - hy) ** 2), h.shape)]
        d = np.hypot(x - hx, y - hy)
        h = h + (z - h) * smooth(8.5, 3.6, d)
    h += 0.35 * (sample(wob, x * 0.9, y * 0.9) - 0.5)
    h -= h[np.unravel_index(np.argmin(x * x + y * y), h.shape)]
    return x, y, h


def ground_at(ground, px, py):
    x, y, h = ground
    return float(h[np.argmin(np.abs(x[:, 0] - px)), np.argmin(np.abs(y[0] - py))])


def town_materials(mood):
    def paint(name, colour, rough=0.75, vary=0.1):
        m, n = material(name)
        t = n.attr("tone", "Fac")
        col = n.mix(t, tuple(c * (1 - vary) for c in colour), tuple(min(1, c * (1 + vary)) for c in colour))
        finish_surface(n, principled(n, col, rough, Specular_IOR_Level=0.25), mood)
        return m
    pane, n = material("town windows")
    e = n.new("ShaderNodeEmission")
    n.put(e.inputs[0], mood["town_window"])
    finish_surface(n, e.outputs[0], mood)
    snow, n = material("roof snow")
    sh = principled(n, mood["snow"], 0.6, bump(n, n.noise(n.pos(), 1.2, 3, 0.5), 0.3, 0.3))
    fill = n.new("ShaderNodeEmission")
    n.put(fill.inputs[0], mood["snow_fill"])
    add = n.new("ShaderNodeAddShader")
    n.t.links.new(sh, add.inputs[0])
    n.t.links.new(fill.outputs[0], add.inputs[1])
    finish_surface(n, add.outputs[0], mood)
    return {
        "pane": pane, "snow": snow,
        "plaster0": paint("plaster warm", hexc("f0e2c4")), "plaster1": paint("plaster rose", hexc("e6c3a8")),
        "plaster2": paint("plaster pale", hexc("dfe3df")),
        "timber": paint("timber", hexc("70472b"), 0.8, 0.25), "beam": paint("beams", hexc("9a6638"), 0.8, 0.25),
        "stone": paint("stone", hexc("8d8a92"), 0.9, 0.2),
        "red": paint("roof red", hexc("9c3b2c"), 0.7, 0.2), "teal": paint("roof teal", hexc("2d5f60"), 0.7, 0.2),
        "blue": paint("roof blue", hexc("34557f"), 0.7, 0.2), "ochre": paint("roof ochre", hexc("a8763a"), 0.7, 0.2),
        "iron": paint("town iron", hexc("3c3c44"), 0.6), "rope": paint("town rope", hexc("6e5a40"), 0.9),
        "pine": paint("pine", hexc("2f4f45"), 0.9, 0.25), "coat": paint("town coats", hexc("35507a"), 0.9, 0.2),
        "skin": paint("town skin", hexc("c98d68")), "sack": paint("town sacks", hexc("cdb588"), 0.95),
        "cream": paint("cream cloth", hexc("f2e8cf"), 0.9),
        "trim": paint("town trim", hexc("57351f"), 0.7, 0.2),
    }


def house(k, x, y, z, turn, w, l, wall, roof, plaster):
    """Steep alpine house; the gable looks along local -y."""
    m = at(x, y, z, rz=turn)
    pitch = 1.25
    rise = w / 2 * pitch
    k.box("stone", (0, 0, -1.0), (w + 0.3, l + 0.3, 2.9), m)
    k.box(f"plaster{plaster}", (0, 0, 0.4 + wall / 2), (w, l, wall), m)
    top = 0.4 + wall
    for s in (-1, 1):
        k.add(f"plaster{plaster}", [(-w / 2, s * l / 2, top), (w / 2, s * l / 2, top), (0, s * l / 2, top + rise)], [(0, 1, 2)], m, 0.5)
    # Timber frame.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("timber", (sx * w / 2, sy * l / 2, 0.4 + wall / 2), (0.26, 0.26, wall), m)
        k.box("timber", (sx * w / 2, 0, top), (0.24, l + 0.1, 0.24), m)
        k.box("timber", (sx * w / 2, 0, 0.5), (0.2, l + 0.1, 0.2), m)
    for sy in (-1, 1):
        k.box("timber", (0, sy * l / 2, top), (w + 0.1, 0.24, 0.24), m)
        k.box("timber", (0, sy * l / 2, top + rise * 0.5), (w * 0.5, 0.2, 0.18), m)
        k.box("timber", (0, sy * l / 2, top + rise * 0.5), (0.18, 0.2, rise), m)
    # Roof slabs, with snow lying thick on them and the painted edge showing.
    over, eave = 0.75, 0.75
    for s in (-1, 1):
        for mat, t0, t1, a, b, edge in ((roof, 0.0, 0.20, -0.02, 1 + eave / (w / 2), over),
                                        ("snow", 0.20, 0.55, -0.02, 0.86 + eave / (w / 2) * 0.55, over - 0.14)):
            nrm = np.array([s * pitch, 0, 1]) / math.hypot(pitch, 1)
            u = np.linspace(a, b, 14)
            v = np.linspace(-l / 2 - edge, l / 2 + edge, 15)
            U, V = np.meshgrid(u, v, indexing="ij")
            soft = np.ones_like(U)
            if mat == "snow":
                lim = b - 0.10 * np.sin(V * 2.3 + x) ** 2 - 0.06 * np.sin(V * 5.1 + y)
                U = np.minimum(U, lim)
                soft = np.sqrt(np.clip((lim - U) / 0.16, 0.0, 1)) * np.sqrt(np.clip((l / 2 + edge - np.abs(V)) / 0.35, 0.05, 1))
            base = np.stack([s * U * w / 2, V, top + rise * (1 - U)], -1)
            topf = base + nrm * (t0 + (t1 - t0) * soft)[..., None]
            k.grid(mat, topf, m)
            lowf = base + nrm * t0
            for e in (0, -1):
                k.grid(mat, np.stack([lowf[:, e], topf[:, e]], 0), m)
            k.grid(mat, np.stack([lowf[-1], topf[-1]], 0), m)
            if mat != "snow":
                k.grid("timber", base - nrm * 0.05, m)
    # Windows, shutters, door, balcony.
    def window(px, py, pz, face, ww=0.8, hh=1.05):
        f = m @ at(px, py, pz, rz=face)
        k.box("pane", (0, -0.03, 0), (ww, 0.06, hh), f)
        k.box("timber", (0, -0.06, 0), (0.07, 0.1, hh), f)
        k.box("timber", (0, -0.06, 0.1), (ww, 0.1, 0.07), f)
        k.box("cream", (0, -0.08, hh / 2 + 0.07), (ww + 0.25, 0.14, 0.13), f)
        k.box("cream", (0, -0.1, -hh / 2 - 0.07), (ww + 0.3, 0.22, 0.13), f)
        k.box("snow", (0, -0.13, -hh / 2 + 0.03), (ww + 0.2, 0.2, 0.1), f)
        for s in (-1, 1):
            k.box(roof, (s * (ww / 2 + 0.22), -0.07, 0), (0.36, 0.07, hh + 0.08), f)
    window(-w * 0.25, -l / 2, 0.4 + wall * 0.60, 0)
    window(w * 0.25, -l / 2, 0.4 + wall * 0.60, 0)
    window(0, -l / 2, top + rise * 0.28, 0, 0.7, 0.9)
    for yy in np.linspace(-l * 0.3, l * 0.3, 3):
        window(-w / 2, yy, 0.4 + wall * 0.6, -PI / 2)
        window(w / 2, yy, 0.4 + wall * 0.6, PI / 2)
    # Chimney.
    cx, cy = w * 0.22, l * 0.18
    k.box("stone", (cx, cy, top + rise * 0.95), (0.75, 0.75, 2.4), m)
    k.box("snow", (cx, cy, top + rise * 0.95 + 1.3), (0.85, 0.85, 0.25), m, taper=0.7)


def church(k, x, y, z):
    """Post tower with a tall spire and a band of airmail bars."""
    m = at(x, y, z, rz=0.3)
    k.box("stone", (0, 0, 0), (4.4, 4.4, 4), m)
    k.box("plaster0", (0, 0, 6.5), (3.7, 3.7, 10), m, 0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("timber", (sx * 1.85, sy * 1.85, 6.5), (0.3, 0.3, 10), m)
    for zz in (4.0, 7.2, 11.4):
        k.box("timber", (0, 0, zz), (3.95, 3.95, 0.28), m)
    for face in range(4):
        f = m @ at(rz=face * PI / 2)
        for i in range(8):
            u = -1.55 + i * 0.443
            k.add(("red", "blue")[i % 2], [(u, -1.9, 7.4), (u + 0.26, -1.9, 7.4), (u + 0.46, -1.9, 8.1), (u + 0.20, -1.9, 8.1)], [(0, 1, 2, 3)], f, 0.5)
        k.box("pane", (0, -1.88, 9.8), (1.1, 0.06, 1.9), f)
        k.box("timber", (0, -1.92, 9.8), (0.1, 0.1, 1.9), f)
        k.box("timber", (0, -1.92, 9.9), (1.1, 0.1, 0.1), f)
        k.box("pane", (0, -1.88, 5.6), (0.8, 0.06, 1.3), f)
    for mat, r0, r1, z0, z1 in (("blue", 2.9, 0.06, 11.4, 20.0), ("snow", 2.1, 0.09, 13.9, 20.1)):
        a = np.linspace(0, TAU, 4, endpoint=False) + PI / 4
        t = np.linspace(0, 1, 8)
        r = (r0 + (r1 - r0) * t ** 0.8) * 1.12
        pts = np.stack([np.stack([r[i] * np.cos(a), r[i] * np.sin(a), np.full(4, z0 + (z1 - z0) * t[i])], -1) for i in range(8)], 0)
        k.grid(mat, pts, m, close_v=True, tone=0.5)
    k.tube("iron", [(0, 0, 19.8), (0, 0, 21.6)], 0.06, 6, m)


def figure(k, x, y, z, turn=0.0, s=1.0, wave=False):
    m = at(x, y, z, rz=turn, s=s)
    k.lathe("coat", [(0, 0), (0, 0.27), (0.5, 0.25), (0.9, 0.2), (1.2, 0.24), (1.4, 0.16), (1.46, 0.06)], m @ at(ry=-PI / 2), 12)
    k.ball("skin", (0, 0, 1.6), 0.15, m, n=8)
    k.lathe("red", [(0, 0.17), (0.1, 0.18), (0.18, 0.0)], m @ at(z=1.66, ry=-PI / 2), 10)
    k.lathe("red", [(-0.06, 0.12), (0, 0.17), (0.06, 0.12)], m @ at(z=1.42, ry=-PI / 2), 10)
    for sg in (-1, 1):
        up = wave and sg > 0
        k.tube("coat", [(0, sg * 0.22, 1.3), (-0.05, sg * 0.42, 1.55 if up else 0.95), (-0.05, sg * 0.5, 2.0 if up else 0.7)], 0.08, 6, m)


MAST_TOP = 19.0
DOCK = 13.6


def mast(k, z0):
    """Timber lattice mast with a landing stage, stairs, a mooring cup and flags."""
    half = lambda z: 2.7 - 1.95 * (z / MAST_TOP) ** 0.8
    levels = [0, 3.4, 6.5, 9.3, 11.6, DOCK, 15.6, 17.4, MAST_TOP]
    corner = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for cx, cy in corner:
        k.tube("beam", [(cx * half(z), cy * half(z), z - 1.2 * (z == 0)) for z in levels], 0.17, 8)
    for a, b in zip(levels[:-1], levels[1:]):
        for i in range(4):
            p, q = np.array(corner[i]), np.array(corner[(i + 1) % 4])
            k.tube("beam", [(*(p * half(a)), a), (*(q * half(b)), b)], 0.08, 6)
            k.tube("beam", [(*(q * half(a)), a), (*(p * half(b)), b)], 0.08, 6)
            k.tube("timber", [(*(p * half(b)), b), (*(q * half(b)), b)], 0.11, 6)
    # Landing stage with a gangway pointing at the ship.
    k.box("beam", (-0.6, -0.2, DOCK + 0.1), (6.6, 5.6, 0.24), tone=0.8)
    k.box("snow", (1.6, 1.5, DOCK + 0.26), (2.0, 2.0, 0.16), taper=0.8)
    for px in np.linspace(-3.8, 2.6, 9):
        for py in (-2.9, 2.5):
            k.tube("timber", [(px, py, DOCK), (px, py, DOCK + 1.25)], 0.05, 6)
    for py in np.linspace(-2.9, 2.5, 7):
        k.tube("timber", [(2.6, py, DOCK), (2.6, py, DOCK + 1.25)], 0.05, 6)
    for h in (0.7, 1.25):
        k.tube("timber", [(-3.8, -2.9, DOCK + h), (2.6, -2.9, DOCK + h), (2.6, 2.5, DOCK + h), (-3.8, 2.5, DOCK + h)], 0.055, 6)
    for py in (-2.4, 2.0):
        for px in (-3.4, 2.2):
            k.tube("beam", [(px, py, DOCK), (np.sign(px) * half(9.8), np.sign(py) * half(9.8), 9.8)], 0.09, 6)
    k.box("beam", (-5.6, -0.2, DOCK + 0.1), (3.8, 1.5, 0.16), tone=0.6)
    for py in (-0.95, 0.55):
        k.tube("rope", [(-3.8, py, DOCK + 1.2), (-5.6, py, DOCK + 0.95), (-7.4, py, DOCK + 1.1)], 0.04, 5)
        k.tube("timber", [(-7.4, py, DOCK), (-7.4, py, DOCK + 1.15)], 0.06, 6)
    # Mooring cup, lantern, staff with a long pennant.
    k.lathe("iron", [(0, 0.55), (0.35, 0.75), (0.9, 0.42), (1.0, 0.2)], at(0, 0, MAST_TOP - 0.1, ry=-PI / 2), 20)
    k.box("timber", (0, 0, MAST_TOP), (1.9, 1.9, 0.25))
    k.tube("iron", [(0, 0, MAST_TOP), (0, 0, MAST_TOP + 5.2)], 0.07, 8)
    k.ball("pane", (0, 0, MAST_TOP + 1.45), 0.36, n=10)
    s = np.linspace(0, 1, 40)
    for lift, reach, tall, mat in ((4.5, 6.2, 0.62, "red"), (3.1, 4.2, 0.45, "blue")):
        w = np.linspace(-1, 1, 7)
        S, W = np.meshgrid(s, w, indexing="ij")
        r = reach * (1 - 0.22 * (1 - np.abs(W)))
        px = -0.08 - S * r
        pz = MAST_TOP + lift + W * tall * (1 - 0.6 * S) + 0.3 * np.sin(S * 7 + lift) * S - 0.6 * S ** 2
        py = 0.5 * S * np.sin(S * 8 + lift)
        k.grid(mat, np.stack([px, py, pz], -1), tone=0.6)
    # Stairs folding up inside the frame.
    for i, (a, b) in enumerate(zip(levels[:5], levels[1:6])):
        g = 1 if i % 2 else -1
        for e in (-0.35, 0.35):
            k.tube("timber", [(-g * half(a) * 0.7, e, a), (g * half(b) * 0.7, e, b)], 0.06, 6)
        for t in np.linspace(0.05, 0.95, 9):
            k.box("beam", (-g * half(a) * 0.7 * (1 - t) + g * half(b) * 0.7 * t, 0, a + (b - a) * t), (0.3, 0.75, 0.06))
    figure(k, -2.6, -1.2, DOCK + 0.22, PI, 1.0, True)
    figure(k, -1.2, -2.0, DOCK + 0.22, PI * 0.8)
    for i, (px, py) in enumerate([(1.6, -2.1), (0.9, -2.2), (1.3, -1.6), (2.0, -1.5)]):
        k.ball("sack", (px, py, DOCK + 0.55), (0.42, 0.38, 0.46), n=8)


def pine(k, x, y, z, s):
    for j in range(4):
        r, h = (1.5 - j * 0.33) * s, (0.5 + j * 1.05) * s
        a = np.linspace(0, TAU, 14, endpoint=False)
        wob = 1 + 0.16 * np.sin(a * 5 + j * 2 + x)
        for mat, k1, dz in (("pine", 1.0, 0), ("snow", 0.80, 0.22)):
            ring = np.stack([x + r * k1 * wob * np.cos(a), y + r * k1 * wob * np.sin(a), np.full(14, z + h + dz * s)], -1)
            k.add(mat, np.vstack([ring, [[x, y, z + h + 1.75 * s + dz * 0.5]]]), [(i, (i + 1) % 14, 14) for i in range(14)], tone=0.5)
    k.tube("timber", [(x, y, z - 0.5), (x, y, z + s)], 0.14 * s, 6)


def bunting(k, a, b, sag, count):
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, 30)[:, None]
    p = a + (b - a) * t
    p[:, 2] -= sag * 4 * (t * (1 - t))[:, 0]
    k.tube("rope", p, 0.035, 5)
    for i in range(count):
        u = (i + 0.5) / count
        c = a + (b - a) * u
        c[2] -= sag * 4 * u * (1 - u)
        d = (b - a) / np.linalg.norm(b - a) * 0.36
        k.add(("red", "cream", "blue")[i % 3], [c - d, c + d, c + [0.1, 0.1, -0.95]], [(0, 1, 2)], tone=0.5)


def build_town(scene, mood):
    """The town peak: ground, houses, post tower and mast."""
    x0, y0, z0, turn, size = mood["town"]
    place = Matrix.Translation((x0, y0, z0)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(size, 4)
    ground = town_ground()
    land_object(scene, "town-peak", *ground, rock_material(mood, "town rock", mood.get("town_rock", 1.6)), place, (mood["sea"] - 45 - z0) / size)
    k = Kit(3)
    for hx, hy, t, w, l, wall, roof, pl in HOUSES:
        house(k, hx, hy, ground_at(ground, hx, hy), t, w, l, wall, roof, pl)
    church(k, *TOWER, ground_at(ground, *TOWER) - 0.5)
    mast(k, 0)
    rng = np.random.default_rng(8)
    spots = [(4.5, 9.5), (6.0, 12.0), (15.0, 12.5), (24.5, 5.5), (34.5, 7.5), (35.5, 15.5), (46.0, 8.0), (47.5, 12.5), (24.0, -6.5), (33.5, -4.5),
             (44.0, 2.0), (6.5, -3.5), (16.0, 18.5), (50, 5.5), (13.2, -4.8)]
    for px, py in spots:
        pine(k, px, py, ground_at(ground, px, py), 0.75 + 0.55 * rng.random())
    top = (0.4, 0, MAST_TOP - 0.3)
    bunting(k, top, (TOWER[0] - 1.9, TOWER[1] - 1.9, ground_at(ground, *TOWER) + 11.2), 2.6, 22)
    bunting(k, (2.6, -2.9, DOCK + 1.2), (18.5, -5.4, ground_at(ground, 18.5, -2.5) + 7.3), 1.6, 15)
    for px, py in ((5, 0.5), (14.5, 1.5), (24, -0.5), (33.5, 3.2)):  # lamp posts along the path
        g = ground_at(ground, px, py)
        k.tube("iron", [(px, py, g - 0.3), (px, py, g + 2.7)], 0.07, 6)
        k.ball("pane", (px, py, g + 2.9), 0.24, n=8)
        k.lathe("iron", [(0, 0.32), (0.22, 0.05)], at(px, py, g + 3.1, ry=-PI / 2), 8)
    figure(k, 7.0, 0.2, ground_at(ground, 7.0, 0.2), 0.5)
    figure(k, 22.0, 0.6, ground_at(ground, 22.0, 0.6), 2.5)
    obs = k.build(scene, "town", town_materials(mood))
    for ob in obs:
        ob.matrix_world = place


def build_birds(scene, mood):
    """A loose skein of gulls."""
    x0, y0, z0, count = mood["birds"]
    white, n = material("gull")
    finish_surface(n, principled(n, hexc("f3f1ea"), 0.8), mood)
    grey, n = material("gull wing tip")
    finish_surface(n, principled(n, hexc("4b5166"), 0.8), mood)
    rng = np.random.default_rng(12)
    k = Kit()
    for i in range(count):
        row = (i + 1) // 2
        x = x0 + row * (2.6 if i % 2 else -3.4) + rng.normal(0, 0.7)
        y, z = y0 + row * 2.2 + rng.normal(0, 0.9), z0 - row * (0.9 if i % 2 else 0.35) + rng.normal(0, 0.5)
        m = at(x, y, z, rz=math.radians(40) + rng.normal(0, 0.12), ry=rng.normal(0, 0.15), rx=rng.normal(0, 0.25), s=1.25)
        k.lathe("gull", [(0.42, 0.0), (0.34, 0.07), (0.1, 0.11), (-0.25, 0.07), (-0.5, 0.06), (-0.52, 0.0)], m, 8)
        up = rng.uniform(-0.15, 0.6)
        for s in (-1, 1):
            p = [(0.16, 0), (0.24, 0.55), (0.02, 1.2), (-0.30, 1.75)]
            q = [(-0.14, 0), (-0.06, 0.55), (-0.17, 1.2), (-0.32, 1.75)]
            h = [0.04, 0.05 + up * 0.5, 0.05 + up * 0.55, up * 0.30]
            pts = np.array([[(a[0], s * a[1], e), (b[0], s * b[1], e)] for a, b, e in zip(p, q, h)])
            k.grid("gull", pts[:3], m)
            k.grid("tip", pts[2:], m)
    k.build(scene, "gulls", {"gull": white, "tip": grey})


def extras(scene, mood, args):
    build_far_peaks(scene, mood)
    if mood["town"]:
        build_town(scene, mood)
    if "birds" in mood:
        build_birds(scene, mood)
    if "bolt" in mood:
        build_bolt(scene, mood)
    if not args.no_ship:
        build_ship(scene, mood)


# ---------------------------------------------------------------- the three moods

def hexc(s, k=1.0):
    """sRGB hex to scene linear."""
    v = [int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) * k for c in v)


GRIDS = [((-300, 55, -112), (300, 340, 16), 1.05),
         ((-640, 340, -112), (640, 860, 92), 2.3),
         ((-1900, 860, -130), (1900, 2600, 190), 7.0),
         ((-7000, 2600, -160), (7000, 9000, 120), 24.0)]


def cumulus(x, y, base, width, height, seed):
    """Heap of ellipsoids that narrows upwards, as (centre, radii) rows."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(26):
        t = (i / 25) ** 0.8
        spread = width * (1 - t) ** 0.75 * 0.75
        a, d = rng.random() * TAU, rng.random() ** 0.5
        r = width * (0.42 - 0.20 * t) * (0.75 + 0.5 * rng.random())
        out.append((x + math.cos(a) * d * spread * 1.25, y + math.sin(a) * d * spread,
                    base + height * t * 0.9, r * 1.15, r, r * 0.85))
    return out


# What the settings mean:
#   sun            direction towards the sun; ambient scales the sky as a light source
#   haze_*         colour of far air (towards and away from the sun) and how soon it takes over
#   sea            average height of the cloud sea; swell, banks and billows shape it from large to small
#                  swell, billows: (size, height); banks: (x, y, radius x, radius y, turn, height)
#   calm           distances between which the clouds go from smooth to fully billowed
#   towers         ellipsoids (centre, radii) that rise out of the sea
#   peaks          (shape, x, y, summit height, scale, turn)
#   town           (x, y, height of the mast foot, turn, scale)
#   ship           (x, y, z, heading away from the view direction, nose up, roll), angles in degrees
#   grids          cloud volumes from near to far: (low corner, high corner, voxel size)
MOODS = {
    "morning": dict(
        sun=(0.95, 0.10, 0.205), sun_power=11.0, sun_colour=(1.0, 0.53, 0.19), ambient=0.55,
        haze_sun=hexc("ffcd8e", 1.7), haze_away=hexc("a6bfe6", 1.0), haze_focus=1.9,
        haze_range=(150, 2600), haze_top=420, haze_thin=0.45, haze_max=0.97,
        sky_steps=(0.10, 0.20, 0.55), sky_mid=hexc("93c0e6", 0.95), sky_top=hexc("3f7fc4", 0.75),
        glow=[(2.5, hexc("ff9350", 0.28)), (60, hexc("ffc07a", 0.5))],
        below=hexc("8fa3c8", 0.5),
        sea=-46, swell=[(420, 11), (170, 7)], calm=(95, 240),
        banks=[(-150, 420, 120, 60, 0.3, 16), (230, 300, 90, 50, -0.3, 12),
               (0, 92, 260, 46, 0.0, -19), (-52, 114, 42, 34, 0.0, -17), (-8, 114, 24, 24, 0.0, -9)],
        billows=[(150, 30), (64, 19), (28, 12.5), (12, 6.2), (5.5, 2.8)], soft=1.2, tatter=0.6,
        towers=(cumulus(-340, 760, -75, 120, 88, 1) + cumulus(640, 1500, -80, 190, 110, 2)
                + cumulus(-900, 1700, -80, 260, 170, 3)), tower_rough=1.0,
        thickness=0.6, aniso=0.35, cloud=(0.985, 0.985, 0.985), cloud_fill=hexc("7d93c9", 0.10),
        snow=hexc("f4f6fb", 0.95), snow_fill=hexc("8ea6d8", 0.05), snow_line=(-60, 40),
        rock=(hexc("6f6a78"), hexc("8d7f80")), town_window=hexc("ffbe6a", 2.5),
        peaks=[(1, 1120, 2300, 300, 1.0, 0.4), (0, -900, 2600, 250, 1.0, 1.2), (2, -380, 3900, 330, 1.5, 2.2),
               (0, 1020, 4300, 330, 1.5, 0.1), (2, 300, 5600, 420, 2.0, 0.6)],
        town=(152, 640, -13, -0.25, 1.25),
        ship=(-1.0, 76, -2.3, 52, 2.5, 0), lamps=1.0, lamp_lights=[],
        birds=(-34, 128, -14, 7),
        grids=GRIDS, exposure=-0.25, look="AgX - High Contrast", saturation=1.2,
    ),
    "noon": dict(
        sun=(0.68, 0.17, 0.66), sun_power=10.0, sun_colour=(1.0, 0.93, 0.82), ambient=0.42,
        haze_sun=hexc("dcebf8", 1.25), haze_away=hexc("a8d0f4", 1.15), haze_focus=1.5,
        haze_range=(200, 3200), haze_top=420, haze_thin=0.55, haze_max=0.97,
        sky_steps=(0.08, 0.22, 0.6), sky_mid=hexc("80c0f5", 1.15), sky_top=hexc("2f86dc", 1.1),
        glow=[(8, hexc("ffffff", 0.05))],
        below=hexc("c6d6ee", 0.8),
        sea=-50, swell=[(420, 11), (170, 7)], calm=(0, 1),
        banks=[(-150, 420, 120, 60, 0.3, 16), (22, 88, 30, 15, 0.0, 19), (64, 92, 34, 18, 0.0, 22),
               (112, 98, 40, 22, 0.0, 22), (1, 99, 12, 14, 0.0, 8), (-4, 90, 13, 13, 0.0, 15)],
        billows=[(150, 30), (64, 19), (28, 12.5), (12, 6.2), (5.5, 2.8)], soft=1.2, tatter=0.6,
        towers=cumulus(-340, 760, -75, 120, 88, 1) + cumulus(-900, 1700, -80, 260, 170, 3), tower_rough=1.0,
        thickness=0.6, aniso=0.35, cloud=(0.985, 0.985, 0.985), cloud_fill=hexc("7fa8e6", 0.03),
        snow=hexc("f6f8fc", 0.97), snow_fill=hexc("8db4ee", 0.10), snow_line=(-60, 20),
        rock=(hexc("7b7886"), hexc("9a8f92")), town_window=hexc("8a8f92", 0.45),
        peaks=[(1, -560, 2000, 290, 1.0, 0.4), (0, -1500, 2900, 300, 1.2, 1.2), (2, -240, 3900, 330, 1.5, 2.2),
               (1, 900, 4300, 430, 1.4, 2.9)],
        town=(21.5, 116, -20.5, 0.0, 0.84),
        ship=(-6.5, 76, -2.3, 50, 1.0, 0), lamps=1.0, lamp_lights=[],
        birds=(13, 165, 9, 5),
        grids=GRIDS, exposure=-0.15, look="AgX - High Contrast", saturation=1.2,
    ),
    "storm": dict(
        sun=(-0.80, 0.30, 0.50), sun_power=1.0, sun_colour=(0.62, 0.62, 1.0), sun_size=12,
        ship_key=((0.45, -0.62, 0.55), 0.9, (0.60, 0.70, 1.0), 18), ambient=0.5,
        warm_side=(-0.55, 0.8, 0),
        haze_sun=hexc("6d4f86", 0.34), haze_away=hexc("2f3d70", 0.27), haze_focus=4.0,
        haze_range=(170, 1500), haze_top=420, haze_thin=0.7, haze_max=0.96,
        sky_steps=(0.05, 0.16, 0.5), sky_mid=hexc("3b4273", 0.30), sky_top=hexc("161b38", 0.35), sky_noise=(0.6, hexc("191d38", 0.4)),
        glow=[], below=hexc("2a3460", 0.25),
        sea=-48, swell=[(420, 16), (170, 11)], calm=(95, 240),
        banks=[(-170, 360, 100, 60, 0.3, 26), (190, 330, 80, 50, -0.3, 22), (0, 95, 260, 40, 0.0, -12)],
        billows=[(150, 32), (64, 21), (28, 13), (12, 6.2), (5.5, 2.8)], soft=1.2, tatter=0.6,
        towers=(cumulus(-310, 620, -80, 150, 230, 1) + cumulus(290, 700, -80, 170, 300, 5)
                + cumulus(-950, 1500, -90, 330, 420, 3) + cumulus(900, 1700, -90, 380, 520, 4) + cumulus(-120, 2000, -90, 260, 230, 6)),
        tower_rough=1.3, thickness=0.6, aniso=0.35, cloud=(0.93, 0.94, 0.965), cloud_fill=hexc("3a4a86", 0.02),
        flashes=[((190, 585, 28), 1.6e6, 9), ((225, 590, 58), 2.4e6, 11), ((262, 604, 76), 1.3e6, 9), ((160, 560, 6), 7e5, 7)],
        bolt=((178, 545, 25), (140, 520, -46)), bolt_seed=3, bolt_power=30, flash_colour=(0.62, 0.70, 1.0),
        snow=hexc("9fb0d8", 0.6), snow_fill=hexc("2c3c70", 0.02), snow_line=(-60, 120),
        rock=(hexc("3c3f56"), hexc("4a4a5e")), town_window=hexc("ffbe6a", 2.0),
        peaks=[(1, 215, 1700, 190, 1.0, 0.4)], town=None, torn=True,
        ship=(-1.0, 76, -2.0, 52, 6.0, -5), lamps=3.6,
        lamp_lights=[((-6.4, 0, -5.4), 380, 0.15), ((5.8, 0, -5.9), 420, 0.1), ((1.0, -1.7, -5.6), 150, 0.4), ((-1.7, 0.2, -5.3), 130, 0.3)],
        grids=[((-300, 55, -112), (300, 340, 30), 1.1), ((-700, 340, -112), (700, 960, 270), 3.0),
               ((-2100, 960, -130), (2100, 2700, 480), 9.0), ((-7000, 2700, -160), (7000, 9000, 120), 26.0)],
        floor_shade=0.55, bounces=6, rain=0.45, rain_colour=(0.020, 0.026, 0.05), exposure=0.45, look="AgX - Medium High Contrast", glow_gain=0.5, glow_from=0.6,
    ),
}
# ---------------------------------------------------------------- render

def setup_cycles(scene, mood, width, samples):
    r = scene.render
    r.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    c = scene.cycles
    c.device = "GPU"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.01
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_use_gpu = True
    c.max_bounces = 16
    c.diffuse_bounces = 4
    c.glossy_bounces = 4
    c.transmission_bounces = 6
    c.transparent_max_bounces = 24
    c.volume_bounces = mood.get("bounces", 9)
    c.sample_clamp_indirect = 6
    c.caustics_reflective = c.caustics_refractive = False
    r.resolution_x = width
    r.resolution_y = round(width * 1080 / 2560)
    r.resolution_percentage = 100
    r.use_persistent_data = False


def blur(img, sigma):
    """Gaussian blur through the Fourier domain, mirrored at the borders."""
    h, w = img.shape[:2]
    p = min(int(sigma * 3) + 1, h - 1)
    a = np.pad(img, ((p, p), (p, p), (0, 0)), mode="reflect")
    fy = np.fft.fftfreq(a.shape[0])[:, None, None]
    fx = np.fft.rfftfreq(a.shape[1])[None, :, None]
    k = np.exp(-2 * (PI * sigma) ** 2 * (fx * fx + fy * fy))
    a = np.fft.irfft2(np.fft.rfft2(a, axes=(0, 1)) * k, s=a.shape[:2], axes=(0, 1))
    return a[p:-p, p:-p].astype(f32)


def rain(w, h, seed=4):
    """Slanted streaks in three depths, as a brightness layer."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), f32)
    s = w / 2560
    for count, length, gain in ((2600, 46, 0.35), (800, 110, 0.55), (130, 260, 0.6)):
        x, y = rng.random(count) * w * 1.2 - w * 0.1, rng.random(count) * h * 1.3 - h * 0.15
        ln = length * s * rng.uniform(0.6, 1.3, count)
        g = gain * rng.uniform(0.3, 1.0, count)
        t = np.linspace(0, 1, int(length * s * 1.4) + 4)
        lean = 0.30 + rng.normal(0, 0.015, count)
        px = (x[:, None] + lean[:, None] * ln[:, None] * t).ravel()
        py = (y[:, None] + ln[:, None] * t).ravel()
        v = (g[:, None] * np.sin(t * PI) ** 0.7).ravel()
        ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
        for dx in (0, 1):
            for dy in (0, 1):
                u = v * np.abs(1 - dx - (px - ix)) * np.abs(1 - dy - (py - iy))
                ok = (ix + dx >= 0) & (ix + dx < w) & (iy + dy >= 0) & (iy + dy < h)
                np.add.at(out, (iy[ok] + dy, ix[ok] + dx), u[ok])
    return np.minimum(blur(out[..., None], 0.6 * s + 0.2), 1.2)


def develop(scene, exr, out, mood):
    """Light glow and a gentle vignette, then the view transform."""
    img = bpy.data.images.load(exr)
    w, h = img.size
    a = np.empty(w * h * 4, f32)
    img.pixels.foreach_get(a)
    rgb = a.reshape(h, w, 4)[..., :3].copy()  # row 0 is the bottom of the picture
    s = w / 2560
    if mood.get("rain"):
        lit = blur(np.minimum(rgb, 2.5), 60 * s)
        rgb += rain(w, h) * mood["rain"] * (lit * 1.1 + np.array(mood["rain_colour"], f32))
    bright = np.maximum(rgb - mood.get("glow_from", 0.9), 0)
    bright = np.minimum(bright, 12)
    halo = 0.5 * blur(bright, 7 * s) + 0.3 * blur(bright, 28 * s) + 0.2 * blur(bright, 90 * s)
    rgb += halo * mood.get("glow_gain", 0.35)
    y, x = np.mgrid[0:h, 0:w].astype(f32)
    r = np.hypot((x / w - 0.5) * 1.25, (y / h - 0.5) * 1.1)
    rgb *= (1 - mood.get("vignette", 0.22) * smooth(0.35, 0.85, r))[..., None]
    rgb *= (1 - mood.get("floor_shade", 0.0) * smooth(0.48, 0.0, y / h))[..., None]
    grey = rgb @ np.array([0.2126, 0.7152, 0.0722], f32)
    rgb = np.maximum(grey[..., None] + (rgb - grey[..., None]) * mood.get("saturation", 1.2), 0)
    grain = np.random.default_rng(1).triangular(-1, 0, 1, (h, w, 3)).astype(f32)
    rgb *= 1 + grain * 0.012  # hides 8-bit steps in the sky
    res = bpy.data.images.new("developed", w, h, float_buffer=True)
    res.colorspace_settings.name = "Linear Rec.709"
    full = np.ones((h, w, 4), f32)
    full[..., :3] = rgb
    res.pixels.foreach_set(full.ravel())
    res.update()
    scene.display_settings.display_device = "sRGB"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = mood["look"]
    scene.view_settings.exposure = mood["exposure"]
    st = scene.render.image_settings
    st.file_format = "PNG"
    st.color_mode = "RGB"
    st.color_depth = "8"
    res.save_render(out, scene=scene)


def main():
    ap = argparse.ArgumentParser(prog="fairweather.py")
    ap.add_argument("mood", choices=sorted(MOODS))
    ap.add_argument("out")
    ap.add_argument("--width", type=int, default=2560)
    ap.add_argument("--samples", type=int, default=36)
    ap.add_argument("--no-ship", action="store_true", help="leave the ship out")
    ap.add_argument("--regrade", action="store_true", help="reuse the last render of this mood and only develop it again")
    ap.add_argument("--zoom", type=float, nargs=3, help="magnify around a point: factor, x, y in 2560x1080 pixels")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    start = time.time()
    mood = MOODS[args.mood]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    exr = f"{HERE}/cache/{args.mood}.exr"
    if args.regrade:
        return develop(scene, exr, os.path.abspath(args.out), mood)
    setup_cycles(scene, mood, args.width, args.samples)
    cam = build_camera(scene).data
    if args.zoom:
        f, px, py = args.zoom
        cam.lens *= f
        cam.shift_x = (px / 2560 - 0.5) * f
        cam.shift_y = (540 - py) / 2560 * f
    build_sky(scene, mood)
    build_clouds(scene, mood, args.mood)
    extras(scene, mood, args)
    print(f"built in {time.time()-start:.1f}s", flush=True)
    start = time.time()
    st = scene.render.image_settings
    st.file_format = "OPEN_EXR"
    st.color_depth = "16"
    scene.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    print(f"rendered in {time.time()-start:.1f}s", flush=True)
    develop(scene, exr, os.path.abspath(args.out), mood)


main()
