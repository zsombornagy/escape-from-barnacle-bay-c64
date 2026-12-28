/* Room transitions and arrival coordinates, including the island trail. */
static u8 arm,distance;
static void mapPosition(void){
    const u8 *point=routes[arm]+2*distance;
    hx=point[0];hy=point[1];
}
static void visit(u8 id){
    static const u8 start[]={56,8,66,15,8,33};
    static u8 origin,exitX,exitY;
    if(id==ISLAND){exitX=hx;exitY=hy;}
    hx=start[id];hy=bottoms[id]-6;
    if(id==ISLAND){
        origin=room;
        arm=room==DOCK?1:room==WOODS?2:0;
        distance=lengths[arm];
        mapPosition();
    }
    if(room==ISLAND){
        room=origin;
        if(id==origin){hx=exitX;hy=exitY;}
    }
    if(id==BEACH && room==DOCK){hx=150;hy=102;}
    if(id==BEACH && room==WOODS){hx=102;hy=81;}
    /* One row inside the tavern door, facing Hardtack. */
    if(id==PUB){hx=spots[OUT].x;hy=spots[OUT].y+1;}
    if(id==DOCK && room==PUB) hx=29;
    if(id==DOCK && room==SHOP) hx=85;
    room=id;
    left=id==ISLAND?arm!=0:id==PUB || hx>100;
    song=id==ISLAND?0:id+1;
    picture(id);
    mapPose=NONE;
    updateObjects();
}
