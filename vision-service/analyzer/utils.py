import cv2
import numpy as np

def bytes_a_cv2img(file_bytes):
    np_arr = np.frombuffer(file_bytes, np.uint8)
    img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    return img_bgr

def porcentaje(mask):
    total_px = mask.shape[0] * mask.shape[1]
    activos = int((mask > 0).sum())
    if total_px == 0:
        return 0.0
    return (activos / total_px) * 100.0