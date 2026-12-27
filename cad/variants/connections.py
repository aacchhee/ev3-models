"""Check Technic joints using the LDraw part library and model placements."""

from functools import cache
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np


def name_of(name):
    return name.replace("\\", "/").casefold()


def reference(fields):
    values = np.array(fields[2:14], dtype=float)
    transform = np.eye(4)
    transform[:3, 3] = values[:3]
    transform[:3, :3] = values[3:].reshape(3, 3)
    return name_of(" ".join(fields[14:])), transform


def placed(points, transform):
    return points @ transform[:3, :3].T + transform[:3, 3]


class Library:
    def __init__(self, archive):
        self.zip = ZipFile(archive)
        self.names = {name_of(name): name for name in self.zip.namelist()}

    @cache
    def text(self, name):
        if isinstance(name, Path):
            return name.read_text(encoding="utf-8-sig")
        for directory in ("ldraw/parts/", "ldraw/p/", "ldraw/unofficial/parts/"):
            member = self.names.get(directory + name)
            if member is not None:
                return self.zip.read(member).decode("utf-8", errors="replace")
        return None

    def resolve(self, name, parent):
        if self.text(name) is not None:
            return name
        local = (parent / name).resolve()
        if not local.is_file():
            raise ValueError(f"Missing part or submodel: {name} ({parent})")
        return local

    @cache
    def refs(self, part):
        parent = part.parent if isinstance(part, Path) else Path.cwd()
        result = []
        for line in self.text(part).splitlines():
            fields = line.split()
            if len(fields) >= 15 and fields[0] == "1":
                name, transform = reference(fields)
                result.append((self.resolve(name, parent), transform))
        return result

    @cache
    def title(self, part):
        title = self.text(part).splitlines()[0][2:].strip()
        if "Moved to" in title or title.startswith("="):
            refs = self.refs(part)
            if len(refs) == 1:
                return self.title(refs[0][0])
        return title.lstrip("=~")

    def male(self, part):
        title = self.title(part)
        return re.match(r"Technic (Pin|Axle)\b", title) and not re.search(
            r"Joiner|Connector|Double|Triple", title
        )

    @cache
    def triangles(self, part):
        triangles = []
        for line in self.text(part).splitlines():
            fields = line.split()
            if not fields or fields[0] not in ("3", "4"):
                continue
            vertices = np.array(fields[2:], dtype=float).reshape((-1, 3))
            triangles.append(vertices[:3])
            if len(vertices) == 4:
                triangles.append(vertices[[0, 2, 3]])
        nested = [placed(self.triangles(child), transform) for child, transform in self.refs(part)]
        return np.concatenate([np.array(triangles).reshape((-1, 3, 3)), *nested])

    @cache
    def pin_axis(self, part):
        x = self.triangles(part)[:, :, 0]
        return np.array([[x.min(), 0, 0], [x.max(), 0, 0]])

    @cache
    def holes(self, part):
        segments = []
        stack = [(part, np.eye(4))]
        while stack:
            group, base = stack.pop()
            for child, transform in self.refs(group):
                key = Path(child).name
                world = base @ transform
                origin = world[:3, 3]
                axis = world[:3, 1]
                if np.linalg.norm(axis) == 0:
                    continue
                if key.startswith("peghole"):
                    segments.append((origin, origin + 10 * unit(axis)))
                elif key.startswith(("beamhol", "connhol")):
                    segments.append((origin - 10 * axis, origin + 10 * axis))
                elif re.match(r"axl(e|\d)ho", key):
                    segments.append((origin, origin + axis))
                elif (
                    not self.male(part)
                    and re.search(r"-(4|8|16)cyl[a-z0-9]*\.dat$", key)
                    and np.allclose(np.linalg.norm(world[:3, [0, 2]], axis=0), 6, atol=0.05)
                ):
                    segments.append((origin, origin + axis))
                elif "ldraw/p/" + str(child) not in self.names or key.startswith("bush"):
                    stack.append((child, world))
        return join_intervals(segments)


def unit(vector):
    return vector / np.linalg.norm(vector)


def join_intervals(segments):
    groups = []
    for a, b in segments:
        length = np.linalg.norm(b - a)
        if length < 0.9:
            continue
        direction = (b - a) / length
        for origin, axis, intervals in groups:
            if (
                abs(abs(direction @ axis) - 1) < 0.001
                and np.linalg.norm(np.cross(a - origin, axis)) < 0.3
            ):
                intervals.append(sorted(((a - origin) @ axis, (b - origin) @ axis)))
                break
        else:
            groups.append((a, direction, [[0, length]]))
    joined = []
    for origin, axis, intervals in groups:
        merged = []
        for start, end in sorted(intervals):
            if merged and start <= merged[-1][1] + 1.01:
                merged[-1][1] = max(end, merged[-1][1])
            else:
                merged.append([start, end])
        joined.extend(
            (origin + start * axis, origin + end * axis) for start, end in merged if end - start > 3
        )
    return joined
