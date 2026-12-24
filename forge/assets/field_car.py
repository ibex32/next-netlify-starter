"""Field car: a quarter-ton, four-wheel-drive runabout of the 1940s. Our own design, not a copy of any maker's."""
from forge.parts import *
ID='field-car'
def body():
    X=.725; T=.0022
    # side of the tub, seen from the side: (y, z), with the step-in scooped out and an arch for the back wheel
    arch=arc(1.01,.36,.432,150,30,22,5); side=[(-.40,.50),(-.40,1.005)]+arc(-.355,1.005,.045,180,90,5,2)[1:]+arc(-.30,.96,.09,90,0,8,3)[0:0]+[(-.33,1.05)]+arc(-.33,.93,.12,90,8,9,3)[1:]+arc(-.09,.90,.12,188,270,9,3)+arc(.20,.90,.12,270,352,9,3)+arc(.44,.92,.12,172,90,9,3)+[(1.50,1.04)]+arc(1.50,.99,.05,90,0,6,2)[1:]+[(1.55,.52)]+[q for q in arch[::-1] if q[1]>.52]+[(.60,.50)]
    for s in(-1,1):
        with at((s*X,0,0),(90,0,90)): plate(side,T if s>0 else -T,'olive',name='tub side')
        rim=[(s*X,y,z) for y,z in side[1:side.index((1.55,.52))]]; want(1) and tube(rim,.0095,'olive',10,name='rolled edge',lo=4)
        if want(1): k=[(s*(X+.004),y,z) for y,z in arc(1.01,.36,.438,148,32,22,6)]; tube(k,.007,'olive',8,name='arch lip')
        want(1) and tube([(s*(X+.002),-.36,.505),(s*(X+.002),.585,.505)],.008,'olive',8)
        for y,z in[(-.37,.56),(-.37,.70),(-.37,.84),(-.37,.97),(.50,.97),(.70,.985),(.95,.985),(1.20,.985),(1.45,.97),(1.49,.84),(1.49,.70),(1.49,.58),(-.20,.55),(.05,.55),(.30,.55),(.52,.55)]: rivet((s*(X+T),y,z),(0,90*s,0))
        grab((s*X,.62,.93),(s*X,.80,.93),(s*.045,0,0)); grab((s*X,1.24,.93),(s*X,1.42,.93),(s*.045,0,0))
        # wheel box inside, and the pressed rib along the side
        want(1) and loft([[(s*(X-.24*q),y,z*1.0) for y,z in arc(1.01,.36,.455,146,34,18,5)] for q in(0,.96,1)],'olive',closed=False,name='wheel box',thick=.002); want(1) and plate([(y,z) for y,z in arc(1.01,.36,.455,146,34,18,5)],.002,'olive',(s*(X-.24),0,0),(90,0,90),name='wheel box side')
        want(1) and box(.004,.62,.020,'olive',(s*(X+.004),1.10,.90),bev=.003)
    # floor, back panel, front wall, dash
    box(2*X,1.00,.004,'olive',(0,.10,.560),bev=0,name='floor'); box(2*X-.482,.95,.004,'olive',(0,1.075,.560),bev=0,name='floor back'); 
    if want(2):
        for i in range(9): box(.030,1.18,.007,'olive',(-.52+i*.13,.24,.566),bev=.003,name='floor rib')
    back=[(-X,.52),(X,.52),(X,1.0)]+arc(X-.05,.99,.05,0,90,5,2)+arc(-X+.05,.99,.05,90,180,5,2)+[(-X,.52)][:0]; plate(back,-T,'olive',(0,1.55,0),(90,0,0),name='back panel'); want(1) and tube([(-X,1.55,1.0),(-X+.02,1.55,1.04),(X-.02,1.55,1.04),(X,1.55,1.0)],.0095,'olive',10)
    for x in(-.62,-.40,-.15,.10,.35,.62): rivet((x,1.553,.57),(-90,0,0)); rivet((x,1.553,.985),(-90,0,0))
    box(2*X,.004,.50,'olive',(0,-.40,.78),bev=0,name='bulkhead'); cowl=[(-.70,-.395),(.70,-.395),(.70,-.33),(-.70,-.33)]
    k=n(10,3); bend([(-.40,1.030),(-.36,1.052),(-.30,1.060),(-.235,1.052),(-.225,1.030),(-.225,.905)],2*X-.02,.003,'olive',name='cowl')
    for x in(-.60,-.45,-.05,.12,.60): bolt((x,-.2235,.925),(-90,0,0),.006)
    if want(1):
        for i,(x,R) in enumerate(((.085,.052),(.185,.034),(.262,.034),(-.005,.034))):
            with at((x,-.2215,.980),(-90,0,0)):
                lathe([(R*1.0,0),(R*1.14,.003),(R*1.12,.009),(R*.98,.011),(R*.96,.004)],'black',28,name='bezel',lo=10); m=n(28,10); u0=i/4; put('dial',[(0,0,.004)]+[(R*.97*math.cos(2*math.pi*q/m),R*.97*math.sin(2*math.pi*q/m),.004) for q in range(m)],[(0,q+1,(q+1)%m+1) for q in range(m)],'dial',uv=[c for q in range(m) for c in((u0+.125,.5),(u0+.125+.122*math.cos(2*math.pi*q/m),.5-.49*math.sin(2*math.pi*q/m)),(u0+.125+.122*math.cos(2*math.pi*(q+1)/m),.5-.49*math.sin(2*math.pi*(q+1)/m)))]); want(2) and lathe([(R*.97,.0085),(0,.0092)],'glass',24,name='dial glass')
        for x in(.40,.46,.52,-.12,-.18): want(2) and lathe([(.004,0),(.004,.016),(.010,.018),(.011,.026),(.007,.030),(0,.031)],'black',14,(x,-.2215,.955),(-90,0,0),name='knob')
        want(2) and box(.20,.004,.075,'steel',(-.42,-.2205,.965),bev=.002,name='data plate')
        want(2) and tube([(-.62,-.21,.955),(-.62,-.17,.955),(-.27,-.17,.955),(-.27,-.21,.955)],.009,'olive',10,round_=.02)
def nose():
    # bonnet: five frames from cowl to grille, crowned, with turned-down sides
    def ring(y,w,z,h,c): return [(-w/2,y,z-h),(-w/2,y,z-c)]+[(-w/2+c-c*math.cos(math.radians(a)),y,z-c+c*math.sin(math.radians(a))) for a in np.linspace(12,90,n(7,2))]+[(x*(w/2-c),y,z+.012*(1-x*x)) for x in np.linspace(-1,1,n(9,2)+1)[1:-1]]+[(w/2-c+c*math.sin(math.radians(a)),y,z-c+c*math.cos(math.radians(a))) for a in np.linspace(0,78,n(7,2))]+[(w/2,y,z-c),(w/2,y,z-h)]
    loft([ring(y,w,z,h,.050) for y,w,z,h in((-.405,1.02,1.036,.205),(-.62,.985,1.030,.200),(-.90,.935,1.018,.190),(-1.15,.89,1.002,.178),(-1.285,.862,.986,.172),(-1.322,.856,.978,.168),(-1.338,.852,.966,.165),(-1.342,.850,.950,.155))],'olive-marked',closed=False,name='bonnet',thick=.0025)
    want(1) and tube([(-.505,-.408,.84),(-.505,-.408,.99),(-.47,-.408,1.040),(.47,-.408,1.040),(.505,-.408,.99),(.505,-.408,.84)],.007,'rubber',8,round_=.04,name='seal')
    for s in(-1,1):   # latches, windscreen blocks
        if want(1): box(.018,.030,.080,'olive',(s*.462,-1.10,.865),(0,0,s*4)); box(.012,.022,.115,'steel',(s*.474,-1.10,.885),(0,s*5,s*4)); box(.030,.05,.024,'steel-dark',(s*.470,-1.10,.815))
        want(1) and box(.05,.10,.035,'wood',(s*.30,-.80,1.047),bev=.005,name='block')
    want(1) and tube([(-.055,-1.25,1.002),(-.055,-1.25,1.030),(.055,-1.25,1.030),(.055,-1.25,1.002)],.006,'olive',10,round_=.014)
    # grille: a pressed panel with eleven upright bars standing in one wide mouth
    w,z0,z1=.43,.575,.955; o=arc(w-.07,z1-.07,.07,0,90,8,3)+arc(-w+.07,z1-.07,.07,90,180,8,3)+arc(-w+.03,z0+.03,.03,180,270,4,2)+arc(w-.03,z0+.03,.03,270,360,4,2); a,b,c=.335,.635,.900; i=arc(a-.05,c-.05,.05,0,90,8,3)+arc(-a+.05,c-.05,.05,90,180,8,3)+arc(-a+.03,b+.03,.03,180,270,4,2)+arc(a-.03,b+.03,.03,270,360,4,2)
    k=len(o); y=-1.335; V=[(x,y,z) for x,z in o]+[(x,y-.004,z) for x,z in i]+[(x*.985,y+.030,z) for x,z in i]+[(x,y+.035,z) for x,z in o]; put('grille',V,[(g*k+t,g*k+(t+1)%k,((g+1)%4)*k+(t+1)%k,((g+1)%4)*k+t) for g in range(4) for t in range(k)],'olive',bev=.003)
    for j in range(11): x=-.285+j*.057; want(1) and box(.013,.026,.262,'olive',(x,y+.012,.7675),bev=.004,name='bar')
    box(.70,.012,.30,'steel-dark',(0,y+.075,.765),bev=0,name='radiator')
    if want(2): [box(.0035,.018,.29,'steel-dark',(-.33+j*.0165,y+.062,.765),bev=0) for j in range(41 if want(3) else 21)]
    for s in(-1,1):
        for z in(.61,.92): bolt((s*.39,y-.001,z),(90,0,0),.007)
        # wings: flat on top, dropped at the nose, swept to the step behind
        F=[(-.402,.560),(-.47,.640),(-.565,.745),(-.62,.780),(-.70,.792),(-1.30,.792)]; F+=[(-1.395+.0+(-.105)*math.sin(math.radians(q))+.095,.690+.102*math.cos(math.radians(q))) for q in np.linspace(10,72,n(9,3))]; x0=s*.590; W=.30; bend(F,W,.0025,'olive',name='wing',x0=x0,bev=.001); e=s*.7405; want(1) and tube([(e,y_,z_-.004) for y_,z_ in F],.0085,'olive',10,name='wing edge')
        want(1) and loft([[(s*.443,y_,z_) for y_,z_ in((-.41,.80),(-1.30,.80))],[(s*.443,y_,z_) for y_,z_ in((-.41,.58),(-1.30,.58))]],'olive',closed=False,name='inner wing',thick=.002)
        for y_ in(-.75,-.95,-1.15): bolt((s*.475,y_,.793),R=.007)
        # lamps stand on the wings, either side of the grille, on stalks
        want(1) and tube([(s*.545,-1.235,.79),(s*.545,-1.235,.845)],.012,'olive',12); want(1) and lathe([(.026,0),(.024,.005),(.012,.007)],'olive',18,(s*.545,-1.235,.793)); headlamp((s*.545,-1.270,.905))
        want(1) and lathe([(0,-.045),(.022,-.040),(.030,-.02),(.032,.002),(.026,.004),(.024,-.002),(0,-.003)],'olive',22,(s*.690,-1.21,.822),(90,0,0),name='marker')
        for q in(-14,14): 
            if want(2): tube([(s*.545+.10*math.sin(math.radians(q))*7*.12,-1.30,.80),(s*.545+.09*math.sin(math.radians(q))*7*.12,-1.37,.85),(s*.545+.09*math.sin(math.radians(q))*7*.12,-1.37,.985),(s*.545+.05*math.sin(math.radians(q)),-1.25,1.01)],.0045,'olive',8,round_=.03,name='lamp guard')
def screen():
    with at((0,-.330,1.060),(-9,0,0)):
        W,H=.675,.455; f=.021
        for z in(.012,H): box(2*W,.024,.030,'olive',(0,0,z),bev=.006)
        for x in(-W,W): box(.030,.024,H+.03,'olive',(x,0,H/2),bev=.006)
        box(.022,.022,H-.02,'olive',(0,0,H/2),bev=.005)
        for s in(-1,1):
            put('pane',[(s*(.010),-.002,.025),(s*(W-.013),-.002,.025),(s*(W-.013),-.002,H-.013),(s*.010,-.002,H-.013),(s*.010,.002,.025),(s*(W-.013),.002,.025),(s*(W-.013),.002,H-.013),(s*.010,.002,H-.013)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'glass')
            if want(1): box(.045,.032,.060,'olive',(s*(W+.006),.006,.012)); lathe([(.015,-.012),(.022,-.010),(.022,.010),(.015,.012)],'steel-dark',14,(s*(W+.032),.006,.016),(0,90,0)); tube([(s*.33,-.022,H-.012),(s*.33+.02*s,-.024,H-.14),(s*.33+.055*s,-.022,H-.30)],.0032,'black',6); box(.010,.010,.235,'rubber',(s*.33+.045*s,-.020,H-.235),(0,-s*14,0),bev=.002); lathe([(.016,-.02),(.016,.018),(.010,.024)],'black',14,(s*.33,.022,H),(90,0,0))
            for z in(.10,.24,.38): rivet((s*W,-.0125,z),(90,0,0),.0045)
        want(1) and tube([(.70,0,.30),(.80,-.02,.34),(.815,-.02,.40)],.0055,'black',8,round_=.02); want(1) and lathe([(0,-.010),(.058,-.008),(.064,.0),(.062,.006)],'olive',28,(.815,-.02,.43),(90,0,8),name='mirror back'); want(1) and lathe([(.061,.005),(0,.006)],'mirror',28,(.815,-.02,.43),(-90,0,8),name='mirror glass')
def under():
    for s in(-1,1):
        x=s*.355
        for q in((0,.115,.004),): box(.004,3.02,.105,'rusted',(x+s*.022,-.03,.475),bev=.001,name='rail'); box(.044,3.02,.004,'rusted',(x,-.03,.5255),bev=.001); box(.044,3.02,.004,'rusted',(x,-.03,.4245),bev=.001)
        for y in(-1.02,1.01): leaf_spring((s*.43,y,.365)); want(2) and tube([(s*.40,y+.10*(1 if y<0 else -1),.36),(s*.385,y+.16*(1 if y<0 else -1),.52)],.022,'black',12,name='damper')
    for y in(-1.02,1.01): axle(y,diff=.12)
    want(1) and tube([(.12,-.92,.365),(.10,-.10,.43)],.020,'rusted',10); want(1) and tube([(.10,.20,.43),(.12,.92,.365)],.020,'rusted',10); want(1) and box(.30,.46,.20,'rusted',(.04,.04,.445),bev=.03,name='gearbox'); want(1) and box(.36,.55,.26,'rusted',(0,-.80,.60),bev=.04,name='engine')
    want(1) and tube([(-.20,-.55,.45),(-.27,-.10,.40),(-.27,.45,.40),(-.55,.52,.40),(-.70,.52,.40)],.021,'rusted',12,round_=.10,name='exhaust'); want(1) and lathe([(.02,-.22),(.052,-.20),(.055,0),(.052,.20),(.02,.22)],'rusted',22,(-.27,.18,.40),(90,0,0),name='silencer')
    for y in(-1.42,-.42,.56,1.44): box(.70,.05,.085,'rusted',(0,y,.475),bev=.003)
    # front bumper, a folded channel, with a rope round it; two short ones behind with a towing hook between
    k=[(-1.612,.435),(-1.640,.435),(-1.640,.560),(-1.612,.560)]; bend([(-1.590,.440),(-1.636,.440),(-1.642,.448),(-1.642,.552),(-1.636,.560),(-1.590,.560)][::-1],1.44,.004,'olive',name='bumper',bev=.0015)
    for s in(-1,1):
        for z in(.475,.525): bolt((s*.355,-1.642,z),(90,0,0),.011)
        want(1) and tube([(s*.355,-1.55,.565),(s*.355,-1.62,.585),(s*.355,-1.645,.625),(s*.355,-1.60,.650),(s*.355,-1.565,.625)],.0095,'olive',12,round_=.02,name='tow eye')
        box(.24,.045,.11,'olive',(s*.52,1.605,.485),bev=.008,name='back bumper'); want(1) and lathe([(.034,0),(.034,.030),(.028,.036),(0,.037)],'black',20,(s*.64,1.552,.66),(-90,0,0),name='tail lamp')
    if want(1): box(.13,.05,.13,'olive',(0,1.575,.485),bev=.006); tube([(0,1.60,.485),(0,1.68,.485),(0,1.735,.500),(0,1.745,.550),(0,1.710,.575)],lambda t:.019-.007*t,'steel-dark',14,round_=.03,name='hook'); tube([(0,1.64,.555),(0,1.69,.590),(0,1.725,.580)],.009,'steel-dark',10)
def inside():
    seat((.335,.10,.565),seed=2); seat((-.335,.10,.565),seed=9)
    cushion(.86,.40,.080,'canvas',.018,(0,1.02,.835),(3,0,0),'webbing',4,rows=6,name='bench'); cushion(.86,.34,.060,'canvas',.016,(0,1.285,1.045),(80,0,0),'webbing',6,rows=6,name='bench back')
    for s in(-1,1): want(1) and tube([(s*.38,.86,.57),(s*.38,.86,.79),(s*.38,1.20,.79),(s*.38,1.27,.92),(s*.38,1.31,1.20)],.0125,'olive',12,round_=.05)
    steering_wheel((.335,-.030,1.005),(-52,0,0)); 
    for x,y,h,b in((.075,-.02,.40,-.06),(-.015,.06,.27,.03),(-.055,.06,.27,.03)): want(1) and tube([(x,y,.565),(x,y+.02,.565+h*.5),(x+b*.3,y+b,.565+h)],.0065,'steel',10,round_=.08); want(1) and lathe([(0,-.016),(.011,-.012),(.016,0),(.011,.012),(0,.016)],'black',16,(x+b*.3,y+b,.565+h+.010))
    want(1) and box(.24,.34,.05,'rusted',(.02,-.02,.585),bev=.02,name='tunnel'); want(2) and tube([(.02,-.215,.90),(.02,-.15,.89),(.02,-.12,.87)],.008,'black',10)
    for x in(.42,.27): want(1) and box(.055,.010,.080,'rubber',(x,-.30,.66),(28,0,0),bev=.004); want(2) and tube([(x,-.305,.66),(x,-.395,.74)],.006,'steel-dark',8)
def load():
    # spare wheel and fuel can on the back, hood rolled across, tools strapped to the side
    want(1) and box(.20,.05,.20,'olive',(-.30,1.575,.83),bev=.01)
    placed('wheel',(-.30,1.672,.800),(0,0,90),lambda:wheel((0,0,0),1,spin=11,spare=True))
    want(1) and lathe([(.062,.0),(.060,.020),(.020,.026),(.016,.040),(0,.041)],'olive',18,(-.30,1.70,.80),(-90,0,0))
    if want(1): box(.40,.19,.008,'olive',(.40,1.655,.640),bev=.002); [box(.40,.004,.045,'olive',(.40,1.655+q*.093,.660),bev=.001) for q in(-1,1)]; [box(.004,.19,.045,'olive',(.40+q*.198,1.655,.660),bev=.001) for q in(-1,1)]
    jerrycan((.40,1.655,.645),(0,0,0)); want(1) and strap([(.40,1.555,.80),(.40,1.562,.98),(.40,1.60,1.125),(.40,1.71,1.125),(.40,1.752,.98),(.40,1.755,.70)],.034)
    rolled_canvas((0,1.44,1.125),1.30,.082); 
    for s in(-1,1): want(1) and tube([(s*.70,1.43,.90),(s*.70,1.45,1.03),(s*.665,1.45,1.16),(s*.60,1.45,1.215)],.0125,'olive',12,round_=.05)
    coil((-.13,-1.655,.505),.115,3.5,(82,0,6)); want(1) and strap([(-.13,-1.655,.60),(-.13,-1.70,.625),(-.13,-1.655,.64),(-.13,-1.60,.60)],.022)
    with at((.745,.02,.640),(0,0,0)):
        shovel((.022,.255,-.004),(0,90,0))
        for y in(-.42,-.05): want(1) and strap([(-.018,y,.030),(.030,y,.034),(.066,y,.020),(.074,y,-.006),(.066,y,-.030),(.030,y,-.042),(-.018,y,-.038)],.026); want(2) and box(.010,.030,.022,'steel',(.073,y,-.004),bev=.002)
def build():
    body(); nose(); screen(); under(); inside(); load()
    for y in(-1.02,1.01):
        for s in(-1,1): placed('wheel',(s*.625,y,.362),(0,0,0 if s>0 else 180),lambda s=s,y=y:wheel((0,0,0),1,spin=17*y*10+s*9))
