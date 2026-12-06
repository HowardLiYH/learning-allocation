"""Manim scene renderer for timed, narrated paper tutorials.

Set TUTORIAL=learning|finance, SCENE_ID=01-01. Sources never fit a learner.
"""
import os,json,math,textwrap
from pathlib import Path
from manim import *
import numpy as np

ROOT=Path(__file__).resolve().parent
config.background_color='#0D1320'
WHITE_='#F3F5FA'; MUTED='#94A3B8'; DIM='#39475D'; BLUE_='#67C7F5'; GOLD='#F1BF70'; MINT='#83E5C4'; RED_='#F18B98'

def txt(s,size=25,color=WHITE_,width=None):
    t=Text(s,font='Avenir Next',font_size=size,color=color)
    if width and t.width>width:t.scale_to_fit_width(width)
    return t

def format_equation(s):
    if len(s)>68 and (r'\quad' in s or r'\qquad' in s):
        s=r'\begin{gathered}'+s.replace(r'\qquad',r'\\').replace(r'\quad',r'\\')+r'\end{gathered}'
    return s

def equation(s,maxwidth=12,maxheight=2.7):
    s=format_equation(s)
    t=MathTex(s,font_size=36,color=WHITE_)
    if t.width>maxwidth:t.scale_to_fit_width(maxwidth)
    if t.height>maxheight:t.scale_to_fit_height(maxheight)
    return t

def edge(a,b,color=DIM):return Line(a,b,color=color,stroke_width=2)

class Walkthrough(Scene):
    def construct(self):
        name=os.environ.get('TUTORIAL','learning');ident=os.environ.get('SCENE_ID','01-01')
        self.project=name
        script=json.loads((ROOT/'output'/f'{name}-timing.json').read_text())
        ch=next(c for c in script['chapters'] if any(s['id']==ident for s in c['scenes']))
        sc=next(s for s in ch['scenes'] if s['id']==ident)
        ci=int(ident.split('-')[0]);self.sc=sc
        brand='LEARNING ALLOCATION' if name=='learning' else 'FINANCIAL RISK AND CONTROL'
        kicker=txt(f'{brand}   /   {ci:02}  {ch["title"]}',16,MUTED,width=12.8).move_to([0,3.65,0])
        title=txt(sc['title'],34,width=12.6).move_to([0,2.98,0])
        source=txt(ch['source'],13,MUTED,width=12.8).move_to([0,-3.76,0])
        note=txt(sc['note'],14,MUTED,width=12.5).move_to([0,-2.63,0])
        self.add(kicker,title,source,note)
        self.caption_index=None
        self.caption_group=VGroup()
        self.caption_cache=[]
        for cap in sc['captions']:
            t=txt(textwrap.fill(cap['text'],width=72),22,width=12.4).move_to([0,-3.13,0])
            if t.height>.64:t.scale_to_fit_height(.64)
            self.caption_cache.append(t)
        self.add(self.caption_group)
        self.layout_checks=[]
        visual,animator=self.make_visual(sc)
        ismath=sc['visual']=='math'
        if visual:
            visual.move_to([-3.65,0,0])
            if visual.width>5.6:visual.scale_to_fit_width(5.6)
            if visual.height>4.6:visual.scale_to_fit_height(4.6)
            self.play(FadeIn(visual),run_time=.45)
        else:self.wait(.45)
        # Burned captions are timed to measured narration sentences.
        # The final package also includes selectable subtitles and WebVTT.
        current=None;previous=None
        for i,step in enumerate(sc['steps']):
            self.wait_to(step['start'])
            eq=equation(step['eq'],12.3 if ismath else 6.2,3.0 if ismath else 3.3)
            eq.move_to([0 if ismath else 3.3,.15 if ismath else .25,0])
            if eq.get_left()[0]<-6.9 or eq.get_right()[0]>6.9 or eq.get_top()[1]>2.5 or eq.get_bottom()[1]<-2.45:
                raise ValueError(f'Equation outside safe area: {ident}/{i}')
            self.layout_checks.append(dict(step=i,eq_width=float(eq.width),eq_height=float(eq.height),max_y=float(eq.get_top()[1]),min_y=float(eq.get_bottom()[1])))
            if current is None:self.play(Write(eq),run_time=1.2)
            else:
                if previous:self.remove(previous)
                # Each step retains its needed premises explicitly; do not shrink a whole derivation into a faint ghost.
                # Clear the old formula before revealing the next; no double-exposure of equations.
                self.play(FadeOut(current),run_time=.30)
                self.play(FadeIn(eq),run_time=.55)
            current=eq
            # Motion illustrates an actual relationship, rather than decorative slide transitions.
            if animator:animator(i,visual)
            self.wait_to(step['end'])
        self.wait_to(sc['duration'])
        out=ROOT/'output'/'layout';out.mkdir(exist_ok=True)
        (out/f'{name}-{ident}.json').write_text(json.dumps(self.layout_checks))

    def wait_to(self,t):
        self.refresh_caption()
        while t-self.time>.001:
            boundaries=[v for c in self.sc['captions'] for v in (c['start'],c['end']) if v>self.time+.02]
            stop=min([t]+boundaries)
            frames=max(1,round((stop-self.time)*config.frame_rate))
            self.wait(frames/config.frame_rate)
            self.refresh_caption()

    def refresh_caption(self,*_):
        if not hasattr(self,'caption_group'):return
        index=next((i for i,c in enumerate(self.sc['captions']) if c['start']<=self.time<c['end']),None)
        if index!=self.caption_index:
            self.caption_group.remove(*list(self.caption_group))
            if index is not None:self.caption_group.add(self.caption_cache[index])
            self.caption_index=index

    def play(self,*args,**kwargs):
        if hasattr(self,'caption_group'):self.caption_group.add_updater(self.refresh_caption)
        super().play(*args,**kwargs)
        if hasattr(self,'caption_group'):
            self.caption_group.clear_updaters();self.refresh_caption()

    def make_visual(self,sc):
        kind=sc['visual'];state={}
        if kind=='math':return None,None
        g=VGroup()
        def animate(i,vis):pass
        if kind=='architecture':
            rows=[('A',[32]),('F',[16,16]),('C',[8,8,8,8]),('D',[8,8,8,8])]
            blocks=[]
            for j,(l,widths) in enumerate(rows):
                y=1.6-j*1.05;g.add(txt(l,23).move_to([-2.55,y,0]))
                left=-2.05
                for k,w in enumerate(widths):
                    size=w/32*4
                    box=RoundedRectangle(width=size-.06,height=.62,corner_radius=.07,color=MINT if j==3 and k==0 else BLUE_,stroke_width=2).move_to([left+size/2,y,0])
                    g.add(box,txt(str(w),19).move_to(box));blocks.append(box);left+=size
            g.add(txt('Widths • equal 448 expert parameters',15,MUTED).move_to([0,-2.45,0]))
            def animate(i,vis):self.play(LaggedStart(*[Indicate(b,color=MINT,scale_factor=1.03) for b in blocks],lag_ratio=.05),run_time=1.5)
        elif kind in ('network','batch'):
            finance=self.project=='finance'
            coords=[(-1.75,0),(0,0),(1.75,0)] if finance else [(-1.4,.5),(1.4,.5),(-1.4,-1.1),(1.4,-1.1)]
            centers=[np.array([x,y,0]) for x,y in coords]
            circles=[]
            for j,c in enumerate(centers):
                sh=Circle(radius=.49,color=DIM,stroke_width=2).set_fill('#172235',opacity=1).move_to(c)
                ns=VGroup(*[Dot(c+[dx,dy,0],radius=.035,color=MUTED) for dx,dy in [(-.2,.15),(-.2,-.15),(.03,0),(.22,.15),(.22,-.15)]])
                es=VGroup(*[edge(ns[a].get_center(),ns[b].get_center()) for a,b in [(0,2),(1,2),(2,3),(2,4)]])
                circles.append(sh);g.add(sh,es,ns,txt(f'Module {j}',17,MUTED).next_to(sh,DOWN,buff=.12))
            top=txt('Shared base + routed corrections' if finance else 'Observable input',18,BLUE_,width=5.5).move_to([0,2,0]);g.add(top)
            lines=VGroup(*[edge(top.get_bottom()+DOWN*.1,c+UP*.5) for c in centers]);g.add_to_back(lines)
            if kind=='architecture':g.add(txt('Whole networks → smaller modules',16,MINT).move_to([0,-2.25,0]))
            def animate(i,vis):
                active=[0,1,2] if finance else sc.get('active',([0,1] if i==0 else ([2,3] if i==1 else [0,1,2,3])))
                if kind=='batch' and 'active' not in sc:active=[0,1] if i==0 else [0,1,2,3]
                self.play(*[c.animate.set_stroke(MINT if j in active else DIM,width=3 if j in active else 2).set_fill(MINT if j in active else '#172235',opacity=.12 if j in active else 1) for j,c in enumerate(circles)],run_time=.65)
                self.play(*[ShowPassingFlash(lines[j].copy().set_color(BLUE_).set_stroke(width=4),time_width=.7) for j in active],run_time=1.0)
        elif kind in ('timeline','cards'):
            labels=sc.get('labels',['Observe','Model','Evaluate','Interpret'])
            boxes=[]
            for j,l in enumerate(labels):
                y=1.65-j*1.05
                box=RoundedRectangle(width=4.9,height=.67,corner_radius=.12,color=DIM,stroke_width=1.8).move_to([0,y,0])
                t=txt(l,21,WHITE_,width=4.5).move_to(box);g.add(box,t);boxes.append(box)
                if j:g.add(Arrow(boxes[j-1].get_bottom(),box.get_top(),buff=.06,color=DIM,stroke_width=2,max_tip_length_to_length_ratio=.3))
            def animate(i,vis):
                for j in range(len(boxes)):
                    self.play(boxes[j].animate.set_stroke([BLUE_,GOLD,MINT,RED_][j%4],width=3),run_time=.28)
        elif kind=='vector':
            values=['0.6','0.2','−0.4','0.3','0.5','−0.1','0.7']
            cells=[]
            for j,v in enumerate(values):
                r=RoundedRectangle(width=1.0,height=.46,corner_radius=.06,color=DIM,fill_color='#172235',fill_opacity=1).move_to([-.65,1.55-j*.5,0]);t=txt(v,20).move_to(r);g.add(r,t,txt(f'z{j+1}',17,MUTED).next_to(r,LEFT));cells.append(VGroup(r,t))
            g.add(txt('One sample',22,BLUE_).move_to([.8,2.1,0]),txt('7 observed coordinates',18,MUTED).move_to([.6,-2.15,0]))
            def animate(i,vis):self.play(LaggedStart(*[Indicate(c,color=BLUE_,scale_factor=1.03) for c in cells],lag_ratio=.08),run_time=1.5)
        elif kind in ('projection','worked_projection'):
            ax=Axes(x_range=[-1,1,.5],y_range=[-1,1,.5],x_length=4.1,y_length=4.1,tips=False,axis_config={'color':DIM,'stroke_width':1.5})
            q0=np.array([1,1])/np.sqrt(2);q1=np.array([1,-1])/np.sqrt(2);z=np.array([.6,.2])
            p0=(q0@z)*q0;p1=(q1@z)*q1
            vectors=VGroup(Arrow(ax.c2p(0,0),ax.c2p(*q0),buff=0,color=BLUE_),Arrow(ax.c2p(0,0),ax.c2p(*q1),buff=0,color=MINT))
            g.add(ax,vectors,txt('q₀',21,BLUE_).move_to(ax.c2p(.83,.83)),txt('q₁',21,MINT).move_to(ax.c2p(.83,-.83)))
            # The actual directions are perpendicular; the projections use the actual sample.
            corner=np.array([0.,0.]);u=.12*q0;v=.12*q1
            g.add(Line(ax.c2p(*u),ax.c2p(*(u+v)),color=MUTED),Line(ax.c2p(*(u+v)),ax.c2p(*v),color=MUTED))
            point=VGroup(Dot(ax.c2p(*z),color=GOLD),txt('z = (0.6, 0.2)',16,GOLD).move_to(ax.c2p(-.35,.90)))
            guides=VGroup(DashedLine(ax.c2p(*z),ax.c2p(*p0),color=GOLD),DashedLine(ax.c2p(*z),ax.c2p(*p1),color=GOLD),Dot(ax.c2p(*p0),radius=.045,color=BLUE_),Dot(ax.c2p(*p1),radius=.045,color=MINT))
            foot=txt('a₀ = 0.565685     a₁ = 0.282843',16,MUTED,width=5.3).move_to([0,-2.45,0])
            g.add(point,guides,foot)
            if kind=='worked_projection':point.set_opacity(0);guides.set_opacity(0);foot.set_opacity(0)
            else:foot.become(txt('2D example • projection, not coordinate selection',14,MUTED,width=5.3).move_to(foot))
            def animate(i,vis):
                if kind=='worked_projection' and i==1:self.play(point.animate.set_opacity(1),run_time=.7)
                if kind=='worked_projection' and i==2:self.play(guides.animate.set_opacity(1),foot.animate.set_opacity(1),run_time=.9)
                if kind=='projection':self.play(Indicate(point,color=GOLD,scale_factor=1.03),run_time=.7)
        elif kind=='orthogonal':
            ax=Axes(x_range=[-1.3,1.3,.5],y_range=[-1.3,1.3,.5],x_length=4.1,y_length=4.1,tips=False,axis_config={'color':DIM,'stroke_width':1.5})
            fixed=Arrow(ax.c2p(0,0),ax.c2p(1,0),buff=0,color=BLUE_)
            moving=Arrow(ax.c2p(0,0),ax.c2p(1/np.sqrt(2),1/np.sqrt(2)),buff=0,color=MINT)
            label=txt('q₁',21,MINT).move_to(ax.c2p(.8,.95))
            g.add(ax,fixed,moving,label,txt('q₀',21,BLUE_).move_to(ax.c2p(1.1,-.2)),txt('Unit vectors • dot product becomes zero',15,MUTED,width=5.3).move_to([0,-2.35,0]))
            def animate(i,vis):
                if i==0:self.play(Transform(moving,Arrow(ax.c2p(0,0),ax.c2p(0,1),buff=0,color=MINT)),label.animate.move_to(ax.c2p(.2,1.12)),run_time=1.8)
        elif kind=='gradient':
            ax=Axes(x_range=[-2,2,1],y_range=[-2,2,1],x_length=4.3,y_length=4.3,tips=False,axis_config={'color':DIM,'stroke_width':1.5})
            r=Arrow(ax.c2p(0,0),ax.c2p(1,0),buff=0,color=GOLD)
            original=Arrow(ax.c2p(0,0),ax.c2p(-1,2),buff=0,color=BLUE_)
            moving=original.copy();label=txt('g',21,BLUE_).move_to(ax.c2p(-1.3,1.75))
            projected_label=MathTex(r'\tilde g',font_size=29,color=MINT).move_to(ax.c2p(.35,1.7)).set_opacity(0)
            g.add(ax,r,original,moving,label,projected_label,DashedLine(ax.c2p(0,-1.8),ax.c2p(0,1.8),color=DIM),txt('r',21,GOLD).move_to(ax.c2p(1.25,-.25)))
            def animate(i,vis):
                if i==1:
                    original.set_opacity(.55)
                    self.play(Transform(moving,Arrow(ax.c2p(0,0),ax.c2p(0,2),buff=0,color=MINT)),projected_label.animate.set_opacity(1),run_time=1.5)
        elif kind=='covariance':
            ax=Axes(x_range=[-2,2,1],y_range=[-2,2,1],x_length=4.0,y_length=4.0,tips=False,axis_config={'color':DIM,'stroke_width':1.5})
            worked=sc['title']=='Calculate the effect of correlation'
            def contour(rho):
                unit=np.linalg.norm(ax.c2p(1,0)-ax.c2p(0,0))
                return Ellipse(width=2.5*unit*np.sqrt(1+rho),height=2.5*unit*np.sqrt(1-rho),color=BLUE_).rotate(PI/4).move_to(ax.c2p(0,0))
            ellipse=contour(0 if worked else .5)
            label=txt('ρ = 0' if worked else 'Illustrative ρ = 0.5',19,BLUE_).move_to([0,2.25,0])
            g.add(ax,ellipse,Arrow(ax.c2p(0,0),ax.c2p(.9,.9),buff=0,color=MINT),txt('b direction',15,MINT).move_to(ax.c2p(-.9,1.65)),label,txt('Equal marginal scales • illustrative contours',14,MUTED,width=5.4).move_to([0,-2.35,0]))
            def animate(i,vis):
                if worked and i==1:
                    target=contour(.5);nextlabel=txt('ρ = 0.5',19,BLUE_).move_to(label)
                    self.play(Transform(ellipse,target),Transform(label,nextlabel),run_time=1.5)
        elif kind in ('sine','qlike','normalized_qlike','riskcurve','returns'):
            if kind=='sine':xr=[-3,3,1];yr=[-1.7,1.7,1];fn=lambda x:np.sin(1.5*x);lo,hi=-2.8,2.8;lab='Projection a → sine output';value=.8
            elif kind=='riskcurve':xr=[0,.0021,.001];yr=[0,.85,.25];fn=lambda x:min(.75,(.1/np.sqrt(365))/np.sqrt(max(x,1e-12)));lo,hi=0,.002;lab='Forecast variance h → exposure s';value=.0004
            elif kind in ('qlike','normalized_qlike'):xr=[.15,4.2,1];yr=[0,2.6,1];fn=lambda x:x-np.log(x)-1;lo,hi=.2,4;lab='Ratio r = realized / forecast variance';value=1
            else:xr=[0,4,1];yr=[-.02,.025,.01];fn=lambda x:.016*np.sin(2*x)-.004*np.cos(3*x);lo,hi=0,4;lab='Illustrative return path';value=1
            ax=Axes(x_range=xr,y_range=yr,x_length=4.7,y_length=3.6,tips=False,axis_config={'color':DIM,'stroke_width':1.5})
            curve=ax.plot(fn,x_range=[lo,hi],color=BLUE_,use_smoothing=True)
            dot=Dot(ax.c2p(value,fn(value)),color=GOLD,radius=.06)
            guides=VGroup(DashedLine(ax.c2p(value,0),ax.c2p(value,fn(value)),color=GOLD,stroke_width=1.5),DashedLine(ax.c2p(0,fn(value)),ax.c2p(value,fn(value)),color=GOLD,stroke_width=1.5))
            def marker_text(v,f):
                if kind=='riskcurve':return f'h = {v:.4f}     s = {f(v):.6f}'
                if kind=='sine':return f'a = {v:.1f}     output = {f(v):.4f}'
                if kind in ('qlike','normalized_qlike'):return f'r = {v:g}     Q = {f(v):.3f}'
                return 'Illustrative samples, not observed prices'
            marker=txt(marker_text(value,fn),16,GOLD,width=5.3).move_to([0,-2.15,0])
            g.add(ax,curve,guides,dot,txt(lab,15,MUTED,width=5.4).move_to([0,-2.55,0]),marker)
            if kind in ('qlike','normalized_qlike'):
                label='Blue: normalized QLIKE' if kind=='normalized_qlike' else 'Blue: normalized QLIKE   Mint: decision loss'
                g.add(txt(label,13,MUTED,width=5.3).move_to([0,2.15,0]))
                if kind=='qlike':g.add(ax.plot(lambda x:(np.sqrt(x)-1)**2,x_range=[lo,hi],color=MINT))
            def animate(i,vis):
                v=value;f=fn
                if kind=='riskcurve' and sc['title']=='Compute an exposure by hand' and i==2:v=.0016
                if kind=='normalized_qlike' and i==2:v=4
                if kind=='qlike' and i>=1:v=4
                if kind=='sine' and sc['title']=='Unit variance, not unit amplitude' and i==1:
                    f=lambda x:np.sin(1.5*x)/np.sqrt((1-np.exp(-4.5))/2)
                    self.play(Transform(curve,ax.plot(f,x_range=[lo,hi],color=BLUE_,use_smoothing=True)),run_time=.9)
                target=VGroup(DashedLine(ax.c2p(v,0),ax.c2p(v,f(v)),color=GOLD,stroke_width=1.5),DashedLine(ax.c2p(0,f(v)),ax.c2p(v,f(v)),color=GOLD,stroke_width=1.5))
                self.play(dot.animate.move_to(ax.c2p(v,f(v))),Transform(guides,target),Transform(marker,txt(marker_text(v,f),16,GOLD,width=5.3).move_to(marker)),run_time=.8)
        elif kind=='matching':
            cells=[]
            for j,l in enumerate(['A','B','C','D']):g.add(txt(l,22,BLUE_).move_to([-1.2+j*.95,1.5,0]))
            for row,values in enumerate([[.1,.2,.3,.9],[.8,.7,.6,.1]]):
                g.add(txt(f'Expert {row}',17,MUTED).move_to([-2.15,.65-row*1.05,0]))
                for j,v in enumerate(values):
                    box=RoundedRectangle(width=.8,height=.72,corner_radius=.06,color=DIM,fill_color='#172235',fill_opacity=1).move_to([-1.2+j*.95,.65-row*1.05,0])
                    g.add(box,txt(f'{v:.1f}',24).move_to(box));cells.append(box)
            footer=txt('Quality losses • lower is better',16,MUTED,width=5.1).move_to([0,-1.6,0]);g.add(footer)
            def animate(i,vis):
                if i==0:return
                mapping=[0,0,1,1] if i==1 else [0,0,0,1]
                self.play(*[box.animate.set_stroke(MINT if mapping[j%4]==j//4 else DIM,width=3).set_fill(MINT if mapping[j%4]==j//4 else '#172235',opacity=.2 if mapping[j%4]==j//4 else 1) for j,box in enumerate(cells)],run_time=.9)
                message='Balanced: two parents per expert' if i==1 else 'Nonempty: three parents and one parent'
                self.play(Transform(footer,txt(message,16,MUTED,width=5.1).move_to(footer)),run_time=.4)
        elif kind=='softmax_example':
            for j,t in enumerate(['Logit','Exp(logit)','Weight']):g.add(txt(t,18,MUTED).move_to([-1.8+j*1.8,1.55,0]))
            weights=[]
            for i,(score,value,weight) in enumerate([('log 6','6','0.6'),('log 3','3','0.3'),('log 1','1','0.1')]):
                y=.7-i*.85
                g.add(txt(score,23,BLUE_).move_to([-1.8,y,0]),txt(value,23,GOLD).move_to([0,y,0]))
                w=txt(weight,23,MINT).move_to([1.8,y,0]);weights.append(w);w.set_opacity(0);g.add(w)
            foot=txt('Exponentiate, add, then divide',17,MUTED,width=5.2).move_to([0,-2,0]);g.add(foot)
            def animate(i,vis):
                if i==1:self.play(*[w.animate.set_opacity(1) for w in weights],run_time=.8)
        elif kind=='components':
            rows=[('A₀',[(0,1)]),('B',[(0,1),(1,.5)]),('C',[(0,1),(2,.5)]),('D',[(3,1),(4,1)]),('A₁',[(0,1),(4,1)])]
            colors=[BLUE_,MINT,'#B298F1',GOLD,RED_]
            blocks=[]
            for j,(l,parts) in enumerate(rows):
                y=1.7-j*.8;g.add(txt(l,22).move_to([-2.4,y,0]));left=-1.8
                for component,w in parts:
                    box=Rectangle(width=1.5*w,height=.45,stroke_width=0,fill_color=colors[component],fill_opacity=.6).move_to([left+1.5*w/2,y,0]);g.add(box,txt(f'h{component}',17).move_to(box));blocks.append(box);left+=1.5*w+.08
            g.add(txt('Hidden functions ≠ neural experts',16,MUTED,width=5).move_to([0,-2.5,0]))
            def animate(i,vis):self.play(LaggedStart(*[Indicate(b,scale_factor=1.06) for b in blocks],lag_ratio=.08),run_time=2)
        elif kind=='bars':
            vals=sc['values'];labs=sc['labels'];maximum=max(abs(v) for v in vals)*1.15 or 1
            signed=any(v<0 for v in vals)
            if signed:g.add(Line([.15,2.1,0],[.15,-1.8,0],color=GOLD,stroke_width=1.5),txt('0',16,GOLD).move_to([.15,-2.05,0]))
            for j,(v,l) in enumerate(zip(vals,labs)):
                y=1.5-j*min(1.35,3.8/len(vals)) if signed else 1.8-j*min(.7,3.8/len(vals))
                w=(1.8 if signed else 3.1)*abs(v)/maximum
                origin=.15 if signed else -.7
                bar=Rectangle(width=max(w,.015),height=.27,stroke_width=0,fill_color=MINT if v<0 else BLUE_,fill_opacity=.8).move_to([origin+(-w/2 if v<0 else w/2),y,0])
                label=txt(l,16,MUTED,width=1.2).move_to([-2.6,y,0]) if signed else txt(l,15,MUTED,width=1.6).move_to([-1.65,y,0])
                g.add(label,bar,txt(f'{v:g}',15,WHITE_).next_to(bar,LEFT if v<0 else RIGHT,buff=.1))
            g.add(txt('Exact saved values • labels give units',13,MUTED).move_to([0,-2.5,0]))
            def animate(i,vis):self.play(Indicate(vis,color=MINT,scale_factor=1.02),run_time=1)
        elif kind=='interval':
            lo,mid,hi=sc['interval'];ax=NumberLine(x_range=[-.004,.003,.001],length=5,include_tip=False,color=DIM)
            g.add(ax,Line(ax.n2p(lo),ax.n2p(hi),color=BLUE_,stroke_width=7),Dot(ax.n2p(mid),color=MINT),Line(ax.n2p(0)+DOWN*.7,ax.n2p(0)+UP*.7,color=GOLD),txt('0',17,GOLD).move_to(ax.n2p(0)+DOWN),txt('95% interval crosses zero',18,MUTED).move_to([0,1.4,0]),txt('Negative favors soft routing',16,MUTED).move_to([0,-1.6,0]))
            def animate(i,vis):self.play(Indicate(vis,color=MINT,scale_factor=1.02),run_time=1)
        else:raise ValueError(kind)
        return g,animate
