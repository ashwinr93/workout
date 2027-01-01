# The couch stretch's hip flexors and back glute, each on its own (moves.py reads this file; names start with co_). The scan's hip flexors run on as a thread down the thigh: here they are one calm patch over the front of the back hip; the glute is the back leg's alone.
CO_RED={}
def co_red(o,k):
    if k not in CO_RED:
        st=lambda x,a,b:(lambda x:x*x*(3-2*x))(np.clip((x-a)/(b-a),0,1)); h=head('upperleg01.R'); x=st(bulk([k]),.3,.6)*(_H[:,2]>0)
        if k=='hipflexors': x=x*st(_H[:,1],h[1]-3.,h[1]+1.)*st(_H[:,2],h[2]-2.,h[2]+1.)
        n,lo,hi=dict(hipflexors=(22,.24,.52),gmax=(34,.3,.6))[k]
        for _ in range(n): x=.35*x+.65*nbf(x)
        x=st(x,lo,hi)
        for _ in range(4): x=.35*x+.65*nbf(x)
        CO_RED[k]=x.astype('f4')
    x=CO_RED[k]
    for n in('main','bulk','tendon'): v=np.empty(NV,'f4'); q=o.data.attributes[n].data; q.foreach_get('value',v); q.foreach_set('value',(x if n!='tendon' else v*(1-np.clip(x*4,0,1))).astype('f4'))
