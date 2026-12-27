# angles.py: one moment from several camera angles, quick and small, to choose a view. b.sh angles.py <view:step> <x/y/z/yaw/pitch/dist;...> [plain|real]
exec(open(__import__('os').environ['FIG']+'/t/tissue.py').read().split("\nif __name__=='__main__'")[0])
x,cs,look=sys.argv[-3:]; key,k=x.split(':'); cs=[tuple(float(q) for q in c.split('/')) for c in cs.split(';')]; m=tmats(look); rims=RIMS(); o,ob,slot=stage(key,k); put(m,o,slot,rims)
for c in cs: camera(c[:3],*c[3:6]); shot(f'{S}out/ang-{key}{k}-'+'_'.join(f'{q:g}' for q in c[3:])+'.png')
