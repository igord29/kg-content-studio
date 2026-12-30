"""Person detector for the rally tools (YOLOS-tiny, quantised ONNX). The model downloads once to ~/.cache/rally/."""
import os, urllib.request, onnxruntime as ort, numpy as np, cv2
MODEL = os.path.expanduser('~/.cache/rally/yolos_q.onnx')
if not os.path.exists(MODEL):
    os.makedirs(os.path.dirname(MODEL), exist_ok=True)
    urllib.request.urlretrieve('https://huggingface.co/Xenova/yolos-tiny/resolve/main/onnx/model_quantized.onnx', MODEL)
S = ort.InferenceSession(MODEL)
MEAN, STD = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])
def people(frame, w=768):
    """[(score, cx, cy, bw, bh)] normalised, persons only."""
    h = int(round(frame.shape[0] * w / frame.shape[1] / 16)) * 16
    x = cv2.cvtColor(cv2.resize(frame, (w, h)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    x = ((x - MEAN) / STD).transpose(2, 0, 1)[None].astype(np.float32)
    lg, bx = S.run(None, {'pixel_values': x})
    p = np.exp(lg[0] - lg[0].max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
    out = [(float(p[i, 1]), *map(float, bx[0, i])) for i in range(p.shape[0]) if p[i, 1] > 0.5]
    return sorted(out, reverse=True)
