"""Crop excess paper around the shared renderer's WebP plates."""
from PIL import Image, ImageChops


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
