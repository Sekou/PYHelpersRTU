#drawing graph for objects on a plane, S. Diane, RTU MIREA, 2026
import sys, pygame, numpy as np, math

pygame.font.init()
def draw_text(screen, s, x, y, sz=15, c=(0, 0, 0)):  # отрисовка текста
    screen.blit(pygame.font.SysFont('Comic Sans MS', sz).render(s, True, c), (x, y))
def dist(p1, p2): return np.linalg.norm(np.subtract(p1, p2)) # расстояние между точками

SCALE,DX,DY=2,0,0# трансформация мир-экран: пикселей на метр, сдвиги в метрах
STEP=10 #шаг сетки (метры)
def trw(p): return [p[0]/SCALE+DX, p[1]/SCALE+DY] #трансформация экранных координат в мир
def trs(p): return [(p[0]-DX)*SCALE, (p[1]-DY)*SCALE] #трансформация мировых координат в экран
# отрисовка сетки
def draw_grid(screen, szx=10, szy=10, stepx=50, stepy=50, c = (200,200,200)): #отрисовка сетки
    for iy in np.arange(0, szy+stepy/2, stepy): pygame.draw.line(screen, c, trs((0, 0+iy)), trs((0+szx, 0+iy)), 1)
    for ix in np.arange(0, szx+stepx/2, stepx): pygame.draw.line(screen, c, trs((0+ix, 0)), trs((0+ix, 0+szy)), 1)
# отрисовка стрелки по 2 точкам с отступом
def draw_arrow2(screen, color, p0, p1, w, pad=5):
    v=pad*np.subtract(p1,p0)/dist(p0,p1)
    angle,p0,p1 = math.atan2(p1[1]-p0[1],p1[0]-p0[0]), p0+v, p1-v
    p2 = [p1[0] - 10 * math.cos(angle + 0.5), p1[1] - 10 * math.sin(angle + 0.5)]
    p3 = [p1[0] - 10 * math.cos(angle - 0.5), p1[1] - 10 * math.sin(angle - 0.5)]
    for a,b in [[p0, p1], [p1, p2], [p1, p3]]: pygame.draw.line(screen, color, a, b, w)

OBJ_SZ=10
class Obj: #небольшой объект на экране
    def __init__(self, id, x, y):
        self.id, self.x, self.y, self.sz, self.selected = id, x, y, OBJ_SZ, False
        self.next = [] #соединения
    def get_pos(self): return [self.x, self.y]
    def set_pos(self, p): self.x, self.y=p
    def draw(self, screen):
        ps, c=trs(self.get_pos()), (255,0,0) if self.selected else(0,0,0)
        pygame.draw.circle(screen, c, ps, self.sz/2*SCALE, 2)
        draw_text(screen, f"{self.id}", ps[0], ps[1]+OBJ_SZ//2*SCALE, 10)
        if self.selected: draw_text(screen, f"{self.get_pos()}", ps[0], ps[1]-OBJ_SZ//2*SCALE, 10)
        for o in self.next: draw_arrow2(screen, (0, 0, 255), ps, trs(o.get_pos()), 2, OBJ_SZ*SCALE/2) #соединения

sz = (800, 600)
def draw_all(screen, objs, user_draw=None):
    screen.fill((255, 255, 255))
    draw_grid(screen, sz[0]/SCALE,sz[1]/SCALE,STEP,STEP)
    for o in objs: o.draw(screen)
    draw_text(screen, f"Num objs = {len(objs)}", 5, 5)
    if user_draw is not None: user_draw(screen)
    pygame.display.flip(), timer.tick(fps)

def drag_arrow(screen, timer, sel_obj, objs):
    pw=pw2=sel_obj.get_pos()
    while True:
        for ev2 in pygame.event.get():
            if ev2.type == pygame.MOUSEMOTION: pw2 = trw(ev2.pos)
            if ev2.type == pygame.MOUSEBUTTONUP:
                oo2 = [o for o in objs if dist(o.get_pos(), pw2) < OBJ_SZ and o != sel_obj]
                if len(oo2) and not oo2[0] in sel_obj.next: sel_obj.next.append(oo2[0])
                return
        draw_all(screen, objs, lambda screen: draw_arrow2(screen, (0, 0, 255), trs(pw), trs(pw2), 2, 0))

if __name__=="__main__":
    screen, timer, fps =  pygame.display.set_mode(sz), pygame.time.Clock(), 20
    pygame.display.set_caption('Objects 2D')
    sim_time, dt, mdown = 0, 1 / fps, False
    objs, sel_obj = [], None

    while True:
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: sys.exit(0)
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_s:
                    pp=[o.get_pos() for o in objs] #координаты узлов
                    ii_lst=[[o.id for o in o.next] for o in objs] #индексы соединений
                    with open("scene.txt", "w") as f: f.write(str([pp,ii_lst]))
                if ev.key == pygame.K_l:
                    with open("scene.txt", "r") as f:
                        pp,ii_lst=eval(f.read()) #координаты узлов, индексы соединений
                        objs = [Obj(i, *p) for i, p in enumerate(pp)]
                        for o,ii in zip(objs,ii_lst): o.next=[objs[i] for i in ii]
            if ev.type == pygame.MOUSEBUTTONUP:
                mdown=False
                if sel_obj is not None: sel_obj.selected, sel_obj=False, None
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button == 1: #левая кнопка мыши
                    pw=trw(ev.pos)
                    oo = [o for o in objs if dist(o.get_pos(), pw)<OBJ_SZ]
                    if len(oo)==0: objs.append(Obj(len(objs), *pw))
                    else: oo[0].selected, sel_obj, mdown=True, oo[0], True
                    if sel_obj is not None and pygame.key.get_pressed()[pygame.K_LCTRL] and ev.button == 1:
                        drag_arrow(screen, timer, sel_obj, objs)
                        sel_obj.selected, sel_obj=False, None
            if ev.type == pygame.MOUSEMOTION:
                if sel_obj is not None: sel_obj.set_pos(trw(ev.pos))

        draw_all(screen, objs)
        sim_time+=dt

#template file by S. Diane, RTU MIREA, 2026
