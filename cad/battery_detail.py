"""AA service inset. View straight into the open EV3, with the latches below.

Orientation reference: LEGO MINDSTORMS EV3 User Guide, p. 10, diagrams 1–3.
Draw the contacts and six cells independently. The pair of positive terminals
at top left and bottom right stays in place if the brick is turned end for end.
With "left", the EV3 stands on its long edge and the latches are on the left.
Set "latches" to False when an earlier step has taken the lid off. The two
arrows that press the catches then stay out.
"""
from PIL import Image, ImageDraw


def cells(remove=False, left=False, latches=True):
    ink, edge, paper = '#243347', '#7a8a9c', '#e5ebf1'
    green, copper = '#008657', '#b45519'
    panel = Image.new('RGB', (1460, 1010), 'white')
    pen = ImageDraw.Draw(panel)
    box = pen.rounded_rectangle
    box((26, 28, 1434, 952), 80, fill=paper, outline=edge, width=8)
    box((124, 89, 1336, 891), 20, fill=ink)
    for i in range(6):
        x = 230 + 200*i
        reverse = i % 2
        def level(y):
            return 980-y if reverse else y
        def sign(y, positive, color):
            if positive or not left:
                pen.line((x-31, y, x+31, y), color, 13)
            if positive or left:
                pen.line((x, y-31, x, y+31), color, 13)
        box((x-92, 102, x+92, 878), 22, fill='#485971')
        sign(level(151), True, 'white')
        sign(level(829), False, 'white')
        box((x-83, 219, x+83, 761), 18, fill='#c7d3df', outline='white', width=3)
        box((x-33, min(level(194), level(223)), x+33, max(level(194), level(223))), 6, fill='white')
        for j in range(-78, 79):
            shine = 1 - ((j+10)/95)**2
            shade = int(164+68*shine)
            pen.line((x+j, 237, x+j, 744), (shade-7, shade, shade+8), 2)
        pen.rectangle((x-80, min(level(232),level(369)), x+80, max(level(232),level(369))), copper)
        sign(level(296), True, 'white')
        sign(level(693), False, ink)
        if remove:
            # A lifted cell in each slot, tip pointing out of the drawing plane.
            pen.ellipse((x-44, 437, x+44, 525), outline=green, width=10)
            pen.ellipse((x-16, 465, x+16, 497), fill=green)
    for x in (332, 1128):
        box((x-79, 906, x+79, 984), 10, fill=edge)
        box((x-60, 914, x+60, 956), 7, fill=ink)
        if remove and latches:
            pen.line((x, 1005, x, 919), green, 22)
            pen.polygon([(x-44, 935), (x+44, 935), (x, 879)], fill=green)
    panel = panel.resize((730,505), Image.Resampling.LANCZOS)
    return panel.transpose(Image.Transpose.ROTATE_270) if left else panel
