/* Hit testing uses disjoint ranges for room objects, verbs and inventory slots. */
enum { GIVE, PICK, USE, UNCORK, EXAMINE, SHOVE, CLOSE, SPEAK, WALK };
#define BUTTON 40
#define POCKET 50
static char *labels[]={"give","pick up","use","open","look at","push","close","talk to","walk to"};
static const u8 columns[]={0,6,14};
static const u8 floors[]={78,83,91,91,86,40}, bottoms[]={116,100,116,116,116,77};
static u8 cx=80,cy=56,hx,hy,dx,dy,left,stride,moving;
static u8 drawAt[8],lastY[8];
static u8 verb=WALK,chosen,item,hover=NONE,slots[ITEM_COUNT],pocketRow;

static u8 hit(void){
    u8 i,r;
    const Spot *s;
    if(mode==BATTLE || mode==CHAT){
        if(cy<128) return NONE;
        r=(cy-120)>>3;
        for(i=0;i<count;i++) if(r>=drawAt[i] && r<lastY[i]) return i;
        return NONE;
    }
    if(room==ISLAND && cy>=120) return NONE;
    if(cy<120){
        for(i=first[room],s=spots+i;i<first[room+1];i++,s++){
            if(cx>=s->l && cx<=s->r && cy>=s->t && cy<=s->b){
                /* The rod passes above the barrel, then down its right side. */
                if(i==POLE && cy>=spots[BARREL].t && cx<106) continue;
                if(!hidden(i)) return i;
            }
        }
    } else if(cx<84){
        if(cy>=156){
            r=(cy-156)>>4;
            return BUTTON+r*3+(cx<22?0:cx<54?1:2);
        }
    } else {
        r=(cy-120)>>3;
        if(r>=pocketRow){
            i=(r-pocketRow)*2+(cx>=122);
            if(i<ITEM_COUNT && slots[i]) return POCKET+slots[i];
        }
    }
    return NONE;
}
