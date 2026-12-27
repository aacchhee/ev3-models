"""Count loose EV3 cables when first picked up, independently of their two plugs."""
from PIL import Image, ImageDraw, ImageFont


def add_leads(page, number, plan, step):
    trays = plan.get('leadTrays', {})
    if step.get('id') not in trays:
        return page
    cm, count = trays[step['id']]
    if cm not in (25, 35, 50) or count not in (1, 2) or step['refs']:
        raise ValueError(f"Check loose cables at {step['id']}")
    label = f"{count}×  {cm} cm"
    green, dark = (120, 200, 165), (26, 50, 45)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 39)
    x = 66 + int(ImageFont.truetype("DejaVuSans-Bold.ttf", 84).getlength(str(number)))
    y = 20
    # Leave the entire illustration intact even on a narrow cable view.
    if page.crop((x, y, x+416, y+105)).convert('L').getextrema()[0] < 248:
        expanded = Image.new('RGB', (max(page.width, 452), page.height+128), 'white')
        expanded.paste(page, (0, 128))
        page, x = expanded, 36
    ink = ImageDraw.Draw(page)
    ink.rounded_rectangle((x, y, x+414, y+100), 15, fill=(223, 242, 232), outline=green, width=3)
    ink.arc((x+36, y+15, x+167, y+84), 180, 360, fill=dark, width=9)
    for end in (x+40, x+162):
        ink.line((end, y+49, end, y+65), fill=dark, width=9)
        ink.rounded_rectangle((end-14, y+59, end+14, y+86), 3, fill=(157, 174, 184),
                              outline=dark, width=3)
        for dx in (-7, 0, 7):
            ink.line((end+dx, y+75, end+dx, y+83), fill=dark, width=3)
    ink.text((x+292, y+49), label, font=font, fill=dark, anchor='mm')
    return page
