"""Generate one index per possible beach sprite row and a dictionary of 24-bit keep masks."""
from pipeline.contracts import require
from pathlib import Path

def palm_center(y):
    return 132-max(0,y-57)**2//340

def foreground(x,y):
    # The trunk's black edge belongs to the tree. Leave the space below the sign clear.
    return (31<=y<=109 and abs(x-palm_center(y))<=2 or
            143<=x<=156 and 80<=y<=87 or
            145<=x<=155 and y==88 or
            x==153 and 89<=y<=105)

if __name__=='__main__':
    masks=[]
    rows=bytearray()
    # Feet range from y=78 to 109 behind the palm. Sprite top is feet minus 41.
    # Pad the column stride to 74, including the last visible row.
    for hx in range(117,155):
        for y in range(37,111):
            mask=0
            for x in range(hx-6,hx+6):
                mask=(mask<<2) | (0 if foreground(x,y) else 3)
            if mask not in masks: masks.append(mask)
            rows.append(masks.index(mask))
    require(len(masks)<=256, f"depth.py: {len(masks)} masks, maximum 256")
    Path('data/depth.bin').write_bytes(rows + b''.join(
        bytes((mask>>shift)&255 for mask in masks).ljust(256,b'\0') for shift in (16,8,0)))
