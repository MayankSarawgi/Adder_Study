import sys; sys.path.insert(0,'/home/user/w')
from cmpl import L; import statistics as S, itertools
from scipy import stats
sk=['sk_fair']+[f'sk_fair{i}' for i in range(2,7)]; rep=['rep_14_8_1','rep_14_8_2','rep_14_8_3','rep_10_12_1','rep_10_12_2','rep_10_12_3']
for i,n in enumerate(('delay','mosfets','area','mosfets no hold')):
    f=lambda ks:[S.mean(x[i] for x in L[k]) for k in ks]; p,q=f(rep),f(sk); m=S.mean(q)/100
    d=100*(S.mean(p)/S.mean(q)-1); c=stats.ttest_ind(p,q,equal_var=False).confidence_interval()
    print(n,'jump',[round(x,2) for x in p],'sk',[round(x,2) for x in q]); print('   mean %.2f vs %.2f = %+.1f%% [%+.1f,%+.1f] exact perm p=%.4f'%(S.mean(p),S.mean(q),d,c.low/m,c.high/m,stats.permutation_test((p,q),lambda a,b:S.mean(a)-S.mean(b),n_resamples=9999).pvalue))
