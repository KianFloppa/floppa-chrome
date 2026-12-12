# Floppa Chrome icon: dark rounded square, green shield, dark eye with a slash (= no tracking)
import cairocffi as cairo, math, sys
from PIL import Image
out = sys.argv[1]
S = 1024
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf)
def rrect(x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 3*math.pi/2); c.close_path()
rrect(32, 32, 960, 960, 200); c.set_source_rgb(0x1a/255, 0x1d/255, 0x21/255); c.fill()
# shield
def shield(scale):
    cx, top = 512, 512 - 380*scale
    c.move_to(cx, top)
    c.curve_to(cx+150*scale, top+70*scale, cx+260*scale, top+80*scale, cx+330*scale, top+80*scale)
    c.curve_to(cx+330*scale, top+430*scale, cx+250*scale, top+640*scale, cx, top+760*scale)
    c.curve_to(cx-250*scale, top+640*scale, cx-330*scale, top+430*scale, cx-330*scale, top+80*scale)
    c.curve_to(cx-260*scale, top+80*scale, cx-150*scale, top+70*scale, cx, top)
    c.close_path()
shield(1.0); c.set_source_rgb(0, 220/255, 90/255); c.fill()
# eye
c.save(); c.translate(512, 470); c.scale(1, 0.62)
c.arc(0, 0, 200, 0, 2*math.pi); c.restore()
c.set_source_rgb(0x1a/255, 0x1d/255, 0x21/255); c.fill()
c.arc(512, 470, 70, 0, 2*math.pi); c.set_source_rgb(0, 220/255, 90/255); c.fill()
# slash
c.set_line_cap(cairo.LINE_CAP_ROUND)
c.move_to(330, 650); c.line_to(694, 290)
c.set_source_rgb(0, 220/255, 90/255); c.set_line_width(84); c.stroke()
c.move_to(330, 650); c.line_to(694, 290)
c.set_source_rgb(0x1a/255, 0x1d/255, 0x21/255); c.set_line_width(40); c.stroke()
surf.write_to_png(out + "/icon1024.png")
im = Image.open(out + "/icon1024.png").convert("RGBA")
im.resize((128,128), Image.LANCZOS).save(out + "/icon128.png")
im.resize((32,32), Image.LANCZOS).save(out + "/favicon32.png")
r = im.resize((256,256), Image.LANCZOS)
open(out + "/icon256.rgba", "wb").write(r.tobytes())
im.save(out + "/icon.ico", sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
