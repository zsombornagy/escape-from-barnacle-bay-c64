/* Resolve walking destinations, obstacle detours and interaction on arrival. */
static void arrive(void){
    moving=0;
    if(target==WATER && verb==USE && item==ROD){castRod();return;}
    if(target!=END){
        left=hx>=spots[target].l+((spots[target].r-spots[target].l)>>1);
        if(verb!=WALK || spots[target].verb==GO){
            interact();
            run(target,verb,item);
            return;
        }
    }
    resetVerb();
    draw();
}
/* Barnaby and his log reach the back edge of the walkable floor.
   Leave room for the wide hat and a strip of ground in front. */
enum { LOG_LEFT=78, LOG_RIGHT=115, LOG_FRONT=102 };
/* Feet use double pixels horizontally. The web game walks 60 pixels/s. */
static u8 pace;
static void walk(void){
    u8 x=dx,y=dy;
    pace+=30;
    if(pace<(PAL_FLAG?50:60)) return;
    pace-=PAL_FLAG?50:60;
    if(room==ISLAND){
        u8 oldX=hx;
        if(!distance) arm=dx;
        if(arm!=dx || distance>dy) --distance;
        else if(distance<dy) ++distance;
        mapPosition();
        if(oldX!=hx) left=hx<oldX;
        ++stride;
        if(arm==dx && distance==dy) arrive();
        else sprites();
        return;
    }
    /* Walk around the crab's feet. Keep the final destination so that
       changing direction halfway through a detour needs no route queue. */
    if(room==BEACH && !gone){
        if(hx>65 && hx<85){
            if(hy<=91 && dy>91) y=91;
            if(hy>=104 && dy<104) y=104;
            if(y!=dy && dx>65 && dx<85) x=hx<75?65:85;
        } else {
            u8 crossing=hx<=65 ? dx>65 : dx<85;
            if(crossing){
                if(dy>91 && dy<104) y=hy<98?91:104;
                if(hy<=91){
                    if(hy==91 && y>91) x=hx;
                } else if(hy>=104){
                    if(hy==104 && y<104) x=hx;
                } else x=hx;
            }
        }
    }
    if(room==WOODS && ((hx>LOG_LEFT && hx<LOG_RIGHT) ||
                       (hx<=LOG_LEFT && dx>LOG_LEFT) ||
                       (hx>=LOG_RIGHT && dx<LOG_RIGHT))){
        if(y<LOG_FRONT) y=LOG_FRONT;
        if(hy<LOG_FRONT && (hx==LOG_LEFT || hx==LOG_RIGHT)) x=hx;
    }
    if(hx!=x){left=hx>x;hx+=left?-1:1;}
    if(hy!=y) hy+=hy>y?-1:1;
    if(++stride==24) stride=0;
    if(hx==dx && hy==dy) arrive();
    else sprites();
}
/* On the island dx and dy are the destination branch and its offset
   from the fork. Only an explicit hotspot click enters another room. */
static void mapGoal(void){
    unsigned best=65535u,cost;
    u8 branch,n,x,y;
    const u8 *p;
    if(target!=END){
        dx=target-MAP_BEACH;
        dy=lengths[dx];
        return;
    }
    for(branch=0;branch<3;++branch){
        p=routes[branch];
        for(n=0;n<=lengths[branch];++n){
            x=*p++;y=*p++;
            cost=roadX[cx>x?cx-x:x-cx]+roadY[cy>y?cy-y:y-cy];
            if(cost<best){best=cost;dx=branch;dy=n;}
        }
    }
}
static void sceneClick(void){
    target=hover<END?hover:END;
    if(room==ISLAND) mapGoal();
    else if(target==END){
        resetVerb();sentence();
        dx=cx<6?6:cx>154?154:cx;
        dy=cy<floors[room]?floors[room]:cy>bottoms[room]?bottoms[room]:cy;
    } else {
        dx=spots[target].x;dy=spots[target].y;
        if(verb==EXAMINE){arrive();return;}
    }
    if(room==BEACH && !gone && dx>65 && dx<85 && dy>91 && dy<104)
        dy=dy<98?91:104;
    if(room==WOODS && dx>LOG_LEFT && dx<LOG_RIGHT && dy<LOG_FRONT)
        dy=LOG_FRONT;
    moving=1;stride=pace=0;
}
