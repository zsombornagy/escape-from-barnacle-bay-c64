"""Rebuild the VIC-II pictures and SID score from the supplied web edition."""
from pathlib import Path
import re
import numpy as np
from PIL import Image

web = Path('_inbox/escape-from-barnacle-bay')
rooms = ['beach','dock','tavern','shop','jungle']
palette = (
    '000000 ffffff 883932 67b6bd 8b3f96 55a049 40318d bfce72 8b5429 574200 b86962 505050 787878 94e089 7869c4 9f9f9f'.split())
rgb = np.array([list(bytes.fromhex(c)) for c in palette],float)

def picture(room):
    im = Image.open(web/f'docs/images/room-{room}.png').convert('RGB')
    pixels = np.array(im.resize((160,112),Image.Resampling.BOX),float)
    pixels = pixels.reshape(14,8,40,4,3).transpose(0,2,1,3,4).reshape(560,32,3)
    # Choose three inks per cell by minimizing residual colour error.
    delta = (pixels[:,:,None,:]*1.18 - rgb)*[1,1.15,0.95]
    cost = (delta**2).sum(axis=3)
    best = cost[:,:,0]
    codes = np.zeros_like(best,dtype=np.uint8)
    inks = []
    for code in range(1,4):
        ink = np.minimum(best[:,:,None],cost).sum(axis=1).argmin(axis=1)
        inks.append(ink.astype(np.uint8))
        new = cost[np.arange(560),:,ink]
        codes[new<best] = code
        best = np.minimum(best,new)
    bitmap = codes.reshape(-1,4) @ np.array([64,16,4,1],np.uint8)
    return bitmap.tobytes() + (inks[0]*16+inks[1]).tobytes() + inks[2].tobytes()

Path('data/rooms.bin').write_bytes(b''.join(map(picture,rooms)))
