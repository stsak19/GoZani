import json,heapq,math,sys
src=sys.argv[1]; out=sys.argv[2]
roads=[];areas=[];stops=[]
for l in open(src,encoding='utf8').read().split('\n'):
    p=l.split('|')
    if p[0]=='W':
        pts=[tuple(map(int,q.split(','))) for q in p[3].split()]
        roads.append((p[1],p[2],pts))
    elif p[0]=='A':
        pts=[tuple(map(int,q.split(','))) for q in p[3].split()]
        areas.append((p[1],p[2],pts))
    elif p[0]=='S':
        stops.append((p[2],tuple(map(int,p[3].split(',')))))
DRIVE={'motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link'}
G={};EN={}
def d(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
for cls,nm,pts in roads:
    if cls not in DRIVE: continue
    pen={'primary':1,'secondary':1,'tertiary':1.05,'primary_link':1,'secondary_link':1,'tertiary_link':1.05,'unclassified':1.2,'residential':1.35,'living_street':2.5}.get(cls,1.3)
    for a,b in zip(pts,pts[1:]):
        w=d(a,b)*pen
        G.setdefault(a,[]).append((b,w));G.setdefault(b,[]).append((a,w))
        EN[(a,b)]=EN[(b,a)]=nm
nodes=list(G)
# largest component
comp={};cid=0
for n in nodes:
    if n in comp: continue
    st=[n];comp[n]=cid
    while st:
        u=st.pop()
        for v,_ in G[u]:
            if v not in comp: comp[v]=cid;st.append(v)
    cid+=1
from collections import Counter
big=Counter(comp.values()).most_common(1)[0][0]
main=[n for n in nodes if comp[n]==big]
def near(p):return min(main,key=lambda n:d(n,p))
def sp(a,b):
    D={a:0};P={};h=[(0,a)]
    while h:
        c,u=heapq.heappop(h)
        if u==b:break
        if c>D[u]:continue
        for v,w in G[u]:
            nc=c+w
            if nc<D.get(v,1e18):D[v]=nc;P[v]=u;heapq.heappush(h,(nc,v))
    path=[b]
    while path[-1]!=a:path.append(P[path[-1]])
    return path[::-1]
def streetat(path,i):
    for j in range(i,min(i+8,len(path)-1)):
        nm=EN.get((path[j],path[j+1]))
        if nm:return nm
    for j in range(i,max(i-8,0),-1):
        nm=EN.get((path[j-1],path[j]))
        if nm:return nm
    return ''
LM={'ΚΤΕΛ Κοζάνης':(650,-590),'Κεντρική Πλατεία':(-150,-690),'Πλατεία Λασσάνη':(-27,-484),'Μαμάτσειο Νοσοκομείο':(-330,-1385),'Δημοτικός Κήπος':(-660,-130),'ΔΑΚ Κοζάνης':(-600,150),'Πανεπιστήμιο (Διοίκηση)':(255,-850),'Ζωοδόχος Πηγή':(480,-808),'Πανεπιστημιούπολη ΖΕΠ':(-2930,1640),'Πανεπιστημιούπολη Κοίλων':(90,-3000),'Πλατεία Ελευθερίας':(-340,-720),'Πάρκο Λογίου':(610,-905),'Πάρκο Ηπειρωτών':(-410,-2370)}
def build(ref,name,col,wps,stopnames=None,spacing=420,real=False):
    path=[]
    for a,b in zip(wps,wps[1:]):
        seg=sp(near(a),near(b))
        path+=seg if not path else seg[1:]
    # cumulative
    cum=[0]
    for a,b in zip(path,path[1:]):cum.append(cum[-1]+d(a,b))
    st=[]
    if stopnames:  # stops at waypoints
        for nm,p in zip(stopnames,wps):
            q=near(p);i=min(range(len(path)),key=lambda k:d(path[k],q))
            st.append((nm,round(cum[i])))
    else:
        marks=[]
        for p in wps:
            q=near(p);i=min(range(len(path)),key=lambda k:d(path[k],q));marks.append(cum[i])
        # landmark names for wps
        names=[]
        for p in wps:
            nm=min(LM,key=lambda k:d(LM[k],p));names.append(nm if d(LM[nm],p)<60 else None)
        pos=[];last=-1e9
        allm=sorted(set(marks))
        s=0
        while s<=cum[-1]:
            pos.append(s);s+=spacing
        pos=sorted(set([round(m) for m in marks]+[p for p in pos if all(abs(p-m)>spacing*0.55 for m in marks)]))
        for s in pos:
            i=min(range(len(cum)),key=lambda k:abs(cum[k]-s))
            nm=None
            for m,n in zip(marks,names):
                if abs(m-s)<5 and n:nm=n
            if not nm:nm=streetat(path,i) or 'Στάση'
            st.append((nm,round(s)))
        # dedupe consecutive identical names
        cnt=Counter(n for n,_ in st);used=set();st2=[]
        for nm,s in st:
            if (cnt[nm]>1 or nm=='Στάση') and nm not in LM:
                i=min(range(len(cum)),key=lambda k:abs(cum[k]-s));p=path[i]
                cands=sorted(((d(a,p),n) for (a,b),n in EN.items() if n and n!=nm and n not in used and d(a,p)<220),key=lambda t:t[0])
                if cands: nm=cands[0][1]
            if nm in used: nm=nm+' (2)'
            used.add(nm);st2.append((nm,s))
        st=st2
    return {'ref':ref,'name':name,'col':col,'real':real,'path':[list(p) for p in path],'len':round(cum[-1]),'stops':[{'n':n,'s':s} for n,s in st]}
lines=[]
R01N=['Πλατεία Λασσάνη','Γιτιά','Άγιος Κωνσταντίνος','Στάση Μπέμπη','Στάση 14','ΔΑΚ – Σκλαβενίτης','Εργατικές Κατοικίες','Μέγαρο Αστυνομίας','Ηρώο Πεσόντων','Παναγιά','ΚΤΕΟ – Τμήμα Συγκοινωνιών','Λευκόβρυση – Γήπεδο','Λευκόβρυση – Φούρνος','Λευκόβρυση – Πλατεία']
r01=[('ΠΛΑΤΕΙΑ ΛΑΣΣΑΝΗ',(-27,-484)),('ΓΙΤΙΑ',(-37,-154)),('ΑΓΙΟΣ ΚΩΝΣΤΑΝΤΙΝΟΣ',(-166,-96)),('ΣΤΑΣΗ ΜΠΕΜΠΗ',(-441,-151)),('ΣΤΑΣΗ 14',(-490,58)),('Δ.Α.Κ. - ΣΚΛΑΒΕΝΙΤΗΣ',(-597,270)),('ΕΡΓΑΤΙΚΕΣ ΚΑΤΟΙΚΙΕΣ',(-747,585)),('ΜΕΓΑΡΟ ΑΣΤΥΝΟΜΙΑΣ',(-926,823)),('ΗΡΩΟ ΠΕΣΟΝΤΩΝ',(-958,1107)),('ΠΑΝΑΓΙΑ',(-631,1501)),('ΚΤΕΟ - ΤΜΗΜΑ ΣΥΓΚΟΙΝΩΝΙΩΝ',(-661,2172)),('ΛΕΥΚΟΒΡΥΣΗ - ΓΗΠΕΔΟ',(-712,2405)),('ΛΕΥΚΟΒΡΥΣΗ - ΦΟΥΡΝΟΣ',(-841,2668)),('ΛΕΥΚΟΒΡΥΣΗ - ΠΛΑΤΕΙΑ',(-1031,2685))]
def tc(s):return ' '.join(w[:1]+w[1:].lower() for w in s.split(' ')).replace('Δ.α.κ.','Δ.Α.Κ.').replace('Κτεο','ΚΤΕΟ')
lines.append(build('01','Πλ. Λασσάνη – Λευκόβρυση','#0f9d58',[p for _,p in r01],R01N,real=True))
lines.append(build('2','ΚΤΕΛ – Μαμάτσειο','#2f5bff',[LM['ΚΤΕΛ Κοζάνης'],LM['Ζωοδόχος Πηγή'],LM['Πανεπιστήμιο (Διοίκηση)'],LM['Πλατεία Λασσάνη'],LM['Κεντρική Πλατεία'],LM['Πλατεία Ελευθερίας'],LM['Μαμάτσειο Νοσοκομείο']]))
lines.append(build('3','Κέντρο – Πανεπιστημιούπολη ΖΕΠ','#d1661a',[LM['Κεντρική Πλατεία'],LM['Δημοτικός Κήπος'],LM['ΔΑΚ Κοζάνης'],LM['Πανεπιστημιούπολη ΖΕΠ']],spacing=520))
lines.append(build('4','ΚΤΕΛ – Πάρκο Ηπειρωτών','#c2365c',[LM['ΚΤΕΛ Κοζάνης'],LM['Πάρκο Λογίου'],(0,-1270),LM['Πάρκο Ηπειρωτών']]))
lines.append(build('5','Πανεπιστημιακή: ΖΕΠ – Κοίλα','#8a4fd8',[LM['Πανεπιστημιούπολη ΖΕΠ'],LM['ΔΑΚ Κοζάνης'],LM['Πλατεία Λασσάνη'],LM['Πανεπιστήμιο (Διοίκηση)'],LM['Πανεπιστημιούπολη Κοίλων']],spacing=600))
for L in lines:
    print(L['ref'],L['len'],len(L['path']),[s['n'] for s in L['stops']])
# compact output: roads by class code
CL=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','pedestrian','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link']
def flat(pts):
    o=[];px=py=0
    for x,y in pts:o+= [x-px,y-py];px,py=x,y
    return o
R=[[CL.index(c),n,flat(p)] for c,n,p in roads]
AK={'park':0,'garden':0,'grass':1,'recreation_ground':1,'pitch':2,'stadium':2,'forest':3,'wood':3,'water':4,'cemetery':5,'university':6,'hospital':7,'bus_station':8}
A=[[AK.get(k,1),n,flat(p)] for k,n,p in areas]
for L in lines:L['path']=flat([tuple(p) for p in L['path']])
# street index: name -> representative point (midpoint of longest piece)
best={}
for c,n,p in roads:
    if not n:continue
    ln=sum(d(a,b) for a,b in zip(p,p[1:]))
    if ln>best.get(n,(0,))[0]:best[n]=(ln,p[len(p)//2])
S=sorted([[n,v[1][0],v[1][1]] for n,v in best.items()])
json.dump({'origin':[40.295,21.79],'roads':R,'areas':A,'lines':lines,'streets':S,'landmarks':[[k,v[0],v[1]] for k,v in LM.items()]},open(out,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
import os;print(os.path.getsize(out))
