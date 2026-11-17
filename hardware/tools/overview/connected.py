#!/usr/bin/env python3
"""Flatten native symbols and exported nets into one continuously wired SVG.

No electrical inference: every terminal and every wire comes from the KiCad XML
netlist. Native symbol graphics/pins are retained; their locations are spread out
for a deterministic Manhattan router. Crossovers use explicit white-clearance
bridges, and only same-net branches receive junction dots. No third party deps.
"""
from pathlib import Path
import argparse, collections, hashlib, heapq, json, math, re, xml.etree.ElementTree as ET

HW = Path(__file__).resolve().parents[2]
SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)
PITCH = 1.27
PARALLEL_CLEARANCE = 2
PREFERRED_CLEARANCE = 4
BRIDGE_HALF = .9
BRIDGE_CONTROL = 1.4
# Native center spacing is doubled relative to symbol size to admit wire lanes.
LAYOUT = {
 'power_pic32': (560, 160, '01  POWER + TWO PIC32 CORES'),
 'displays': (30, 1050, '02  DISPLAYS + SHARED LEVEL SHIFTER'),
 'inputs': (1400, 1050, '03  INPUTS + MCP23S17'),
 'actuators': (30, 1950, '04  ACTUATORS'),
 'audio': (1400, 1950, '05  AUDIO'),
}
COLORS = {'GNDREF':'#64748b', '+3.3V':'#c45513', '+5V_LOAD':'#b22b4a', '+12V_LOAD':'#8a5600'}
PALETTE = ['#126a92','#14765a','#6f45a0','#9a4f17','#286c81','#8f3e79']


def parse(source):
    stack=[]
    for token in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', source):
        if token == '(': stack.append([])
        elif token == ')':
            result=stack.pop()
            if stack: stack[-1].append(result)
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    return result

def children(node,key): return [n for n in node if isinstance(n,list) and n[0]==key]
def child(node,key,default=None): return next(iter(children(node,key)), default or [])
def point(node,key): return tuple(map(float,child(node,key)[1:3]))
def add(parent,tag,**attrs): return ET.SubElement(parent,f'{{{SVG}}}{tag}',{k.replace('_','-'):str(v) for k,v in attrs.items()})
def text(parent,x,y,value,size=3,color='#172b40',anchor='start',weight='normal'):
    e=add(parent,'text',x=x,y=y,fill=color,font_size=size,font_weight=weight,text_anchor=anchor)
    e.text=str(value);return e

def poly(parent,pts,**attrs):
    return add(parent,'polyline',points=' '.join(f'{x:g},{y:g}' for x,y in pts),fill='none',**attrs)

def clean(s): return s.replace('~{','/').replace('}','')
def key(ref): return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)',ref)]

def load(netlist):
    root=ET.parse(netlist).getroot()
    nets={n.attrib['name']:[f"{p.attrib['ref']}.{p.attrib['pin']}" for p in n.findall('node')] for n in root.findall('./nets/net')}
    pin_net={p:n for n,ps in nets.items() for p in ps}
    comps={c.attrib['ref']:{'value':c.findtext('value'),'lib':c.find('libsource').attrib['part']} for c in root.findall('./components/comp')}
    pins={}; graphics=[]; labels=[]; obstacles=set(); component_regions={}
    for module,(ox,oy,heading) in LAYOUT.items():
        doc=parse((HW/'sheets'/f'{module}.kicad_sch').read_text())
        libs={s[1]:s for s in children(child(doc,'lib_symbols'),'symbol')}
        for sym in children(doc,'symbol'):
            props={p[1]:p[2] for p in children(sym,'property')}; ref=props['Reference']
            if ref not in comps: continue
            at=child(sym,'at'); sx,sy=float(at[1]),float(at[2]); angle=math.radians(float(at[3]))
            cx,cy=round(sx/PITCH*4)+ox,round(sy/PITCH*4)+oy
            def tr(p):
                x,y=p; return (round(cx+2/PITCH*(x*math.cos(angle)-y*math.sin(angle)),6),round(cy-2/PITCH*(x*math.sin(angle)+y*math.cos(angle)),6))
            lib=libs[child(sym,'lib_id')[1]]; unit=child(sym,'unit')[1]; shapes=[]; terminals=[]
            for sub in children(lib,'symbol'):
                if sub[1].rsplit('_',2)[-2] not in ['0',unit]: continue
                for shape in sub[2:]:
                    if not isinstance(shape,list):continue
                    kind=shape[0]
                    if kind=='rectangle':
                        a,b=tr(point(shape,'start')),tr(point(shape,'end')); shapes.append(('rectangle',(a,b),child(child(shape,'fill'),'type')[1]))
                    elif kind=='polyline': shapes.append(('polyline',[tr(tuple(map(float,p[1:]))) for p in child(shape,'pts')[1:]],'none'))
                    elif kind=='circle':
                        c=tr(point(shape,'center')); r=float(child(shape,'radius')[1])*2/PITCH; shapes.append(('circle',(c,r),'none'))
                    elif kind=='pin':
                        pos=point(shape,'at'); pa=math.radians(float(child(shape,'at')[3])); le=float(child(shape,'length')[1]); end=(pos[0]+le*math.cos(pa),pos[1]+le*math.sin(pa))
                        a,b=tr(pos),tr(end); a=tuple(round(v) for v in a); b=tuple(round(v) for v in b)
                        number=child(shape,'number')[1]; name=clean(child(shape,'name')[1]); identifier=f'{ref}.{number}'
                        if identifier not in pin_net:raise ValueError(f'Missing native terminal in netlist: {identifier}')
                        dx,dy=a[0]-b[0],a[1]-b[1]; d=(int(math.copysign(1,dx)) if dx else 0,int(math.copysign(1,dy)) if dy else 0)
                        lead=(52 if ref in ['U1','U4','U2'] else 32) if d[0] and ref in ['U1','U4','U2','U3','U10','U11'] else 4
                        access=(a[0]+d[0]*lead,a[1]+d[1]*lead)
                        pins[identifier]={'at':a,'inner':b,'access':access,'direction':d,'name':name,'net':pin_net[identifier],'ref':ref,'number':number,'lead':lead}
                        terminals.append(identifier)
            coords=[]
            for kind,geo,fill in shapes:
                if kind=='circle':
                    (x,y),r=geo;coords.extend([(x-r,y-r),(x+r,y+r)])
                else: coords.extend(geo)
                graphics.append((ref,kind,geo,fill))
            if not coords:coords=[(cx-3,cy-3),(cx+3,cy+3)]
            x1,y1=min(p[0] for p in coords),min(p[1] for p in coords);x2,y2=max(p[0] for p in coords),max(p[1] for p in coords)
            # Block the actual body, not the pin corridor. Tiny discretes keep a narrow body.
            for x in range(math.floor(x1)-1,math.ceil(x2)+2):
                for y in range(math.floor(y1)-1,math.ceil(y2)+2):obstacles.add((x,y))
            title=ref+'  '+comps[ref]['value'];fs=3.2
            if ref=='U3':title+='  [PLANNED ninth driver]'
            elif ref.startswith('D1') and ref[1:].isdigit() and 100<=int(ref[1:])<=123:title+='  [PLANNED]'
            elif ref in ['M21','U21']:title+='  [TREAT / PROPOSED]'
            # Label above the uppermost body/pin; reserve its rectangle for routing.
            ty=min(y1,min(pins[p]['at'][1] for p in terminals))-8
            tx=(x1+x2)/2; tw=max(12,len(title)*fs*.58)
            labels.append((tx,ty,title,ref))
            for x in range(math.floor(tx-tw/2)-1,math.ceil(tx+tw/2)+2):
                for y in range(math.floor(ty-fs)-1,math.ceil(ty)+2):obstacles.add((x,y))
            component_regions[ref]={'module':module,'body':[x1,y1,x2,y2],'label':[tx-tw/2,ty-fs,tx+tw/2,ty],'pins':terminals}
    if set(pins)!=set(pin_net):raise ValueError(f'Terminal coverage mismatch: {set(pin_net)-set(pins)}')
    # Pin stems are sacred: other wires cannot touch them, even where native
    # library geometry puts the stem inside a symbol's rectangular extent.
    stems={}
    for p in pins.values():
        a,b=p['at'],p['inner'];dx,dy=p['direction']
        length=abs(a[0]-b[0])+abs(a[1]-b[1])
        for i in range(1,length+1):
            q=(a[0]-i*dx,a[1]-i*dy)
            obstacles.add(q)
            # Leave room for the physical pin number beside its stem.
            if dx: obstacles.add((q[0],q[1]-1)); obstacles.add((q[0],q[1]-2))
            else: obstacles.add((q[0]+1,q[1])); obstacles.add((q[0]+2,q[1]))
    for p in pins.values():
        if p['lead']<=4 or p['net'].startswith('unconnected-'):continue
        label=p['net'].rsplit('/',1)[-1];font=min(2.3,(p['lead']-12)/max(1,len(label)*.58))
        x,y=p['at'];dx,dy=p['direction'];anchor=x+dx*7;width=len(label)*font*.58
        left,right=(anchor,anchor+width) if dx>0 else (anchor-width,anchor)
        p['wire_label']={'text':label,'font':font,'x':anchor,'y':y-1.2,'anchor':'start' if dx>0 else 'end'}
        for xx in range(math.floor(left)-1,math.ceil(right)+2):
            for yy in range(math.floor(y-3.8),math.ceil(y-.5)):obstacles.add((xx,yy))
    for p in pins.values():
        a,b=p['at'],p['access'];dx,dy=p['direction']
        for i in range(p['lead']+1):
            q=(a[0]+i*dx,a[1]+i*dy);stems[q]=p['net'];obstacles.discard(q)
    for p in pins.values():
        if not p['net'].startswith('unconnected-'):continue
        x,y=p['at']
        for xx in range(x-3,x+4):
            for yy in range(y-3,y+4):obstacles.add((xx,yy))
    return nets,pins,graphics,labels,obstacles,stems,component_regions


class Router:
    def __init__(self, obstacles, stems, pins):
        self.obstacles=obstacles;self.stems=stems;self.used=collections.defaultdict(dict);self.edges=collections.defaultdict(set)
        self.parallel={1:collections.defaultdict(set),2:collections.defaultdict(set)}
        self.preferred={1:collections.defaultdict(set),2:collections.defaultdict(set)}
        self.w=2800;self.h=2850
        self.terminals=collections.defaultdict(set)
        for p in pins.values():
            a=p['at'];dx,dy=p['direction'];n=p['net'];self.terminals[n].add(a)
            if n.startswith('unconnected-'): continue
            self.record(n,[(a[0]+i*dx,a[1]+i*dy) for i in range(p['lead']+1)])
    def record(self,net,path):
        for a,b in zip(path,path[1:]):
            self.edges[net].add(tuple(sorted((a,b))))
            axis=1 if a[1]==b[1] else 2
            self.used[a][net]=self.used[a].get(net,0)|axis
            self.used[b][net]=self.used[b].get(net,0)|axis
            for x,y in [a,b]:
                for offset in range(1-PARALLEL_CLEARANCE,PARALLEL_CLEARANCE):
                    q=(x,y+offset) if axis==1 else (x+offset,y)
                    self.parallel[axis][q].add(net)
                for offset in range(1-PREFERRED_CLEARANCE,PREFERRED_CLEARANCE):
                    q=(x,y+offset) if axis==1 else (x+offset,y)
                    self.preferred[axis][q].add(net)
    def route(self,start,goal,net,connected):
        # Direction-aware A*: a crossing must be straight and perpendicular.
        q=[];serial=0;initial=(start[0],start[1],0)
        heapq.heappush(q,(0,serial,initial));best={initial:0};parent={};visited=0
        while q:
            _,_,cur=heapq.heappop(q);x,y,prev=cur;g=best[cur];visited+=1
            if (x,y) in connected:
                out=[]
                while cur in parent:out.append(cur[:2]);cur=parent[cur]
                out.append(start);out.reverse();self.record(net,out);return
            if visited>1600000:raise RuntimeError(f'Routing budget exceeded: {net} {start} -> {goal}')
            here=self.used.get((x,y),{});other_here=[v for n,v in here.items() if n!=net]
            for dx,dy,axis in [(1,0,1),(-1,0,1),(0,1,2),(0,-1,2)]:
                nx,ny=x+dx,y+dy;p=(nx,ny)
                if not(8<nx<self.w-8 and 130<ny<self.h-8):continue
                if p in self.obstacles or (p in self.stems and self.stems[p]!=net):continue
                if other_here and (axis!=prev or any(v&axis for v in other_here)):continue
                there=self.used.get(p,{});others=[v for n,v in there.items() if n!=net]
                if others and (any(v&axis for v in others) or len(there)>1):continue
                # Do not bend or branch on a crossover, including our own nets.
                if others and net in there:continue
                # Reserve several full lanes beside each unrelated parallel
                # wire, including the start of a new turn. Perpendicular wires
                # may cross only through the explicit bridge rule above.
                if any(n!=net for n in self.parallel[axis].get(p,())):continue
                if axis!=prev and any(n!=net for n in self.parallel[axis].get((x,y),())):continue
                cost=1+(5 if prev and axis!=prev else 0)+(9 if others else 0)
                if any(n!=net for n in self.preferred[axis].get(p,())):cost+=24
                if net in there:cost=.35
                state=(nx,ny,axis);ng=g+cost
                if ng<best.get(state,float('inf')):
                    best[state]=ng;parent[state]=cur;serial+=1
                    h=(abs(nx-goal[0])+abs(ny-goal[1]))*4.0
                    heapq.heappush(q,(ng+h,serial,state))
        raise RuntimeError(f'No route: {net}: {start}->{goal}')
    def net(self,name,endpoints,pins):
        pts=list(dict.fromkeys(pins[p]['access'] for p in endpoints))
        done=[pts.pop(0)]
        while pts:
            # Deterministic Euclidean MST order keeps long shared rails local.
            _,i,j=min((abs(a[0]-b[0])+abs(a[1]-b[1]),i,j) for i,a in enumerate(pts) for j,b in enumerate(done))
            a=pts.pop(i)
            adjacent=collections.defaultdict(set)
            for u,v in self.edges[name]:adjacent[u].add(v);adjacent[v].add(u)
            connected={done[0]};todo=[done[0]]
            while todo:
                for q in adjacent[todo.pop()]:
                    if q not in connected:connected.add(q);todo.append(q)
            b=min(connected,key=lambda p:(abs(p[0]-a[0])+abs(p[1]-a[1]),p))
            self.route(a,b,name,connected);done.append(a)


def segments(edges):
    adj=collections.defaultdict(set)
    for a,b in edges:adj[a].add(b);adj[b].add(a)
    used=set();out=[]
    for a in sorted(adj):
        for b in sorted(adj[a]):
            e=tuple(sorted((a,b)))
            if e in used:continue
            used.add(e);line=[a,b];previous=a;current=b;direction=(b[0]-a[0],b[1]-a[1])
            while len(adj[current])==2:
                nxt=next(p for p in adj[current] if p!=previous)
                if (nxt[0]-current[0],nxt[1]-current[1])!=direction:break
                en=tuple(sorted((current,nxt)))
                if en in used:break
                used.add(en);line.append(nxt);previous,current=current,nxt
            out.append((line[0],line[-1]))
    return out,adj


def render(nets,pins,graphics,labels,regions,router,destination,netlist):
    root=ET.Element(f'{{{SVG}}}svg',{'viewBox':'0 0 2800 2850','width':'11200','height':'11400','role':'img','aria-labelledby':'title desc'})
    add(root,'title',id='title').text='Panic at the Pan — completely wired flattened schematic'
    add(root,'desc',id='desc').text='All 121 native components and their 434 terminals on one continuous circuit. Every connected net, including shared power and ground, is drawn as wires. Junction dots connect. White bridges cross without connection. No-connect terminals have an X. Logical module port names are preserved.'
    style=add(root,'style');style.text='text{font-family:Arial,Helvetica,sans-serif} .net{cursor:crosshair} .net:hover{filter:drop-shadow(0 0 1px #111);stroke-width:1.2} .net:hover .wire{stroke-width:1.2}'
    add(root,'rect',x=0,y=0,width=2800,height=2850,fill='white')
    text(root,35,32,'PANIC AT THE PAN  /  ALL-WIRE SCHEMATIC',20,weight='bold')
    text(root,35,51,'WIRING VIEW • widened wire lanes + readable fanout • native pin numbers • all shared rails continuously wired • 2 PIC32 controllers',9)
    notes=[
      'Dots = electrical junctions. White clearance bridges = crossings with no connection. X = intentionally unconnected. Hover a wire to highlight its net; zoom for pins and values.',
      'A1 E-ink, A5/A6 status strips and other module ports retain native logical names. These names are not invented physical header numbers.',
      'Confirmed PIC1 allocation is preserved. PIC2 ultrasonic: TRIG 6 / ECHO 7. PIC2 audio: 26. Crossed UART2: TX 21 to peer RX 17.',
      'A5 + A6 = eight tested MAX7219s. U3 + D100–D123 = planned ninth driver + 24 heat LEDs; leave heat disconnected for the eight-chip bench.',
      'Treat servo, Finish lamp/R29, ultrasonic conditioning, audio filter, UART/MCP integration and measured power budgets remain provisional / TODO. Complete-system validation pending.',
    ]
    for i,line in enumerate(notes):text(root,35,70+i*10,line,6.4,color='#475569')
    back=add(root,'g',id='module-regions')
    for module,(ox,oy,title) in LAYOUT.items():
        add(back,'rect',x=ox,y=oy,width=1325,height=845,rx=8,fill='#f8fafc',stroke='#d6e0e8',stroke_width=.8)
        text(back,ox+12,oy+20,title,9,weight='bold')
    # The group tint is very pale so crossing clearances remain visible.
    defs=add(root,'defs')
    wiregroup=add(root,'g',id='electrical-wires',stroke_linecap='round',stroke_linejoin='round')
    net_ids={name:f'n{idx:03}' for idx,name in enumerate(sorted(nets))}
    graph={}; junctions=[]; line_sets={}
    for idx,name in enumerate(sorted(router.edges)):
        lines,adj=segments(router.edges[name]);line_sets[name]=lines
        g=add(wiregroup,'g',id=net_ids[name],data_net=name,**{'class':'net'})
        overpasses=[p for p,owners in router.used.items() if len(owners)==2 and owners.get(name)==2]
        if overpasses:
            mask_id='bridge-mask-'+net_ids[name]
            mask=add(defs,'mask',id=mask_id,maskUnits='userSpaceOnUse',x=0,y=0,width=2800,height=2850)
            add(mask,'rect',x=0,y=0,width=2800,height=2850,fill='white')
            for x,y in overpasses: add(mask,'rect',x=x-.4,y=y-BRIDGE_HALF,width=.8,height=2*BRIDGE_HALF,fill='black',data_gap_net=name,data_cross_x=x,data_cross_y=y)
            g.set('mask',f'url(#{mask_id})')
        add(g,'title').text=name+'\n'+', '.join(nets[name])
        color=COLORS.get(name,PALETTE[idx%len(PALETTE)])
        for i,(a,b) in enumerate(lines):
            poly(g,[a,b],stroke=color,stroke_width=.45,**{'class':'wire','data-net':name,'data-edge':str(i)})
        # Every pin terminal appears in the machine-readable SVG, not only the manifest.
        graph[name]={'endpoints':nets[name],'segments':len(lines),'junctions':0}
        for p,neighbors in adj.items():
            if len(neighbors)>2:
                junctions.append((name,p,color));graph[name]['junctions']+=1
        # Net labels live at the midpoint of a long unobstructed segment.
    cross=add(root,'g',id='explicit-crossovers')
    crossings=[]
    for p,owners in sorted(router.used.items()):
        if len(owners)<2:continue
        if len(owners)!=2 or set(owners.values())!={1,2}:raise RuntimeError(f'Illegal geometric crossing: {p} {owners}')
        horizontal=next(n for n,v in owners.items() if v==1);vertical=next(n for n,v in owners.items() if v==2)
        x,y=p;idx=sorted(router.edges).index(vertical);color=COLORS.get(vertical,PALETTE[idx%len(PALETTE)])
        # Vertical wire bridges over the horizontal wire; visible curved overpass.
        d=f'M {x} {y-BRIDGE_HALF} Q {x+BRIDGE_CONTROL} {y} {x} {y+BRIDGE_HALF}'
        add(cross,'path',d=d,fill='none',stroke='white',stroke_width=2.0,data_over=vertical,data_under=horizontal,data_cross_x=x,data_cross_y=y)
        add(cross,'path',d=d,fill='none',stroke=color,stroke_width=.45,data_bridge_net=vertical,data_cross_x=x,data_cross_y=y)
        crossings.append({'at':p,'over':vertical,'under':horizontal})
    jg=add(root,'g',id='electrical-junctions')
    for name,(x,y),color in junctions:add(jg,'circle',cx=x,cy=y,r=.8,fill=color,data_net=name)
    # Local/native shapes are drawn on top of their reserved obstacle rectangles.
    symgroup=add(root,'g',id='native-components',stroke='#203647',stroke_width=.6)
    for ref,kind,geo,fill in graphics:
        attrs={'data-component':ref}
        if kind=='rectangle':
            a,b=geo;add(symgroup,'rect',x=min(a[0],b[0]),y=min(a[1],b[1]),width=abs(a[0]-b[0]),height=abs(a[1]-b[1]),fill='white' if fill=='background' else 'none',**attrs)
        elif kind=='polyline':poly(symgroup,geo,**attrs)
        elif kind=='circle':add(symgroup,'circle',cx=geo[0][0],cy=geo[0][1],r=geo[1],fill='none',**attrs)
    pg=add(root,'g',id='native-terminals')
    for ident,p in pins.items():
        a,b=p['at'],p['inner'];name=p['net'];dx,dy=p['direction'];ref=p['ref'];logical=not p['number'].isdigit()
        group=add(pg,'g',data_terminal=ident,data_net=name,data_x=a[0],data_y=a[1])
        add(group,'title').text=f'{ident}: {p["name"]}\n{name}'
        poly(group,[a,b],stroke='#203647',stroke_width=.6)
        # Numbers next to pin stems. Named IC pins just inside the symbol body.
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        if dx:text(group,mx,my-1.1,p['number'],2.6,anchor='middle')
        else:text(group,mx+1.4,my+.8,p['number'],2.6)
        if ref.startswith('U') or ref in ['A1','A5','A6','M20','M21']:
            pn=p['name']
            if pn!='~' and (not logical or pn!=p['number']):
                if dx:text(group,b[0]-dx*1.6,b[1]+.85,pn,2.5,anchor='start' if dx<0 else 'end')
                else:text(group,b[0]+2,b[1]-dy*2,pn,2.5)
        if 'wire_label' in p:
            label=p['wire_label']
            text(group,label['x'],label['y'],label['text'],label['font'],anchor=label['anchor']).set('data-pin-net-label',ident)
        if name.startswith('unconnected-'):
            x,y=a;poly(group,[(x-1.5,y-1.5),(x+1.5,y+1.5)],stroke='#a43345',stroke_width=.7)
            poly(group,[(x-1.5,y+1.5),(x+1.5,y-1.5)],stroke='#a43345',stroke_width=.7)
        elif len(nets[name])==1:
            text(group,a[0]+dx*6,a[1]+dy*6,name+'  RESERVED',3,color='#8a5600')
    for x,y,value,ref in labels:text(root,x,y,value,3.2,anchor='middle',weight='bold').set('data-component-label',ref)
    # Place additional route names only in empty space; never erase nearby wires.
    ng=add(root,'g',id='wire-labels')
    annotation_boxes=[]
    for name,lines in line_sets.items():
        if len(nets[name])<2:continue
        short=name.rsplit('/',1)[-1];width=len(short)*1.8+3
        chosen=sorted(lines,key=lambda ab:abs(ab[1][0]-ab[0][0])+abs(ab[1][1]-ab[0][1]),reverse=True)
        placed=False
        for a,b in chosen[:24]:
            length=abs(a[0]-b[0])+abs(a[1]-b[1])
            if length<width+10:continue
            for fraction in [.5,.25,.75,.1,.9]:
                x,y=a[0]+(b[0]-a[0])*fraction,a[1]+(b[1]-a[1])*fraction
                vertical=a[0]==b[0]
                box=(x-7,y-width/2,x-2,y+width/2) if vertical else (x-width/2,y-7,x+width/2,y-2)
                bx,by,ex,ey=box
                if any((ix,iy) in router.used or (ix,iy) in router.obstacles for ix in range(math.floor(bx),math.ceil(ex)+1) for iy in range(math.floor(by),math.ceil(ey)+1)):continue
                if any(not(ex<l or bx>r or ey<t or by>bt) for l,t,r,bt in annotation_boxes):continue
                e=text(ng,x,y-3.1,short,3,anchor='middle')
                e.set('data-net-label',name)
                if vertical:e.set('transform',f'rotate(-90 {x} {y})')
                annotation_boxes.append(box);placed=True;break
            if placed:break
    metadata={'native_netlist_sha256':hashlib.sha256(Path(netlist).read_bytes()).hexdigest(),'components':len(regions),'terminals':len(pins),'nets':len(nets),'connected_nets':len(router.edges),'crossovers':len(crossings),'minimum_parallel_centerline_spacing':PARALLEL_CLEARANCE,'preferred_parallel_spacing':PREFERRED_CLEARANCE,'bridge_halfheight':BRIDGE_HALF,'source':'native KiCad netlist; rerouted drawing, not PCB layout','native_module_ports':'Named ports remain logical, not inferred physical header numbers'}
    add(root,'metadata').text=json.dumps(metadata)
    destination.write_text('<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding='unicode')+'\n')
    return metadata,graph,crossings


def validate(svg_path,nets):
    """Reconstruct grid graphs from the actual SVG wire primitives and pins."""
    root=ET.parse(svg_path).getroot();graphs=collections.defaultdict(lambda:collections.defaultdict(set));seen={};geometry=collections.defaultdict(dict);wire_segments=[]
    for e in root.iter():
        if 'data-terminal' in e.attrib:
            seen[e.attrib['data-terminal']]=(e.attrib['data-net'],(int(e.attrib['data-x']),int(e.attrib['data-y'])))
        if 'data-edge' not in e.attrib:continue
        name=e.attrib['data-net'];a,b=[tuple(map(int,p.split(','))) for p in e.attrib['points'].split()]
        if a[0]!=b[0] and a[1]!=b[1]:raise ValueError('Non-Manhattan wire')
        axis_index=0 if a[1]==b[1] else 1
        lo,hi=sorted([a[axis_index],b[axis_index]])
        wire_segments.append((axis_index,a[1-axis_index],lo,hi,name))
        dx=(b[0]>a[0])-(b[0]<a[0]);dy=(b[1]>a[1])-(b[1]<a[1]);p=a;axis=1 if dx else 2
        while p!=b:
            q=(p[0]+dx,p[1]+dy);graphs[name][p].add(q);graphs[name][q].add(p)
            geometry[p][name]=geometry[p].get(name,0)|axis;geometry[q][name]=geometry[q].get(name,0)|axis;p=q
    expected={p:n for n,ps in nets.items() for p in ps}
    if set(seen)!=set(expected):raise ValueError('Rendered terminal mismatch')
    results=[]
    for name,ps in nets.items():
        coords=[]
        for p in ps:
            if seen[p][0]!=name:raise ValueError(f'Wrong rendered net at {p}')
            coords.append(seen[p][1])
        if name.startswith('unconnected-'):
            if len(ps)!=1 or coords[0] in geometry:raise ValueError(f'NC is wired: {ps}')
            x,y=coords[0]
            if any((xx,yy) in geometry for xx in range(x-3,x+4) for yy in range(y-3,y+4)):raise ValueError(f'Wire grazes NC marker: {ps}')
            results.append({'net':name,'endpoints':ps,'status':'explicit_no_connect'});continue
        todo=[coords[0]];reached=set(todo)
        while todo:
            for nxt in graphs[name][todo.pop()]:
                if nxt not in reached:reached.add(nxt);todo.append(nxt)
        if not set(coords)<=reached:raise ValueError(f'Disconnected drawing: {name}: {set(coords)-reached}')
        if set(graphs[name])-reached:raise ValueError(f'Floating wire fragment: {name}')
        results.append({'net':name,'endpoints':ps,'status':'all_endpoints_continuously_connected','wire_grid_nodes':len(reached)})
    declared={}
    for e in root.iter():
        if 'data-over' in e.attrib:
            # Exact crossing coordinate is also reconstructed independently below.
            p=(int(e.attrib['data-cross-x']),int(e.attrib['data-cross-y']))
            declared[p]={e.attrib['data-over'],e.attrib['data-under']}
    actual={}
    for p,owners in geometry.items():
        if len(owners)>1:
            if len(owners)!=2 or set(owners.values())!={1,2}:raise ValueError(f'Ambiguous shared wire at {p}: {owners}')
            actual[p]=set(owners)
    if actual!=declared:raise ValueError('Crossover declarations differ from SVG geometry')
    gaps={}
    for e in root.iter():
        if 'data-gap-net' in e.attrib:
            p=(int(e.attrib['data-cross-x']),int(e.attrib['data-cross-y']))
            if float(e.attrib['width'])!=.8 or float(e.attrib['height'])!=2*BRIDGE_HALF:raise ValueError('Unexpected crossover gap')
            gaps[p]=e.attrib['data-gap-net']
    if set(gaps)!=set(actual) or any(geometry[p][n]!=2 for p,n in gaps.items()):raise ValueError('Uncut crossover underlay')
    bridges={}
    for e in root.iter():
        if 'data-bridge-net' not in e.attrib:continue
        x,y=int(e.attrib['data-cross-x']),int(e.attrib['data-cross-y']);name=e.attrib['data-bridge-net']
        expected_d=f'M {x} {y-BRIDGE_HALF} Q {x+BRIDGE_CONTROL} {y} {x} {y+BRIDGE_HALF}'
        if e.attrib['d']!=expected_d or gaps.get((x,y))!=name or e.attrib.get('stroke') in ['none','white']:raise ValueError('Invalid visible bridge')
        bridges[x,y]=name
        # Rebuild the overpass using its VISIBLE curved path endpoints after
        # removing the masked straight edges. Underpasses retain continuity by
        # the standard schematic bridge convention, not an electrical junction.
        g=graphs[name];center=(x,y);lower=(x,y-1);upper=(x,y+1)
        if g[center]!={lower,upper}:raise ValueError('A bridge masks a bend or junction')
    if bridges!=gaps:raise ValueError('Missing visible bridge paths')
    # Split straight strokes at their actual mask boundaries, including the
    # case where bridges occupy adjacent grid rows, then add each curved stroke.
    visible=collections.defaultdict(lambda:collections.defaultdict(set))
    for name,g in graphs.items():
        for a,neighbors in g.items():
            for b in neighbors:
                if a>b:continue
                aa,bb=a,b
                if bridges.get(a)==name:aa=(a[0],round(a[1]+BRIDGE_HALF*((b[1]>a[1])-(b[1]<a[1])),6))
                if bridges.get(b)==name:bb=(b[0],round(b[1]+BRIDGE_HALF*((a[1]>b[1])-(a[1]<b[1])),6))
                visible[name][aa].add(bb);visible[name][bb].add(aa)
    for (x,y),name in bridges.items():
        a,b=(x,round(y-BRIDGE_HALF,6)),(x,round(y+BRIDGE_HALF,6))
        visible[name][a].add(b);visible[name][b].add(a)
    graphs=visible
    # The cutouts must actually be applied to their wire group.
    for g in root.iter():
        if g.attrib.get('class')!='net':continue
        name=g.attrib['data-net'];expected_points={p for p,n in gaps.items() if n==name}
        if not expected_points:continue
        mask_id=g.attrib.get('mask','').removeprefix('url(#').removesuffix(')')
        mask=next((m for m in root.iter() if m.attrib.get('id')==mask_id),None)
        if mask is None:raise ValueError('Bridge mask is not applied')
        actual_points={(int(e.attrib['data-cross-x']),int(e.attrib['data-cross-y'])) for e in mask if 'data-gap-net' in e.attrib}
        if actual_points!=expected_points:raise ValueError('Wrong bridge mask applied')
    for name,ps in nets.items():
        if name.startswith('unconnected-'):continue
        coords=[seen[p][1] for p in ps];todo=[coords[0]];reached=set(todo)
        while todo:
            for nxt in graphs[name][todo.pop()]:
                if nxt not in reached:reached.add(nxt);todo.append(nxt)
        if not set(coords)<=reached or set(graphs[name])-reached:raise ValueError(f'Visible wire/bridge graph disconnected: {name}')
    for e in root.iter():
        if 'data-terminal' not in e.attrib:continue
        stroke=next(c for c in e if c.tag.endswith('polyline'))
        a,b=[tuple(map(int,p.split(','))) for p in stroke.attrib['points'].split()]
        dx=(b[0]>a[0])-(b[0]<a[0]);dy=(b[1]>a[1])-(b[1]<a[1]);p=a
        while p!=b:
            if any(n!=e.attrib['data-net'] for n in geometry.get(p,{})):raise ValueError(f'Wire crosses native pin at {p}')
            p=(p[0]+dx,p[1]+dy)

    spacing_violations=[]
    for (x,y),owners in geometry.items():
        for name,axes in owners.items():
            for axis in [1,2]:
                if not axes&axis:continue
                for distance in range(1,PARALLEL_CLEARANCE):
                    other_point=(x,y+distance) if axis==1 else (x+distance,y)
                    for other,other_axes in geometry.get(other_point,{}).items():
                        if other!=name and other_axes&axis:spacing_violations.append((name,other,(x,y),other_point))
    if spacing_violations:raise ValueError(f'Parallel wire clearance violation: {spacing_violations[:3]}')
    long_spacing=float('inf');histogram=collections.Counter()
    for i,(axis,pos,lo,hi,name) in enumerate(wire_segments):
        for other_axis,other_pos,other_lo,other_hi,other_name in wire_segments[i+1:]:
            if other_axis!=axis or other_name==name:continue
            overlap=min(hi,other_hi)-max(lo,other_lo);distance=abs(pos-other_pos)
            if overlap>=12 and distance>0:
                long_spacing=min(long_spacing,distance)
                if distance<=8:histogram[distance]+=1
    if long_spacing<PREFERRED_CLEARANCE:raise ValueError(f'Long parallel wire bundle is too tight: {long_spacing}')
    named_pins=0
    for e in root.iter():
        if 'data-pin-net-label' in e.attrib:
            terminal=e.attrib['data-pin-net-label']
            if e.text!=expected[terminal].rsplit('/',1)[-1]:raise ValueError(f'Wrong signal name beside {terminal}')
            named_pins+=1
    return {'minimum_long_parallel_spacing':long_spacing,'long_parallel_overlap_threshold':12,'long_parallel_spacing_histogram':dict(sorted(histogram.items())),'explicit_pin_net_labels_checked':named_pins,'no_connect_marker_clearance':3,'minimum_parallel_centerline_spacing':PARALLEL_CLEARANCE,'parallel_spacing_violations':0,'status':'passed','source':'independently reconstructed from rendered SVG polylines and terminal coordinates','terminal_count':len(seen),'net_count':len(nets),'crossovers_checked':len(actual),'visible_bridge_paths_checked':len(bridges),'native_pin_strokes_checked':len(seen),'nets':results}


def compose_connected(netlist, destination):
    netlist,destination=Path(netlist),Path(destination)
    nets,pins,graphics,labels,obstacles,stems,regions=load(netlist)
    router=Router(obstacles,stems,pins)
    order=sorted((n for n in nets if not n.startswith('unconnected-')),key=lambda n:(-len(nets[n]),n))
    for i,name in enumerate(order):
        print(f'Routing {i+1}/{len(order)}: {name} ({len(nets[name])} pins)',flush=True)
        router.net(name,nets[name],pins)
    meta,graph,crossings=render(nets,pins,graphics,labels,regions,router,destination,netlist)
    audit=validate(destination,nets);audit['drawing']=meta;audit['components']=regions
    destination.with_suffix('.audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(meta,indent=2));print('SVG geometry validation passed.')
    return audit


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--netlist',type=Path,default=HW/'review/system/interfaces.net.xml')
    ap.add_argument('--output',type=Path,default=HW/'review/overview/connected_schematic.svg')
    ap.add_argument('--check-only',action='store_true');args=ap.parse_args()
    if args.check_only:
        nets,*_=load(args.netlist)
        print(json.dumps({k:v for k,v in validate(args.output,nets).items() if k!='nets'},indent=2))
    else:
        compose_connected(args.netlist,args.output)

if __name__=='__main__':main()
