exec(open(__import__('os').environ['FIG']+'/t/look.py').read())
exec(open(S+'t/pose.py').read())
studio(size=(int(os.environ.get('PX',565)),int(os.environ.get('PX',565))*520//565),samples=int(os.environ.get('SPP',24)),world=.42,floor=FL); SK=os.environ.get('LOOK')=='skin'; M=body_mat(base='#c58f70',relief=.0,skin=.35,rough=.48) if SK else body_mat(); lights(.92)
iron=mat_principled('iron',hexc('#2b2f34'),.45,.0,.5); chrome=mat_principled('chrome',hexc('#9aa1a8'),.28,1.); cloth=mat_principled('cloth',hexc('#a9b0ba'),.9,0,.1); pad=mat_principled('pad',hexc('#4a5057'),.6); eye=mat_principled('eye',hexc('#b3b7bc'),.4)
def run(ex,k,cams,mains,helps,name,**kw):
    D,P,pr=pose(ex,FR[ex]['f'][k]); set_base(deform(D,P)); o=build(); o.data.materials.clear(); o.data.materials.append(M); paint(o,mains,helps,**kw); eyes(D,P,eye); ob=make(pr,iron,chrome,pad)
    for i,c in enumerate(cams): camera(*c); shot(f'{S}out/{BODY[0]}-{name}-{i}.png')
    for q in[o]+ob: bpy.data.objects.remove(q)
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=0
if SK:      # eyes: white, iris, pupil by how far forward each point lies
    for o_,v_ in EY:
        ce=v_.mean(0); r=np.linalg.norm(v_-ce,axis=1); an=np.degrees(np.arccos(np.clip((v_-ce)[:,0]/r,-1,1))); a_=o_.data.attributes.new('an','FLOAT','POINT'); a_.data.foreach_set('value',an.astype('f4'))
    n_=eye.node_tree; at_=n_.nodes.new('ShaderNodeAttribute'); at_.attribute_name='an'; rp=n_.nodes.new('ShaderNodeValToRGB'); mp=n_.nodes.new('ShaderNodeMath'); mp.operation='DIVIDE'; mp.inputs[1].default_value=90; n_.links.new(at_.outputs['Fac'],mp.inputs[0]); n_.links.new(mp.outputs[0],rp.inputs['Fac']); e_=rp.color_ramp.elements; e_[0].position=.0; e_[0].color=(.01,.01,.01,1); e_[1].position=1; e_[1].color=(.75,.73,.7,1)
    for p_,c_ in((.13,(.01,.01,.01,1)),(.15,(.10,.05,.025,1)),(.30,(.06,.03,.015,1)),(.34,(.75,.73,.7,1))): q_=e_.new(p_); q_.color=c_
    n_.links.new(rp.outputs['Color'],n_.nodes['Principled BSDF'].inputs['Base Color'])
set_base(RESTB); o=build(); bpy.data.objects.remove(o)   # neutral-figure mask read at rest
G=(['quads','glutes'],['adductors','hams','upperback']); H_=(['hams','gmax'],['adductors','lowerback','forearms']); R_=(['lats','upperback'],['biceps','reardelts','forearms'])
CAMS={'g':((2,3,0),40,5,530),'gb':((0,-20,0),150,6,430),'r':((8,3,0),118,8,530),'s':((14,-34,0),132,24,440),'sf':((14,-30,0),62,10,440)}
SET={'g':('gobletsquat',G,{}),'gb':('gobletsquat',G,{}),'r':('rdl',H_,{}),'s':('sarow',R_,dict(side=1,hside=1)),'sf':('sarow',R_,dict(side=1,hside=1))}
CAMS.update({'b':((-24,-52,0),62,16,400),'c':((2,-32,0),58,12,520),'bx':((-22,-58,0),90,2,400),'cx':((2,-32,0),90,2,480)})
SET.update({'bx':('bridge',(['gmax'],['hams']),{}),'cx':('couch',(['quads','hipflexors'],[]),dict(side=1)),'b':('bridge',(['gmax'],['hams']),{}),'c':('couch',(['quads','hipflexors'],[]),dict(side=1))})
CAMS.update({'b':((-22,-50,0),76,8,400),'ci':((-4,-12,0),58,10,640),'rf':((8,3,0),52,10,530)}); SET.update({'ci':('couchin',(['quads','hipflexors'],[]),dict(side=1)),'rf':SET['r'],'rx':('rounded',H_,{}),'ca':('arched',(['quads','hipflexors'],[]),dict(side=1))}); SET['cl']=('lowered',(['quads','hipflexors'],[]),dict(side=1)); CAMS.update({'rx':CAMS['r'],'ca':CAMS['c'],'cl':CAMS['c']}); CAMS['cu']=CAMS['ci']; SET['cu']=('couchup',(['quads','hipflexors'],[]),dict(side=1))
SET.update({'rs':('slumped',H_,{}),'rw':('strayed',H_,{})}); CAMS.update({'rs':CAMS['r'],'rw':CAMS['r']})
SET.update({k:(q,(['gmax','hams','adductors'],[]),{}) for k,q in(('u','sumodl'),('uf','sumofeet'),('ut','sumotake'),('us','sumoset'),('ul','sumolift'),('ux','sumofault'))}); CAMS.update({k:((0,-6,0),40,8,560) for k in('u','uf','ut','us','ul','ux')})
SET.update({k:(k,(['quads','gmax'],[]),dict(side=1)) for k in('splitsquat','ssstep','ssnarrow','sshands','ssknee')}); CAMS.update({k:((-20,-2,0),90,4,550) for k in('splitsquat','ssstep','ssnarrow','sshands','ssknee')})      # the split squat (split.py): its red is the front leg's
SET['bh']=('toohigh',(['gmax'],['hams']),{}); CAMS['bh']=CAMS['b']; SET.update({k:(q,(['gmax'],['hams']),{}) for k,q in(('bs','bridgesit'),('bf','bridgefeet'),('bl','bridgelift'),('bt','bridgetowel'))}); CAMS.update({k:CAMS['b'] for k in('bs','bf','bl','bt')})
SET.update({k:(q,(['quads','hipflexors'],[]),dict(side=1)) for k,q in(('ct','couchtuck'),('ch','couchhold'),('cs','couchstand'))}); CAMS.update({k:CAMS['c'] for k in('ct','ch','cs')})
SET.update({k:(q,(['lats','upperback'],[]),dict(side=1)) for k,q in(('w','sarow'),('wo','rowon'),('wf','rowfoot'),('wt','twisted'))}); CAMS.update({k:CAMS['s'] for k in('w','wo','wf','wt')})      # the one-arm row's lesson
SET.update({k:(q,(['chest','triceps'],[]),{}) for k,q in(('p','press'),('pl','presslift'),('pt','presstake'),('ps','presssit'),('pf','flared'),('pb','bounced'))}); CAMS.update({k:((-15,-45,0),60,20,450) for k in('p','pl','pt','ps','pf','pb')})      # the floor press
SET.update({k:(q,(['abs'],[]),{}) for k,q in(('da','buga'),('db','bugb'),('df','bugfeet'),('ds','bugsit'))}); CAMS.update({k:((-20,-45,0),65,24,560) for k in('da','db','df','ds')})      # the dead bug
SET.update({k:(q,([m],[]),{}) for k,q,m in(('gb','gb','gmax'),('gbh','gbhigh','gmax'),('gbs','gbsit','gmax'),('gba','gbarms','gmax'),('gbf','gbfeet','gmax'),('gbk','gbwalk','gmax'),('gbw','gbfar','hams'))}); CAMS.update({k:CAMS['b'] for k in('gb','gbh','gbs','gba','gbf','gbk','gbw')})      # the bridge without a weight
SET.update({k:(q,(['quads','gmax'],[]),{}) for k,q in(('q','boxsquat'),('qd','boxsquatdb'),('qp','boxstep'),('qe','boxstepdb'),('qh','boxseat'),('qc','boxcave'),('v','gobletsquat'),('vu','gobletup'),('vc','gobletcave'))}); CAMS.update({k:((-22,3,0),90,3,510) for k in('q','qd','qp','qe','qh','qc','v','vu','vc')})      # the box squat's and the goblet squat's
SET.update({k:(k,(['chest','triceps'],[]),{}) for k in WPU_ALL}); CAMS.update({k:((36,-4,0),84,4,560) for k in WPU_ALL}); SET['wpufront']=('wpurepe',(['frontdelts'],[]),{}); CAMS['wpufront']=CAMS['wpurep']      # the wall push-up (wallpushup.py)
SET.update({k:(k,(['chest','triceps'],[]),{}) for k in FPU_ALL}); SET['fpufront']=('fpurep',(['frontdelts'],[]),{}); CAMS.update({k:((73,-52,0),90,3,480) for k in(*FPU_ALL,'fpufront')})      # the push-up (floorpush.py)
SET.update({k:(k,(['chest','triceps'],[]),{}) for k in('iupush','iulow','iuflare','iusag','iurise','iuwalk','iuwide','iuon')}); CAMS.update({k:((64,-10,0),84,5,480) for k in('iupush','iulow','iuflare','iusag','iurise','iuwalk','iuwide','iuon')}); SET['iufront']=('iupush',(['frontdelts'],[]),{}); CAMS['iufront']=((64,-10,0),84,5,480)      # the incline push-up (pushup.py); 'iufront' is its 'iupush' with the fronts of the shoulders in red
SET.update({k:(q,(m,[]),{}) for k,q,m in(('ya','birda',['lowerback','gmax']),('yb','birdb',['lowerback','gmax']),('yo','birdon',['lowerback','gmax']),('ys','birdsag',['lowerback','gmax']),('yc','birdbrace',['abs']),('yf','birdb',['gmax','shoulders','abs']))}); CAMS.update({k:((8,-50,0),90,4,620) for k in('ya','yb','yo','ys','yc','yf')})      # the bird dog
SET.update({k:(k,(['abs','kpobl'],[]),{}) for k in PK_ALL}); SET['pkfeel']=('pktapa',(['abs','kpobl','shoulders'],[]),{}); CAMS.update({k:((66,-32,0),90,6,680) for k in(*PK_ALL,'pkfeel')})      # the plank with shoulder taps (planktaps.py)
SET.update({k:(k,(['lowerback','upperback'],[]),{}) for k in('cccurl','ccsit','ccthrow','ccpad','ccfist')}); SET['ccset']=('ccset',(['abs'],[]),{}); CAMS.update({k:((2,-50,0),90,4,430) for k in('cccurl','ccsit','ccthrow','ccpad','ccfist','ccset')})      # cat-cow (catcow.py)
SET.update({k:(q,(m,[]),{}) for k,q,m in(('ippress','ippress',['upperchest']),('ipchest','ippress',['chest']),('ipfront','ippress',['frontdelts']),*((k,k,['upperchest']) for k in('ipsit','ipturn','ipstep','ipsqueeze','ipflare','ipbounce')))}); CAMS.update({k:((-10,-15,0),56,18,560) for k in('ippress','ipchest','ipfront','ipsit','ipturn','ipstep','ipsqueeze','ipflare','ipbounce')})      # the incline press (incline.py): its red is the upper chest, or with 'ipchest' the whole chest and with 'ipfront' the fronts of the shoulders
SET.update({k:(k,(['upperback'],[]),{}) for k in('tnthread','tnturn','tndrift','tndriftu')}); CAMS.update({k:((14,-45,0),40,18,500) for k in('tnthread','tnturn','tndrift','tndriftu')})      # thread the needle (needle.py)
SET.update({k:(k,(['glutes','adductors'],[]),{}) for k in HN_ALL}); CAMS.update({k:((20,-55,0),0,20,440) for k in HN_ALL})      # the hip swivels (hip.py)
SET.update({k:(k,(['sidedelts','reardelts'],[]),{}) for k in('acgo','acgrow','acraise','acpalms','acshrug','acbig','acbigup')}); CAMS.update({k:((0,-2,0),38,8,600) for k in('acgo','acgrow','acraise','acpalms','acshrug','acbig','acbigup')})      # arm circles (arms.py)
SET.update({k:(k,(['quads','gmax'],[]),dict(side=1)) for k in('rldown','rlturn','rlhands','rlcave')}); CAMS.update({k:((-20,-2,0),65,6,570) for k in('rldown','rlturn','rlhands','rlcave')})      # the reverse lunge with a twist (lunge.py): its red is the front leg's
SET.update({k:(k,(['reardelts'],[]),dict(side=1)) for k in ('xbstand','xbraise','xbtake','xbpull','xbinto','xbhold','xbroll','xbshrug')}); CAMS.update({k:((8,-2,0),35,6,600) for k in ('xbstand','xbraise','xbtake','xbpull','xbinto','xbhold','xbroll','xbshrug')})      # the cross-body shoulder stretch (cross.py)
SET.update({k:(k,(['wcgas'],[]),dict(side=1)) for k in('wcstep','wclean','wchold','wcbob','wchands')}); CAMS.update({k:((42,-2,0),115,5,575) for k in('wcstep','wclean','wchold','wcbob','wchands')})      # the wall calf stretch (calf.py): its red is the back leg's
SET.update({k:(k,(['lhhams'],[]),dict(side=1)) for k in('lhslide','lhup','lhlong','lhhold','lhbob','lhinto','lhrest')}); CAMS.update({k:((4,-40,0),60,14,510) for k in('lhslide','lhup','lhlong','lhhold','lhbob','lhinto','lhrest')})      # the lying hamstring stretch (lying.py): its red is the raised leg's
SET.update({k:(k,(['glutes'],[]),dict(side=1)) for k in PG_ALL}); CAMS.update({k:((0,-50,0),58,16,520) for k in PG_ALL})      # pigeon pose (pigeon.py)
SET.update({k:(k,(['lats','upperback'],[]),{}) for k in('crrow','crheave')}); CAMS.update({k:((8,-18,0),122,22,500) for k in('crrow','crheave')})      # the chest-supported row (csrow.py)
SET.update({k:(k,(['kpobl'],[]),dict(side=-1)) for k in KP_ALL}); CAMS.update({k:((0,-55,-2),0,10,420) for k in KP_ALL})      # the kneeling side plank (plank.py): its red is on the side nearest the mat, his left
SET.update({k:(k,(['reardelts','upperback'],[]),{}) for k in('yty','ytt','ytw','ytshrug','ytset')}); CAMS.update({k:((14,-9,-10),150,45,560) for k in('yty','ytt','ytw','ytshrug','ytset')})      # the Y-T-W raises (ytw.py)
SET.update({k:(k,(['biceps','forearms'],[]),{}) for k in HC_ALL}); CAMS.update({k:((4,-20,0),50,12,560) for k in HC_ALL})      # the incline hammer curl (hammercurl.py)
SO_ALL=('sopress','soarch','sobrace','soelbows','solay','sokick'); SET.update({k:(k,(['shoulders'],[]),{}) for k in SO_ALL}); SET['sofeel']=('sopress',(['shoulders','triceps'],[]),{}); CAMS.update({k:((4,8,0),40,10,640) for k in(*SO_ALL,'sofeel')})      # the seated overhead press (seatedohp.py): its red is the shoulders, and with 'sofeel' the backs of the arms too
SET.update({k:(k,(['triceps'],[]),{}) for k in TR_ALL}); CAMS.update({k:((-20,-40,0),60,20,450) for k in TR_ALL})      # the floor triceps extension (triceps.py)
WS_ALL=('wsrep','wsstand','wsflat','wsroll','wsshrug','wsfix'); SET.update({k:(k,(['shoulders'],[]),{}) for k in WS_ALL}); CAMS.update({k:((8,2,0),125,8,600) for k in WS_ALL})      # the wall slide (wallslide.py): its red is the shoulders
SET.update({k:(k,(['calves'],[]),{}) for k in CZ_ALL}); CAMS.update({k:((-20,9,0),116,8,590) for k in CZ_ALL+('czgas',)}); SET['czgas']=('czrise',(['wcgas'],[]),{})      # the standing calf raise (calfraise.py)
SET.update({k:(k,(['reardelts','upperback'],[]),{}) for k in('fqpull','fqhinge','fqpast')}); CAMS.update({k:((12,5,0),40,25,560) for k in('fqpull','fqhinge','fqpast')})      # the bent-over face pull (facepull.py)
SET.update({k:(k,(['reardelts','upperback'],[]),dict(side=1)) for k in('xrturn','xrshrug','xrlie','xrtuck','xrbend')}); CAMS.update({k:((0,-55,0),20,22,400) for k in('xrturn','xrshrug','xrlie','xrtuck','xrbend')})      # the side-lying external rotation (extrot.py): one arm works, the right
SET.update({k:(k,(['quads','gmax'],[]),dict(side=-1 if k=='dlother' else 1)) for k in DL_ALL}); CAMS.update({k:((-30,-2,0),50,8,570) for k in DL_ALL})      # the reverse lunge with dumbbells (dbrevlunge.py): its red is the front leg's, whichever that is
SET.update({k:(k,(['quads','gmax'],[]),dict(side=1)) for k in EP_ALL}); CAMS.update({k:((-4,-2,0),60,10,600) for k in EP_ALL})      # the step-up (stepup.py): its red is that of the leg on the step
SET.update({k:(k,(['gmax'],[]),dict(side=-1 if k=='sbother' else 1)) for k in SB_ALL}); CAMS.update({k:((-20,-46,0),70,9,440) for k in SB_ALL})      # the single-leg bridge (slbridge.py): its red is the glute of the leg on the floor
SET.update({k:(k,(['scobl','forearms'],[]),{}) for k in SC_ALL}); CAMS.update({k:((0,3,8),24,8,590) for k in SC_ALL})      # the suitcase carry (suitcase.py): its red is the side of his waist away from the dumbbell and the forearm that grips it (sc_red)
SET.update({k:(k,(['tbshin'],[]),{}) for k in TB_ALL}); CAMS.update({k:((-8,-14,0),70,8,500) for k in TB_ALL})      # tibialis raises (tibraise.py)
SET.update({k:(k,(['adductors'],[]),dict(side=1)) for k in CG_ALL}); CAMS.update({k:((0,-45,0),0,10,430) for k in CG_ALL})      # the Copenhagen plank (copenhagen.py): its red is the inside of the top thigh
SET.update({k:(k,(['bqquads','gmax'],[]),{}) for k in BQ_ALL}); CAMS.update({k:((-14,-3,0),58,5,555) for k in BQ_ALL})      # the bodyweight squat (bwsquat.py)
SET.update({k:(k,(['lats'],[]),{}) for k in BP_ALL}); CAMS.update({k:((22,-6,0),128,14,560) for k in BP_ALL})      # the kneeling band pulldown (bandpulldown.py)
SET.update({k:(k,(['calves','shoulders'],[]),{}) for k in LJ_ALL}); CAMS.update({k:((0,25,6),0,5,630) for k in LJ_ALL})      # the low-impact jacks (lowjacks.py)
SET.update({k:(k,(['lats','upperback'],[]),{}) for k in BR_ALL}); CAMS.update({k:((34,-28,0),112,20,560) for k in BR_ALL})      # the band seated row (bandrow.py)
SET.update({k:(k,(['reardelts','upperback'],[]),{}) for k in BAP_ALL}); CAMS.update({k:((6,14,0),150,20,560) for k in BAP_ALL})      # the band pull-apart (pullapart.py)
SET.update({k:(k,(['abs'],[]),{}) for k in CQ_ALL}); CAMS.update({k:((-30,-62,0),90,8,560) for k in CQ_ALL})      # the curl-up (curlup.py)
SET.update({k:(k,(['chest'],[]),{}) for k in DW_ALL}); CAMS.update({k:((8,-8,0),20,10,640) for k in DW_ALL})      # the doorway chest stretch (doorway.py)
SET.update({k:(k,(['lats','upperback'],[]),{}) for k in TW_ALL}); CAMS.update({k:((22,-42,0),112,2,600) for k in TW_ALL})      # the table row (tablerow.py)
SET.update({k:(k,(['gmax','hams','lowerback'],[]),{}) for k in DLB_ALL}); CAMS.update({k:((-4,-8,0),120,8,620) for k in DLB_ALL})      # the barbell deadlift (deadlift.py)
SET.update({k:(k,(['lats','upperback'],[]),{}) for k in BBRW_ALL}); SET['bbrwarm']=('bbrwarm',(['biceps'],[]),{}); CAMS.update({k:((8,-14,0),118,12,560) for k in BBRW_ALL})      # the barbell bent-over row (bbrow.py)
SET.update({k:(k,(['bqquads','gmax'],[]),{}) for k in BBSQ_ALL}); CAMS.update({k:((4,8,0),112,8,640) for k in BBSQ_ALL})      # the barbell back squat (bbsquat.py), in the bodyweight squat's red
SET.update({k:(k,(['lxquads'],[]),{}) for k in LX_ALL}); CAMS.update({k:((0,8,0),55,8,640) for k in LX_ALL})      # the leg extension (legext.py)
SET.update({k:(k,(['chest','triceps'],[]),{}) for k in BNP_ALL}); CAMS.update({k:((0,-22,0),50,24,640) for k in BNP_ALL})      # the barbell bench press (benchpress.py): the whole chest and the triceps
SET.update({k:(k,(['lchams'],[]),{}) for k in LC_ALL}); CAMS.update({k:((40,-8,0),100,0,600) for k in LC_ALL})      # the seated leg curl (legcurl.py)
SET.update({k:(k,(['shoulders','triceps'],[]),{}) for k in OBP_ALL}); SET['obpglute']=('obpsqueeze',(['gmax'],[]),{}); CAMS.update({k:((0,20,0),120,10,640) for k in(*OBP_ALL,'obpglute')})      # the barbell overhead press (ohp.py), in the seated press's red; for its Focus, his glutes
SET.update({k:(k,(['lats'],[]),{}) for k in LPD_ALL}); CAMS.update({k:((40,20,0),130,10,760) for k in LPD_ALL})      # the lat pulldown (latpulldown.py)
SET.update({k:(k,(['chest','triceps'],[]),{}) for k in CHP_ALL}); CAMS.update({k:((0,0,0),40,18,600) for k in CHP_ALL})      # the machine chest press (chestpress.py)
SET.update({k:(k,(['lats','upperback'],[]),{}) for k in CWR_ALL}); CAMS.update({k:((40,20,0),130,10,760) for k in CWR_ALL})      # the seated cable row (cablerow.py)
SET.update({k:(k,(['bqquads','gmax'],[]),{}) for k in LGP_ALL}); CAMS.update({k:((20,-5,0),60,14,430) for k in LGP_ALL})      # the leg press (legpress.py): the fronts of the thighs and the seat
SET.update({k:(q,(['bqquads','gmax'],[]),{}) for k,q in(('v','gobletsquat'),('vu','gobletup'),('vc','gobletcave'))})      # the goblet squat (goblet.py), in the bodyweight squat's red
SET.update({k:('sumodl',([m],[]),{}) for k,m in(('ug','gmax'),('ua','adductors'),('uh','hams'))}); CAMS.update({k:((0,-6,0),40,8,560) for k in('ug','ua','uh')})      # the sumo deadlift's muscles one at a time, as they are named
SET.update({k:(k,(['bqquads','gmax'],[]),{}) for k in BXS_ALL}); CAMS.update({k:((-14,-3,0),58,5,555) for k in BXS_ALL})      # the box squat (boxsq.py), in the same red
SET.update({k:(q,([m],[]),dict(side=1)) for k,q,m in(('kq','couchhold','quads'),('kh','couchhold','hipflexors'),('kg','couchtuck','gmax'))}); CAMS.update({k:CAMS['c'] for k in('kq','kh','kg')})      # the couch stretch's muscles one at a time, and the glute that tucks
SET.update({k:(k,(['chest','lats'],[]),{}) for k in PUL_ALL}); CAMS.update({k:((-45,-45,0),75,18,450) for k in PUL_ALL})      # the floor pullover (pullover.py)
SET.update({k:(k,(['lhhams'],[]),dict(side=1)) for k in HMD_ALL}); CAMS.update({k:((20,-45,0),65,16,560) for k in HMD_ALL})      # the doorway hamstring stretch (hamstring.py): its red is the raised leg's, in the lying one's
def mixF(ex,k):
    if ex in MOVES: return k/40
    k0=int(k); f=k-k0; a=FR[ex]['f'][k0]; 
    if f<1e-6: return a
    b=FR[ex]['f'][min(40,k0+1)]; return dict(R={q:slerp(np.array(a['R'][q]),np.array(b['R'][q]),f) for q in a['R']},P={q:((1-f)*np.array(a['P'][q])+f*np.array(b['P'][q])) for q in a['P']})
def one(key,k,path,cam=None):
    ex,g,kw=SET[key]; D,P,pr=pose(ex,mixF(ex,k)); set_base(deform(D,P)); o=build(); o.data.materials.clear(); o.data.materials.append(M); paint(o,*g,**kw); eyes(D,P,eye); ob=make(pr,iron,chrome,pad); camera(*(cam or CAMS[key])); shot(path)
    for q in[o]+ob: bpy.data.meshes.remove(q.data)
TCS_ALL=('tcsstand','tcsraise','tcsfold','tcstake','tcspull','tcshold','tcsribs','tcsshrug','tcsinto'); SET.update({k:(k,(['triceps'],[]),dict(side=1)) for k in TCS_ALL}); CAMS.update({k:((6,66,-5),55,6,385) for k in TCS_ALL})      # the overhead triceps stretch (tricepsstretch.py): its red is that of the arm that is stretched
SET.update({k:(k,(['hams'],[]),{}) for k in NRD_ALL}); CAMS.update({k:((20,-30,0),100,10,680) for k in NRD_ALL})      # the Nordic hamstring curl (nordic.py)
if __name__=='__main__':
    a=sys.argv[-1].split(',')
    if a[0]=='film':        # film,<key>,<from>,<to>,<n>,<part>,<parts>
        import time; k,lo,hi,n,pt,pts=a[1],float(a[2]),float(a[3]),int(a[4]),int(a[5]),int(a[6]); os.makedirs(f'{S}out/film-{BODY[0]}-{k}',exist_ok=True); t=time.time()
        for i in range(pt,n,pts):
            p=f'{S}out/film-{BODY[0]}-{k}/{i:03d}.png'
            if not os.path.exists(p): one(k,lo+(hi-lo)*i/(n-1),p)
        print('LOG film',k,round(time.time()-t))
    else:
        for x in a: k,q=x.split(':'); one(k,float(q),f'{S}out/{BODY[0]}{"s" if SK else ""}-{k}-{q}.png')
