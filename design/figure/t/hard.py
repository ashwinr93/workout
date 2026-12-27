src=open(__import__('os').environ['FIG']+'/t/render.py').read(); exec(src[:src.index("if __name__=='__main__'")])
def rot_(ax,d): x,y,z=ax; K_=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); t=np.radians(d); return np.eye(3)+np.sin(t)*K_+(1-np.cos(t))*K_@K_
def go(kind,cams):
    F=FR['rdl']['f'][40]; D=rotations(F['R'],None); P=fk(D,np.zeros(3)); P=P+np.array([-P[IDX['foot.R']][0],FL+AY-P[IDX['foot.R']][1],0])
    if kind=='press':
        for s,sg in(('.R',1),('.L',-1)):
            G_=rot_(np.array([1.,0,0]),-30*sg)                       # the collarbone and blade take their share of a raised arm
            D['clavicle'+s]=rot_(np.array([1.,0,0]),-22*sg)@D['clavicle'+s]; P=fk(D,P[IDX['root']]); sh=P[IDX['upperarm01'+s]]; arm_to(D,P,s,sh+np.array([2,50,4*sg]),pole=np.array([.2,0,sg])); D['shoulder01'+s]=slerp(D['clavicle'+s],D['upperarm01'+s],.5)
            P=fk(D,P[IDX['root']]); set_hand(D,s,(0,.8,0.05*sg),(1,0,0)); settle(D,P,s); curlset(D,s,62,88,52,30)
        g=(['reardelts','upperback'],['forearms'],{}); GRP['reardelts']=['deltF','deltM','deltR']; GRP['forearms']=['triLong','triLat','triMed']; P=fk(D,P[IDX['root']]); pr=[('db',palm(D,P,s),(0,0,1)) for s in('.R','.L')]
    else:   # half kneeling, back foot up behind: front leg right, back knee on the floor, heel to buttock
        hip=P[IDX['root']].copy(); P=P+np.array([0,-(hip[1]-(FL+52)),0]); ank=P[IDX['foot.R']].copy(); leg_to(D,P,'.R',np.array([P[IDX['upperleg01.R']][0]+42,FL+AY,12.])); P=fk(D,P[IDX['root']])
        H=P[IDX['upperleg01.L']]; kn=np.array([H[0]-14,FL+6,-10.]); a=P[IDX['lowerleg01.L']]-H; X_=aim(np.eye(3),a,kn-H)
        for b in('upperleg01','upperleg02'): D[b+'.L']=X_@D[b+'.L']
        P=fk(D,P[IDX['root']]); kn=P[IDX['lowerleg01.L']]; a=P[IDX['foot.L']]-kn; X_=aim(np.eye(3),a,np.array([-.32,1.,0])) if True else 0
        for b in('lowerleg01','lowerleg02','foot'): D[b+'.L']=rot_(np.array([0,0,1.]),-162)@D[b+'.L']
        P=fk(D,P[IDX['root']]); P=P-np.array([15,0,0]); g=(['quads'],[],{'side':-1}); pr=[]
    set_base(deform(D,P)); o=build(); o.data.materials.clear(); o.data.materials.append(M); paint(o,g[0],g[1],**g[2]); eyes(D,P,eye); ob=make(pr,iron,chrome,pad)
    for i,c in enumerate(cams): camera(*c); shot(f'{S}out/h-{kind}-{i}.png')
    for q in[o]+ob: bpy.data.objects.remove(q)
go('press',[((0,38,0),30,5,690),((0,38,0),160,5,690)])
