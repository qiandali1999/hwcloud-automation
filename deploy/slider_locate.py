"""易盾拼图滑块缺口定位（OpenCV 边缘模板匹配）。

find_gap(bg_bytes, fg_bytes) -> (gx, gy, score)
  gx: 拼图图片（fg 整张，含透明边）左边缘应移到的背景 x（原始像素），即拖动距离
  gy: 拼图块在背景中的 y
  score: 匹配分（0-100）
"""
import cv2
import numpy as np


def _decode(data, flags):
    img = cv2.imdecode(np.frombuffer(data, np.uint8), flags)
    if img is None:
        raise ValueError("图片解码失败")
    return img


def find_gap(bg_bytes, fg_bytes):
    bg = _decode(bg_bytes, cv2.IMREAD_COLOR)
    fg = _decode(fg_bytes, cv2.IMREAD_UNCHANGED)
    if fg.ndim != 3 or fg.shape[2] != 4:
        raise ValueError("拼图块没有透明通道")

    alpha = fg[:, :, 3]
    ys, xs = np.nonzero(alpha > 128)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1

    # 模板：拼图块轮廓边缘（只用 alpha 外形，不受块内纹理影响）
    mask = (alpha[y0:y1, x0:x1] > 128).astype(np.uint8) * 255
    tpl = cv2.Canny(mask, 100, 200)

    # 背景：同一行带的边缘图
    gray = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    edges = cv2.Canny(gray, 60, 180)
    band = edges[y0:y1, :]

    res = cv2.matchTemplate(band, tpl, cv2.TM_CCOEFF_NORMED)
    # 拼图块初始位置在最左边，缺口不会和它重叠
    res[:, :fg.shape[1]] = -1
    _, score, _, loc = cv2.minMaxLoc(res)
    gx = int(loc[0]) - int(x0)
    return gx, int(y0), float(score) * 100
