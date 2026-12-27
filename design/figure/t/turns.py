# turns.py: b.sh turns.py: how far the bridge turns his pelvis and thigh from standing, for lengths.mjs. Writes data/bridge-turns.json: per step 0 (down) to 40 (up).
exec(open(__import__('os').environ['FIG']+'/t/render.py').read().split("\nif __name__=='__main__'")[0])
N0=rotations(stand(),None); B=('root','upperleg01.R','lowerleg01.R'); out=[]
for k in range(0,41,4): D,P,_=pose('bridge',k/40); out.append({b:(D[b]@N0[b].T).round(5).tolist() for b in B})
json.dump(out,open(S+'data/bridge-turns.json','w')); f=lambda r:np.degrees(np.arctan2(-np.array(r)[0][1],np.array(r)[1][1])).round(1)
print('LOG turns pelvis',[f(q[B[0]]) for q in out],'thigh',[f(q[B[1]]) for q in out])
pit=lambda R:round(float(np.degrees(np.arctan2(-R[0,1],R[1,1]))),1); J=lambda b:P[IDX[b+'.R']]
for u in(0,.5,1):
    D,P,_=pose('toohigh',u); X=deform(D,P); a,b,c=[J(q)*np.array([1,1,0]) for q in('upperarm01','upperleg01','lowerleg01')]; l=lambda *n:round(float(X[np.isin(np.argmax(WB,1),[i for m,i in IDX.items() if m.startswith(n)])][:,1].min()-FL),1); t=unit(c-a); off=(b-a)-((b-a)@t)*t
    print('LOG too high',u,'shoulder-hip-knee',np.degrees(np.arccos(unit(a-b)@unit(c-b))).round(1),'hip above the straight line cm',round(float(off[1]),1),'low back bend',round(pit(D['spine03'])-pit(D['root']),1),'chest to pelvis',round(pit(D['spine01'])-pit(D['root']),1),'head',l('head'),'back',l('spine01','spine02','spine03','shoulder'),'feet',l('foot'),'elbow',l('upperarm','lowerarm'))
# the squats: the same for his pelvis, thigh and shin, 0 stood to 40 at the bottom. Writes data/squat-turns.json
sq={}
for ex in SQUATS:
    sq[ex]=[]
    for k in range(0,41,4): D,P,_=pose(ex,k/40); sq[ex].append({b:(D[b]@N0[b].T).round(5).tolist() for b in B})
    print('LOG turns',ex,'pelvis',[f(q[B[0]]) for q in sq[ex]],'thigh',[f(q[B[1]]) for q in sq[ex]],'shin',[f(q[B[2]]) for q in sq[ex]])
json.dump(sq,open(S+'data/squat-turns.json','w'))
