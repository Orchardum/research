from plan import *
def save():
    from freeze import check
    check()
    weights={}
    for s in SC:
        for j in ROUTES:
            for role in ['test']+(['dev'] if s!='external' else []):
                weights[name(s,j)+'-'+role]=train(s,j,role)
    np.savez_compressed(D/'scores.npz',**weights)
if __name__=='__main__':save()
