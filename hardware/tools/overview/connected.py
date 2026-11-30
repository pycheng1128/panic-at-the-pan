#!/usr/bin/env python3
"""Flatten the five native sheets into one continuously wired KiCad schematic.

No electrical inference: every terminal and every wire comes from the KiCad XML
netlist. Native symbols keep their library graphics and pins; their locations are
spread out for a deterministic Manhattan router. The routed result is written as a
real single-sheet .kicad_sch (no power symbols, no connecting labels) and KiCad
itself plots it to SVG and PDF. A netlist exported from that flattened sheet must
match the hierarchical netlist pin for pin. No third party Python deps.
"""
from pathlib import Path
import argparse, collections, hashlib, heapq, json, math, os, re, shutil, subprocess, tempfile, uuid, xml.etree.ElementTree as ET

HW = Path(__file__).resolve().parents[2]
PITCH = 1.27
PARALLEL_CLEARANCE = 2
PREFERRED_CLEARANCE = 4
# Native centre spacing is stretched by SPREAD relative to symbol size to admit wire lanes.
SPREAD = 1.5
# Module frames on the page, in router units (1 unit = 0.635 mm): x, y, width, height, heading.
FRAMES = {
 'power_pic32': (490, 140, 920, 603, '01  POWER + TWO PIC32 CORES'),
 'displays': (30, 793, 765, 629, '02  DISPLAYS + LEVEL SHIFTER U2 + LCD'),
 'inputs': (845, 793, 1030, 629, '03  INPUTS + MCP23S17 + BUTTON LAMPS'),
 'actuators': (30, 1472, 765, 511, '04  ACTUATORS'),
 'audio': (845, 1472, 1030, 511, '05  AUDIO'),
}
OFFSETS = {m: (0, 0) for m in FRAMES}   # set by place_modules() before routing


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
def clean(s): return s.replace('~{','/').replace('}','')
def key(ref): return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)',ref)]

def load(netlist):
    root=ET.parse(netlist).getroot()
    nets={n.attrib['name']:[f"{p.attrib['ref']}.{p.attrib['pin']}" for p in n.findall('node')] for n in root.findall('./nets/net')}
    pin_net={p:n for n,ps in nets.items() for p in ps}
    comps={c.attrib['ref']:{'value':c.findtext('value'),'lib':c.find('libsource').attrib['part']} for c in root.findall('./components/comp')}
    pins={}; graphics=[]; labels=[]; obstacles=set(); component_regions={}
    for module in FRAMES:
        ox,oy=OFFSETS[module]
        doc=parse((HW/'sheets'/f'{module}.kicad_sch').read_text())
        libs={s[1]:s for s in children(child(doc,'lib_symbols'),'symbol')}
        for sym in children(doc,'symbol'):
            props={p[1]:p[2] for p in children(sym,'property')}; ref=props['Reference']
            if ref not in comps: continue
            at=child(sym,'at'); sx,sy=float(at[1]),float(at[2]); angle=math.radians(float(at[3]))
            cx,cy=round(sx/PITCH*2*SPREAD)+ox,round(sy/PITCH*2*SPREAD)+oy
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
            title=ref+'  '+comps[ref]['value']
            component_regions[ref]={'module':module,'body':[x1,y1,x2,y2],'pins':terminals,
                                    'title':title,'center':[cx,cy],'angle':float(at[3]),'lib_id':child(sym,'lib_id')[1],'unit':unit}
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
        # KiCad's stroke font advances about one text height per character.
        label=p['net'].rsplit('/',1)[-1];font=min(2.0,(p['lead']-12)/max(1,len(label)*1.0))
        x,y=p['at'];dx,dy=p['direction'];anchor=x+dx*7;width=len(label)*font*1.0
        left,right=(anchor,anchor+width) if dx>0 else (anchor-width,anchor)
        p['wire_label']={'text':label,'font':font,'x':anchor,'y':y-1.2,'anchor':'start' if dx>0 else 'end'}
        for xx in range(math.floor(left)-1,math.ceil(right)+2):
            for yy in range(math.floor(y-3.8),math.ceil(y-.5)):obstacles.add((xx,yy))
    # Titles go last so they also avoid pin numbers and pin-net labels.
    place_titles(component_regions,pins,labels,obstacles)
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

def place_titles(regions,pins,labels,obstacles,fs=3.2):
    """Put each 'REF  value' title just above, below or beside its symbol, wherever it
    clears every other body, title and pin lead; reserve that box for routing."""
    blocked=set(obstacles)
    for p in pins.values():
        (ax,ay),(bx,by)=p['at'],p['access']
        for x in range(min(ax,bx)-1,max(ax,bx)+2):
            for y in range(min(ay,by)-1,max(ay,by)+2): blocked.add((x,y))
    def cells(box,m=0): return {(x,y) for x in range(math.floor(box[0])-m,math.ceil(box[2])+1+m) for y in range(math.floor(box[1])-m,math.ceil(box[3])+1+m)}
    for ref in sorted(regions,key=key):
        r=regions[ref]; x1,y1,x2,y2=r['body']; tw=max(12,len(r['title'])*fs*.58)
        pys=[pins[t]['at'][1] for t in r['pins']]; pxs=[pins[t]['at'][0] for t in r['pins']]
        top=min([y1]+pys); bottom=max([y2]+pys); left=min([x1]+pxs); right=max([x2]+pxs); cx=(x1+x2)/2; cy=(y1+y2)/2
        g=3   # clears the one-unit body margin after rounding to grid cells
        candidates=[(cx-tw/2,top-g-fs,cx+tw/2,top-g),(cx-tw/2,bottom+g,cx+tw/2,bottom+g+fs),
                    (right+g,cy-fs/2,right+g+tw,cy+fs/2),(left-g-tw,cy-fs/2,left-g,cy+fs/2),
                    (cx-tw/2,top-8-fs,cx+tw/2,top-8)]
        # Bodies and leads in `blocked` already carry a one-unit margin.
        box=next((b for b in candidates if not cells(b)&blocked),candidates[-1])
        r['label']=list(box); labels.append(((box[0]+box[2])/2,box[3],r['title'],ref))
        c=cells(box,1); blocked|=c; obstacles|=c


class Router:
    def __init__(self, obstacles, stems, pins):
        self.obstacles=obstacles;self.stems=stems;self.used=collections.defaultdict(dict);self.edges=collections.defaultdict(set)
        self.parallel={1:collections.defaultdict(set),2:collections.defaultdict(set)}
        self.preferred={1:collections.defaultdict(set),2:collections.defaultdict(set)}
        self.w=round(PAGE[0]/MM);self.h=round(PAGE[1]/MM)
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


# ---------------------------------------------------------------- KiCad output
MM = PITCH/2                      # one router grid unit in millimetres (25 mil)
PAGE = (1215, 1330)               # custom page, mm; fits all five module frames + title block
NAMESPACE = uuid.UUID('6f1d5c3e-2b7a-4d0e-9a51-7c2f0e9b4a10')
SHEET_FILES = {m: HW/'sheets'/f'{m}.kicad_sch' for m in FRAMES}

def uid(*key): return str(uuid.uuid5(NAMESPACE, '|'.join(map(str, key))))
def q(s): return json.dumps(s, ensure_ascii=False)
def mm(v): return f'{v*MM:.4f}'.rstrip('0').rstrip('.')   # exact: never round to 6 significant digits

def block_at(text, i):
    depth=0; instr=False; j=i
    while j<len(text):
        c=text[j]
        if instr:
            if c=='\\': j+=2; continue
            if c=='"': instr=False
        elif c=='"': instr=True
        elif c=='(': depth+=1
        elif c==')':
            depth-=1
            if depth==0: return text[i:j+1]
        j+=1
    raise ValueError('unbalanced s-expression')

def library_symbols(lib_ids):
    """Copy each used lib symbol definition verbatim from the native sheets."""
    found={}
    for path in SHEET_FILES.values():
        text=path.read_text(); start=text.index('(lib_symbols')
        libs=block_at(text, start)
        for m in re.finditer(r'\n\s*\(symbol "([^"]+)"', libs):
            name=m.group(1)
            if name in lib_ids and name not in found and ':' in name:
                found[name]=block_at(libs, m.start()+m.group(0).index('('))
    missing=set(lib_ids)-set(found)
    if missing: raise ValueError(f'Library symbols not found: {sorted(missing)}')
    return [found[k] for k in sorted(found)]

def text_item(value, x, y, size, key, bold=False, justify='left', angle=0):
    b=' (bold yes)' if bold else ''
    return (f'(text {q(value)} (exclude_from_sim no) (at {mm(x)} {mm(y)} {angle}) '
            f'(effects (font (size {size} {size}){b}) (justify {justify})) (uuid "{uid("text",key)}"))')

def field(name, value, x, y, angle, size, justify, hide=False, bold=False):
    h=' (hide yes)' if hide else ''; b=' (bold yes)' if bold else ''
    j=f' (justify {justify})' if justify else ''
    return f'(property {q(name)} {q(value)} (at {mm(x)} {mm(y)} {angle}) (effects (font (size {size} {size}){b}){j}{h}))'

def short_names(nets):
    """Readable label per net; full hierarchical name only where short names collide."""
    shorts=collections.Counter(n.rsplit('/',1)[-1] for n in nets)
    return {n:(n.rsplit('/',1)[-1] if shorts[n.rsplit('/',1)[-1]]==1 else n) for n in nets}

def write_kicad(nets, pins, regions, router, destination, root_uuid):
    stem=destination.stem; items=[]
    flip={0:('left','right'),90:('right','left'),180:('left','right'),270:('right','left')}
    # 1. components: native lib symbol, placement from the router layout
    for ref,r in sorted(regions.items(), key=lambda kv: key(kv[0])):
        (cx,cy),ang=r['center'],int(r['angle'])%360
        lx1,ly1,lx2,ly2=r['label']; title_y=(ly1+ly2)/2
        ref_txt,_,value=r['title'].partition('  ')
        left,right=flip[ang]
        tsize=1.1; vx=lx1+(len(ref_txt)+2)*tsize*1.0/MM
        items.append(
            f'(symbol (lib_id {q(r["lib_id"])}) (at {mm(cx)} {mm(cy)} {ang}) (unit {r["unit"]}) (exclude_from_sim no) '
            f'(in_bom yes) (on_board yes) (dnp no) (uuid "{uid("sym",ref)}") '
            + field('Reference',ref_txt,lx1,title_y,ang,tsize,left,bold=True)+' '
            + field('Value',value,vx,title_y,ang,tsize,left)+' '
            + field('Footprint','',cx,cy,0,1.27,None,hide=True)+' '+field('Datasheet','',cx,cy,0,1.27,None,hide=True)+' '
            + f'(instances (project {q(stem)} (path "/{root_uuid}" (reference {q(ref_txt)}) (unit {r["unit"]})))))')
    # 2. wires and junctions, straight from the router's per-net edge graphs
    wires=junctions=0
    for name in sorted(router.edges):
        lines,adj=segments(router.edges[name])
        for a,b in lines:
            items.append(f'(wire (pts (xy {mm(a[0])} {mm(a[1])}) (xy {mm(b[0])} {mm(b[1])})) (stroke (width 0) (type default)) (uuid "{uid("w",name,a,b)}"))'); wires+=1
        for p,nb in sorted(adj.items()):
            if len(nb)>2:
                items.append(f'(junction (at {mm(p[0])} {mm(p[1])}) (diameter 0) (color 0 0 0 0) (uuid "{uid("j",name,p)}"))'); junctions+=1
    # 3. no-connect flags
    for ident,p in sorted(pins.items()):
        if p['net'].startswith('unconnected-'):
            items.append(f'(no_connect (at {mm(p["at"][0])} {mm(p["at"][1])}) (uuid "{uid("nc",ident)}"))')
    # 4. net names: local labels sit ON their own net's wire, so they only name it
    names=short_names(nets); labelled=set(); label_count=0
    def label(name, x, y, angle, size, key_):
        nonlocal label_count; label_count+=1
        just='right bottom' if angle in (180,270) else 'left bottom'
        items.append(f'(label {q(names[name])} (at {mm(x)} {mm(y)} {angle}) (effects (font (size {size} {size})) (justify {just})) (uuid "{uid("lbl",key_)}"))')
    for ident,p in sorted(pins.items()):
        if 'wire_label' not in p or p['net'].startswith(('unconnected-','Net-(')): continue
        x,y=p['at']; dx,_=p['direction']; size=round(min(1.27,p['wire_label']['font']*MM),2)
        label(p['net'], x+dx*7, y, 0 if dx>0 else 180, size, ident); labelled.add(p['net'])
    taken=set()
    for name in sorted(router.edges):
        if name in labelled or name.startswith('Net-(') or len(nets[name])<2: continue
        lines,_=segments(router.edges[name]); text_=names[name]; size=1.0
        need=math.ceil((len(text_)*size*1.0+1.5)/MM); band=4
        for a,b in sorted(lines, key=lambda ab: -(abs(ab[1][0]-ab[0][0])+abs(ab[1][1]-ab[0][1]))):
            if abs(b[0]-a[0])+abs(b[1]-a[1])<need+6: continue
            horizontal=a[1]==b[1]; lo,hi=(min(a[0],b[0]),max(a[0],b[0])) if horizontal else (min(a[1],b[1]),max(a[1],b[1]))
            placed=False
            for start in range(lo+3, hi-need-2, 3):
                if horizontal: cells=[(x,a[1]-d) for x in range(start,start+need+1) for d in range(1,band+1)]
                else: cells=[(a[0]-d,y) for y in range(start,start+need+1) for d in range(1,band+1)]
                if any(c in router.used or c in router.obstacles or c in taken for c in cells): continue
                taken.update(cells)
                if horizontal: label(name,start,a[1],0,size,('seg',name))
                else: label(name,a[0],start+need,90,size,('seg',name))
                placed=True; break
            if placed: break
    # 5. module frames, headings and notes (plain KiCad graphics)
    for module,(fx,fy,fw,fh,title) in FRAMES.items():
        items.append(f'(rectangle (start {mm(fx)} {mm(fy)}) (end {mm(fx+fw)} {mm(fy+fh)}) (stroke (width 0.3) (type dash)) (fill (type none)) (uuid "{uid("frame",module)}"))')
        items.append(text_item(title, fx+12, fy+22, 4, ('heading',module), bold=True))
    items.append(text_item('PANIC AT THE PAN  /  ALL-WIRE SCHEMATIC', 35, 34, 10, 'title', bold=True))
    notes=[
      'All five KiCad sheets flattened onto one page. Every net is drawn as wire: no power symbols or labels are needed to connect.',
      'Dots are junctions. Wires that cross without a dot are not connected. X = intentionally unconnected. Labels only name the wire they sit on.',
      'U1 = PIC1: game, E-ink pan, score/timer strips, joystick, spoon + treat servos.  U4 = PIC2: MCP23S17 buttons and lamps, ultrasonic, LCD heat screen, audio.',
      'Power: regulated 3.3 V logic; 5 V load rail (strips, buffers, treat servo, sensor, amplifier); separate 5 V for the spoon servo (J41); 12 V for the button lamps.',
      'Provisional values: lamp series resistors R29 / R38, audio filter, ultrasonic model. Generated by hardware/tools/shared/review.py from the native sheets.',
    ]
    for i,line in enumerate(notes): items.append(text_item(line, 35, 62+i*11, 2.5, ('note',i)))
    title_block=(f'(title_block (title "Panic at the Pan - all-wire schematic") (date "2026-11-26") (rev "Final") '
                 f'(company "ME218a Team 12") (comment 1 "Flattened from the five native sheets; netlist-checked against the hierarchy."))')
    body=(f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{root_uuid}") '
          f'(paper "User" {PAGE[0]} {PAGE[1]}) {title_block}\n(lib_symbols\n'
          + '\n'.join(library_symbols({r['lib_id'] for r in regions.values()})) + ')\n'
          + '\n'.join(items) + f'\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n')
    destination.write_text(body)
    return {'components':len(regions),'wires':wires,'junctions':junctions,'labels':label_count,
            'no_connects':sum(p['net'].startswith('unconnected-') for p in pins.values())}

def kicad_cli(cli=None):
    cli=cli or os.environ.get('KICAD_CLI') or shutil.which('kicad-cli')
    if not cli:
        candidate='/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
        if Path(candidate).exists(): cli=candidate
    if not cli: raise RuntimeError('Install KiCad or set KICAD_CLI.')
    return cli

def partition(netlist):
    root=ET.parse(netlist).getroot()
    groups=[frozenset(f"{p.attrib['ref']}.{p.attrib['pin']}" for p in n.findall('node')) for n in root.findall('./nets/net')]
    return {g for g in groups if len(g)>1}, {g for g in groups if len(g)==1}, {c.attrib['ref'] for c in root.findall('./components/comp')}

def verify(cli, sch, native_netlist):
    """KiCad re-derives connectivity from the flattened drawing; it must equal the hierarchy."""
    with tempfile.TemporaryDirectory(prefix='pan-flat-') as tmp:
        flat=Path(tmp)/'flat.net.xml'
        subprocess.run([cli,'sch','export','netlist','--format','kicadxml','-o',str(flat),str(sch)],check=True,capture_output=True)
        a_multi,a_single,a_refs=partition(native_netlist); b_multi,b_single,b_refs=partition(flat)
    if a_refs!=b_refs: raise ValueError(f'Component mismatch: {sorted(a_refs^b_refs)}')
    if a_multi!=b_multi:
        raise ValueError(f'Flattened connectivity differs. Missing: {[sorted(g) for g in a_multi-b_multi][:4]} Extra: {[sorted(g) for g in b_multi-a_multi][:4]}')
    if a_single!=b_single: raise ValueError('Unconnected-pin set differs')
    return {'netlist_equivalent':True,'connected_nets':len(a_multi),'single_pin_nets':len(a_single),'components':len(a_refs)}

def place_modules(netlist, margin=40, heading=40):
    """Centre each module's components (bodies, titles, pin leads) inside its frame."""
    for m in FRAMES: OFFSETS[m]=(0,0)
    _,pins,_,_,_,_,regions=load(netlist); ext={}
    for r in regions.values():
        xs=[r['body'][0],r['body'][2],r['label'][0],r['label'][2]]+[pins[t]['access'][0] for t in r['pins']]
        ys=[r['body'][1],r['body'][3],r['label'][1],r['label'][3]]+[pins[t]['access'][1] for t in r['pins']]
        e=ext.setdefault(r['module'],[min(xs),min(ys),max(xs),max(ys)])
        e[:]=[min(e[0],min(xs)),min(e[1],min(ys)),max(e[2],max(xs)),max(e[3],max(ys))]
    for m,(fx,fy,fw,fh,_) in FRAMES.items():
        x1,y1,x2,y2=ext[m]
        if x2-x1+2*margin>fw or y2-y1+margin+heading>fh: raise ValueError(f'{m} does not fit its frame: {x2-x1:.0f} x {y2-y1:.0f}')
        ox=fx+(fw-(x2-x1))/2-x1; oy=fy+heading+(fh-heading-(y2-y1))/2-y1
        OFFSETS[m]=(2*round(ox/2),2*round(oy/2))

def compose_connected(netlist, destination, cli=None):
    """Route, write <stem>.kicad_sch, verify it with KiCad, then plot <stem>.svg and .pdf."""
    netlist,destination=Path(netlist),Path(destination); cli=kicad_cli(cli)
    place_modules(netlist)
    nets,pins,graphics,labels,obstacles,stems,regions=load(netlist)
    router=Router(obstacles,stems,pins)
    order=sorted((n for n in nets if not n.startswith('unconnected-')),key=lambda n:(-len(nets[n]),n))
    for i,name in enumerate(order):
        print(f'Routing {i+1}/{len(order)}: {name} ({len(nets[name])} pins)',flush=True)
        router.net(name,nets[name],pins)
    crossings=0
    for p,owners in router.used.items():
        if len(owners)<2: continue
        if len(owners)!=2 or set(owners.values())!={1,2}: raise RuntimeError(f'Illegal geometric crossing: {p} {owners}')
        crossings+=1
    sch=destination.with_suffix('.kicad_sch')
    drawing=write_kicad(nets,pins,regions,router,sch,uid('root',hashlib.sha256(netlist.read_bytes()).hexdigest()))
    audit=verify(cli,sch,netlist)
    out=destination.parent
    subprocess.run([cli,'sch','export','svg','-o',str(out)+os.sep,str(sch)],check=True,capture_output=True)
    subprocess.run([cli,'sch','export','pdf','-o',str(destination.with_suffix('.pdf')),str(sch)],check=True,capture_output=True)
    if not destination.exists(): raise RuntimeError(f'KiCad did not plot {destination}')
    audit.update({'drawing':drawing,'crossings_without_connection':crossings,'terminals':len(pins),
                  'native_netlist_sha256':hashlib.sha256(netlist.read_bytes()).hexdigest(),
                  'page_mm':list(PAGE),'grid_mm':MM,'plotted_by':'kicad-cli sch export svg / pdf'})
    destination.with_suffix('.audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2)); print('Flattened KiCad schematic matches the hierarchical netlist.')
    return audit


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--netlist',type=Path,default=HW/'review/system/interfaces.net.xml')
    ap.add_argument('--output',type=Path,default=HW/'review/overview/connected_schematic.svg')
    ap.add_argument('--kicad-cli',default=None); args=ap.parse_args()
    compose_connected(args.netlist,args.output,args.kicad_cli)

if __name__=='__main__':main()
