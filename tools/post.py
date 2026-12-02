import json,math
D=json.load(open('kozani.json'))
def und(a):
    o=[];x=y=0
    for i in range(0,len(a),2):x+=a[i];y+=a[i+1];o.append((x,y))
    return o
def pt(L,s):
    p=und(L['path']);c=0
    for a,b in zip(p,p[1:]):
        d=math.dist(a,b)
        if c+d>=s:f=(s-c)/(d or 1);return(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
        c+=d
    return p[-1]
L3=D['lines'][2]
nm=['Κεντρική Πλατεία','Παύλου Χαρίση','Δημοτικός Κήπος','ΔΑΚ Κοζάνης','Γρηγορίου Παλαμά','Κοζάνης – Ιωαννίνων','Κοζάνης – Άργιλου 1','Κοζάνης – Άργιλου 2','Κοζάνης – Άργιλου 3','ΖΕΠ – Είσοδος','Ιπποδάμου Μιλησίου','Λεύκιππου Μιλήσιου','Πανεπιστημιούπολη ΖΕΠ']
for s,n in zip(L3['stops'],nm):s['n']=n
ref=[(s['n'],pt(L3,s['s'])) for s in L3['stops']]
for L in D['lines']:
    if L['ref']!='5':continue
    for s in L['stops']:
        p=pt(L,s['s']);best=min(ref,key=lambda r:math.dist(r[1],p))
        if math.dist(best[1],p)<260 and (s['n'] in('Στάση',) or 'Άργιλου' in s['n'] or 'Λεύκιππου' in s['n'] or 'Ιπποδάμου' in s['n'] or s['n']=='Ανδρέα Παπανδρέου'):s['n']=best[0]
    # dedupe consecutive duplicates
    out=[];
    for s in L['stops']:
        if out and out[-1]['n']==s['n']:continue
        out.append(s)
    L['stops']=out
    print([s['n'] for s in L['stops']])
json.dump(D,open('kozani.json','w'),ensure_ascii=False,separators=(',',':'))
