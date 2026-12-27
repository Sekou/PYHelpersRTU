#2026, S. Diane, gradient visualization
import sys, pygame, numpy as np, math

pygame.font.init()
def draw_text(screen, s, x, y, sz=15, c=(255, 0, 0)):  # отрисовка текста
    screen.blit(pygame.font.SysFont('Comic Sans MS', sz).render(s, True, c), (x, y))

sz = (800, 600)

def rot(v, ang): return np.dot([[-v[1], v[0]], v],[math.sin(ang), math.cos(ang)]) # поворот вектора на угол

def func(x,y):# целевая функция (с многими локальными минимумами)
    return 1-math.sin(y/30)*math.sin(x/30)/(200+x+y)

# отрисовка стрелки по 2 точкам
def draw_arrow2(screen, color, p0, p1, w):
    angle=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
    p2 = [p1[0] - 10 * math.cos(angle + 0.5), p1[1] - 10 * math.sin(angle + 0.5)]
    p3 = [p1[0] - 10 * math.cos(angle - 0.5), p1[1] - 10 * math.sin(angle - 0.5)]
    for a,b in [[p0, p1], [p1, p2], [p1, p3]]: pygame.draw.line(screen, color, a, b, w)

# численное определение градиента 2D-функции
def get_grad(f, x, y):
    dd=[rot([0,1], a) for a in np.arange(0,np.pi*2, 0.05)]
    vv=[f(*np.add([x,y],d)) for d in dd]
    return dd[np.argmax(vv)]

# генерируем растр по заданной функции
arr=np.zeros([sz[0], sz[1], 3]) #x and y are swapped for pygame compatibility
for x in range(arr.shape[0]):
    for y in range(arr.shape[1]):
        arr[x,y,:]=func(x,y)
arr=(arr-np.min(arr))*255/(np.max(arr)-np.min(arr))
func_surf = pygame.surfarray.make_surface(np.array(arr, dtype=int))

if __name__=="__main__":
    screen, timer, fps =  pygame.display.set_mode(sz), pygame.time.Clock(), 20
    pygame.display.set_caption('Animation 2D')
    dt = 1 / fps

    pt=pt2=[0,0]

    while True:
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: sys.exit(0)
            if ev.type == pygame.MOUSEBUTTONDOWN:
                pt=ev.pos
                pt2=np.add(pt, 15*get_grad(func, *pt))
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r: print("Hi")

        screen.blit(func_surf, (0, 0))
        pygame.draw.circle(screen, (0,255,0), pt, 4, 3) #рисуем точку мыши
        draw_arrow2(screen, (0,255,0), pt, pt2, 3) #рисуем градиент
        draw_text(screen, f"Test = {1}", 5, 5)
        pygame.display.flip(), timer.tick(fps)
