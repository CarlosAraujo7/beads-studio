"""Remessa 40: OCR das FAIXAS de cima (140 px) e de baixo (340 px) de cada imagem, com a imagem em tamanho cheio: o OCR da imagem inteira reduz a imagem e perde o cabeçalho e a legenda pequenos.
Grava tools/out/r40_ocr/<idx>_top.json e <idx>_bot.json = [[texto, x0, y0, x1, y1, score], ...] em coordenadas da imagem inteira."""
import os, sys, json, logging
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
logging.disable(logging.CRITICAL)
import numpy as np
from PIL import Image
import r40_legend as LG

if __name__ == '__main__':
    from rapidocr import RapidOCR
    eng = RapidOCR()
    fs = LG.files()
    sel = [int(a) for a in sys.argv[1:]] or range(len(fs))
    for i in sel:
        im = Image.open(fs[i]).convert('RGB'); W, H = im.size
        for name, box in (('top', (0, 0, W, min(H, 140))), ('bot', (0, max(0, H - 340), W, H))):
            r = eng(np.array(im.crop(box)))
            items = []
            if r.txts:
                for t, b, s in zip(r.txts, r.boxes, r.scores):
                    b = np.array(b); items.append([t, int(b[:, 0].min() + box[0]), int(b[:, 1].min() + box[1]), int(b[:, 0].max() + box[0]), int(b[:, 1].max() + box[1]), round(float(s), 2)])
            json.dump(items, open(os.path.join(LG.OCR_DIR, f'{i}_{name}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        print(i, 'ok', flush=True)
