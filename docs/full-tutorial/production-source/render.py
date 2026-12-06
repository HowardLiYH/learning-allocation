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

def equation(s,maxwidth=12,maxheight=2.7):
    # Break only explicit separators, preserving fractions and matrix environments.
    if len(s)>85 and '\\quad' in s:
        s=r'\begin{gathered}'+s.replace(r'\quad',r'\\')+r'\end{gathered}'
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
                if ismath:
                    previous=current.copy().set_opacity(.32)
                    if previous.width>10:previous.scale_to_fit_width(10)
                    if previous.height>.7:previous.scale_to_fit_height(.7)
                    previous.move_to([0,1.85,0]);self.add(previous)
                self.play(FadeTransform(current,eq),run_time=.85)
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
        elif kind in ('projection','orthogonal','gradient','covariance'):
            ax=Axes(x_range=[-2,2,1],y_range=[-2,2,1],x_length=4.5,y_length=4.5,tips=False,axis_config={'color':DIM,'stroke_width':1.5})
            g.add(ax)
            if kind=='covariance':
                ell=Ellipse(width=3.4,height=1.6,color=BLUE_).rotate(PI/4);g.add(ell,Arrow(ax.c2p(0,0),ax.c2p(1.2,1),buff=0,color=MINT));moving=ell
                g.add(txt('Illustrative dependence geometry',14,MUTED).move_to([0,-2.5,0]))
            elif kind=='gradient':
                r=Arrow(ax.c2p(0,0),ax.c2p(1,0),buff=0,color=GOLD)
                moving=Arrow(ax.c2p(0,0),ax.c2p(-1,2),buff=0,color=BLUE_)
                g.add(r,moving,DashedLine(ax.c2p(0,-1.8),ax.c2p(0,1.8),color=MINT),txt('r',20,GOLD).move_to(ax.c2p(1.6,-.2)),txt('g',20,BLUE_).move_to(ax.c2p(-1.2,1.8)))
            else:
                fixed=Arrow(ax.c2p(0,0),ax.c2p(1.7,0),buff=0,color=BLUE_)
                moving=Arrow(ax.c2p(0,0),ax.c2p(1.2,1.2),buff=0,color=MINT)
                g.add(fixed,moving,txt('q₀',20,BLUE_).move_to(ax.c2p(1.6,-.25)),txt('q₁',20,MINT).move_to(ax.c2p(.9,1.5)))
                if kind=='projection':g.add(Dot(ax.c2p(.65,1.4),color=GOLD),DashedLine(ax.c2p(.65,1.4),ax.c2p(.65,0),color=GOLD),txt('2D illustration',15,MUTED).move_to([0,-2.5,0]))
            def animate(i,vis):
                if kind=='orthogonal':
                    target=Arrow(ax.c2p(0,0),ax.c2p(0,1.7),buff=0,color=MINT)
                    self.play(Transform(moving,target),run_time=1.8)
                elif kind=='gradient':
                    self.play(Transform(moving,Arrow(ax.c2p(0,0),ax.c2p(0,2),buff=0,color=MINT)),run_time=1.5)
                elif kind=='covariance':self.play(Indicate(moving,color=MINT,scale_factor=1.05),run_time=1.3)
                else:self.play(Indicate(moving,color=MINT,scale_factor=1.08),run_time=1.0)
        elif kind in ('sine','qlike','riskcurve','returns'):
            if kind=='sine':xr=[-3,3,1];yr=[-1.7,1.7,1];fn=lambda x:np.sin(1.5*x);lo,hi=-2.8,2.8;lab='Projection → sine'
            elif kind=='riskcurve':xr=[0,.0021,.001];yr=[0,.85,.25];fn=lambda x:min(.75,(.1/np.sqrt(365))/np.sqrt(max(x,1e-8)));lo,hi=.00002,.002;lab='Forecast variance → exposure'
            elif kind=='qlike':xr=[.15,4.2,1];yr=[0,2.6,1];fn=lambda x:x-np.log(x)-1;lo,hi=.2,4;lab='Variance ratio → loss'
            else:xr=[0,4,1];yr=[-.02,.025,.01];fn=lambda x:.016*np.sin(2*x)-.004*np.cos(3*x);lo,hi=0,4;lab='Illustrative return path'
            ax=Axes(x_range=xr,y_range=yr,x_length=4.9,y_length=3.8,tips=False,axis_config={'color':DIM,'stroke_width':1.5})
            curve=ax.plot(fn,x_range=[lo,hi],color=BLUE_,use_smoothing=True)
            dot=Dot(ax.c2p(lo,fn(lo)),color=GOLD,radius=.075)
            g.add(ax,curve,dot,txt(lab,18,MUTED,width=5).move_to([0,-2.3,0]))
            if kind=='qlike':g.add(ax.plot(lambda x:(np.sqrt(x)-1)**2,x_range=[lo,hi],color=MINT),txt('Blue: QLIKE   Mint: uncapped decision loss',13,MUTED,width=5).move_to([0,2.3,0]))
            def animate(i,vis):
                path=ax.plot(fn,x_range=[lo,hi],use_smoothing=True)
                self.play(MoveAlongPath(dot,path),run_time=2.4,rate_func=linear)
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
                label=txt(l,16,MUTED,width=4.5).move_to([0,y+.45,0]) if signed else txt(l,15,MUTED,width=1.6).move_to([-1.65,y,0])
                g.add(label,bar,txt(f'{v:g}',15,WHITE_).next_to(bar,LEFT if v<0 else RIGHT,buff=.1))
            g.add(txt('Exact saved values • labels give units',13,MUTED).move_to([0,-2.5,0]))
            def animate(i,vis):self.play(Indicate(vis,color=MINT,scale_factor=1.02),run_time=1)
        elif kind=='interval':
            lo,mid,hi=sc['interval'];ax=NumberLine(x_range=[-.004,.003,.001],length=5,include_tip=False,color=DIM)
            g.add(ax,Line(ax.n2p(lo),ax.n2p(hi),color=BLUE_,stroke_width=7),Dot(ax.n2p(mid),color=MINT),Line(ax.n2p(0)+DOWN*.7,ax.n2p(0)+UP*.7,color=GOLD),txt('0',17,GOLD).move_to(ax.n2p(0)+DOWN),txt('95% interval crosses zero',18,MUTED).move_to([0,1.4,0]),txt('Negative favors soft routing',16,MUTED).move_to([0,-1.6,0]))
            def animate(i,vis):self.play(Indicate(vis,color=MINT,scale_factor=1.02),run_time=1)
        else:raise ValueError(kind)
        return g,animate
