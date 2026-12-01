"""La imagen termica de la cabecera del README: docs/readme/portada_termica.jpg (3840 x 3072).

  python docs/termica_portada.py .

Es la toma inclinada simulada de probar_termica.py, con el terreno, los recuadros y los rotulos tal como los pinta
termica.py. Solo cambia como se ven las reses: en lugar de la mancha plana de la app, cada una va como un volumen de calor
traslucido (violeta en el borde, magenta y naranja en el cuerpo, amarillo en lo mas caliente), con vetas que fluyen a lo
largo del cuerpo y su resplandor. Es una ilustracion para la cabecera; las imagenes de ejemplos_termica/ son la salida
real de la app.

Solo usa numpy y opencv (y Pillow si termica.py lo usa para los rotulos).
"""
import os
import sys

import cv2
import numpy as np

R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
sys.path.insert(0, R)
import probar_termica as P                                                         # noqa: E402
import termica as T                                                                # noqa: E402

SAL = os.path.join(R, "docs", "readme", "portada_termica.jpg")
W, H = 1280, 1024
rng = np.random.default_rng(5)

# la toma con las reses, y la misma toma sin ellas (el mismo azar, solo que el pintor de reses no pinta)
temp = P.toma_oblicua(W=W, H=H)
nombre, _t, manchas = T.analizar([("SIM_OBLIQUE_T.JPG", temp, {})], informar=lambda *_: None)[1][0]
pintor = P.pintar_res_de_lado
P.pintar_res_de_lado = lambda *a, **k: None
sin_reses = P.toma_oblicua(W=W, H=H)
P.pintar_res_de_lado = pintor
# el terreno, los recuadros, los rotulos y la escala, tal como los pinta la app (sin reses, no colorea nada)
base = T.falso_color(sin_reses, manchas, f"{nombre}   simulated   oblique view   {len(manchas)} hot spots", "ISOLATED").astype(np.float32)
Ho, Wo = base.shape[:2]
k = Wo / 3840.0

# ---------- cada res: su calor sobre el pasto, su silueta y su volumen
calor = cv2.resize(np.clip(temp - sin_reses, 0, None), (Wo, Ho), interpolation=cv2.INTER_CUBIC)
calor = cv2.GaussianBlur(calor, (0, 0), 1.6 * k)
m = (calor > 1.0).astype(np.float32)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
hay = m > 0
n_cc, etiq = cv2.connectedComponents(m.astype(np.uint8))
dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
tope = np.zeros(n_cc, np.float32)
np.maximum.at(tope, etiq.ravel(), dt.ravel())
bulto = np.sqrt(np.clip(cv2.GaussianBlur(dt, (0, 0), 6 * k) / np.maximum(tope[etiq] * 0.8, 1e-3), 0, 1))   # 0 en el borde, 1 adentro
bulto = np.where(hay, bulto, 0).astype(np.float32)


def suave(a, s):
    a = np.where(hay, a, 0).astype(np.float32)
    return cv2.GaussianBlur(a, (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-4)


forma = suave(bulto, 5 * k)
gy, gx = np.gradient(forma * 60 * k)
gx, gy = gx.astype(np.float32), gy.astype(np.float32)
nn = np.sqrt(gx * gx + gy * gy + 1)
canto = 1 / nn                                                                     # 1 de frente, 0 de canto
luz_cuerpo = np.clip((0.45 * gx + 0.62 * gy + 0.64) / nn, 0, 1)                    # luz desde arriba a la izquierda: lomo claro
filas = np.arange(Ho, dtype=np.float32)[:, None]
arriba = np.clip(1 - (filas - suave(np.broadcast_to(filas, (Ho, Wo)), 40 * k)) / (90 * k), 0, 1.4)   # lo alto del cuerpo, mas tibio


# ---------- vetas que fluyen a lo largo del cuerpo, como humo
def ruido(sx, sy):
    r = cv2.GaussianBlur(rng.normal(0, 1, (Ho, Wo)).astype(np.float32), (0, 0), sigmaX=sx * k, sigmaY=sy * k)
    return (r - r.mean()) / (r.std() + 1e-6)


yy, xx = np.mgrid[0:Ho, 0:Wo].astype(np.float32)
w1, w2 = ruido(110, 110), ruido(110, 110)
n1 = cv2.remap(ruido(64, 24), xx + 90 * k * w1, yy + 50 * k * w2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
n2 = cv2.remap(ruido(22, 9), xx + 70 * k * w2, yy + 40 * k * w1, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
del xx, yy, w1, w2
hebra1 = np.clip(1 - np.abs(n1) * 1.6, 0, 1) ** 10
hebra2 = np.clip(1 - np.abs(n2) * 1.6, 0, 1) ** 14
v01 = np.clip(n1 * 0.5 + 0.5, 0, 1)
rotas = np.clip(ruido(60, 60) * 1.6 + 0.2, 0, 1)
humo = ruido(35, 35)
del n1, n2

# ---------- el color: del violeta oscuro al amarillo, estirado sobre todas las reses
t = suave(calor, 4 * k)
t = np.clip(t / max(float(np.percentile(t[hay], 99)), 1e-3), 0, 1)
h = np.clip(0.30 * t + 0.12 * v01 + 0.42 * luz_cuerpo * canto + 0.12 * arriba + 0.34 * forma - 0.30, 0, 1)   # volumen suave, sin rayas
lo, hi = np.percentile(h[hay], 4), np.percentile(h[hay], 98)
h = np.clip((h - lo) / max(hi - lo, 1e-3), 0, 1) ** 1.05
filos = (0.35 * hebra1 + 0.25 * hebra2) * rotas * (0.3 + 0.7 * canto)
velo = np.clip(1 - canto, 0, 1) ** 1.5                                             # el borde, como un velo traslucido
paradas = np.array([[0.00, 40, 14, 120], [0.22, 96, 36, 214], [0.42, 168, 56, 236], [0.60, 232, 64, 176],
                    [0.76, 252, 118, 52], [0.90, 255, 196, 70], [1.00, 255, 244, 190]], np.float32)
color = np.stack([np.interp(h, paradas[:, 0], paradas[:, c]) for c in (3, 2, 1)], -1).astype(np.float32)   # BGR
color += filos[..., None] * np.array([235, 150, 175], np.float32) * 0.5 + velo[..., None] * np.array([190, 100, 120], np.float32) * 0.7
borde = cv2.GaussianBlur(m, (0, 0), 3.5 * k * 1.5)
alfa = np.clip((borde - 0.30 + 0.16 * humo) / 0.30, 0, 1) * np.clip(borde * 5, 0, 1)   # el contorno se deshace como humo
alfa *= (0.40 + 0.28 * canto + 0.26 * v01 + 0.40 * filos).clip(0, 0.96)          # traslucido: deja ver el pasto
del hebra1, hebra2, v01, rotas, humo, filos, velo, borde, canto, luz_cuerpo, arriba

# ---------- juntar: las reses sobre la toma de la app, con su resplandor
A = alfa[..., None]
capa = color * A
img = base * (1 - A) + capa
img += 0.38 * cv2.GaussianBlur(capa, (0, 0), 26 * k) + 0.18 * cv2.GaussianBlur(capa, (0, 0), 90 * k)
cv2.imwrite(SAL, np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
print(SAL, f"{os.path.getsize(SAL) // 1024} KB", f"{n_cc - 1} reses")
