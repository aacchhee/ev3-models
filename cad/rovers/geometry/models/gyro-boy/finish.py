"""Crop excess paper around the shared renderer's WebP plates and name the close-ups of a step."""
from PIL import Image, ImageChops, ImageDraw


def detail_files(n, count):
    """Close-ups of a step in the order of the reader."""
    return [f'{n}-d{i if i > 1 else ""}.webp' for i in range(1, count + 1)]


def framed(picture, margin=24):
    """One view in a frame of its own, without empty paper around it."""
    paper = Image.new('RGB', picture.size, 'white')
    delta = ImageChops.difference(picture, paper).convert('L')
    view = picture.crop(delta.point(lambda v: 255 if v > 6 else 0).getbbox())
    sheet = Image.new('RGB', (view.width + 2*margin, view.height + 2*margin), 'white')
    sheet.paste(view, (margin, margin))
    ImageDraw.Draw(sheet).rounded_rectangle((2, 2, sheet.width-3, sheet.height-3), 14, outline=(120, 200, 165), width=4)
    return sheet


def trim(file):
    with Image.open(file) as webp:
        picture = webp.convert('RGB')
    paper = Image.new('RGB', picture.size, 'white')
    delta = ImageChops.difference(picture, paper).convert('L')
    x, y, right, bottom = delta.point(lambda v: 255 if v > 6 else 0).getbbox()
    area = (right-x)*(bottom-y)
    if area < .85*picture.width*picture.height:
        crop = max(0, x-18), max(0, y-18), min(right+18, picture.width), min(bottom+18, picture.height)
        picture.crop(crop).save(file, quality=95, method=4)
