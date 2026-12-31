# Car specs (our own names, no brands). X rearward from nose, Y lateral (half), Z up. Metres.
import copy

def rect(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def circ(cx, cz, r, n=10):
    import math; return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

SPECS = {}

# ---------------- SHAHEEN: modern compact family sedan ----------------
S = dict(
    L=4.63, W=1.78, H=1.44, wr=.317, rimR=0.192, tyreW=.215, track=1.53, axles=[.935, 3.635], agap=.032, wellY=.62,
    top=[(0, .62), (.10, .72), (.25, .795), (.7, .862), (1.2, .925), (1.55, .968), (2.0, .985), (2.8, 1.02), (3.6, 1.05), (3.95, 1.066), (4.3, 1.072), (4.56, 1.078), (4.63, 1.06)],
    bot=[(0, .25), (.25, .2), (.6, .165), (4.1, .17), (4.4, .25), (4.63, .34)],
    plan=[(0, .85), (.5, .882), (1.0, .89), (3.6, .89), (4.2, .882), (4.63, .862)],
    sec=[(0, .93), (.1, .962), (.3, .99), (.5, 1.0), (.72, .997), (.88, .978), (1.0, .94), (1.15, .86)],
    creases=[dict(z0=.79, z1=.83, k=.10, dir='up', x0=.3, x1=4.4), dict(z0=.30, z1=.42, k=.12, dir='dn', x0=1.3, x1=3.3)],
    crownp=[(0, .035), (1.45, .06), (1.9, .02), (3.8, .02), (4.05, .06), (4.63, .055)],
    nose=[(.17, .14), (.25, .06), (.35, .015), (.45, .0), (.55, .012), (.62, .04), (.68, .085), (.75, .16), (.80, .25), (.9, .45)], noseA=.38, noseP=2.0,
    tail=[(.3, .14), (.42, .05), (.55, .015), (.75, .0), (.9, .006), (1.0, .022), (1.08, .06)], tailA=.27, tailP=2.5,
    roof=[(1.40, .86), (1.55, .965), (1.8, 1.105), (2.1, 1.258), (2.35, 1.365), (2.6, 1.422), (2.9, 1.44), (3.15, 1.43), (3.42, 1.385), (3.68, 1.27), (3.92, 1.13), (4.06, 1.06)],
    roofmid=2.85, bowf=.17, bowr=.13, gref=.65, rcrown=.03,
    gplan=[(1.42, .70), (1.75, .80), (2.2, .83), (3.2, .83), (3.7, .80), (4.06, .70)], tumble=.45,
    r_ts=.035, r_f=.06, r_r=.05, r_roof=.07, r_belt=.016, haunch=.008, lip=.004,
    mirrors=[(1.88, .975, 1.045, .05, .105, .062)],
    ws_frit=.03, beltchrome=(1.82, 3.70),
    masks={
        'hl': dict(view='front', mat='Smoke', pts=[(.31, .672), (.55, .69), (.74, .718), (.862, .748), (.875, .805), (.80, .812), (.58, .77), (.34, .718)]),
        'hlproj1': dict(view='front', mat='Chrome', smooth=False, pts=rect(.585, .722, .625, .748)),
        'hlproj2': dict(view='front', mat='Chrome', smooth=False, pts=rect(.645, .73, .685, .757)),
        'hlproj3': dict(view='front', mat='Chrome', smooth=False, pts=rect(.705, .74, .745, .768)),
        'drl': dict(view='front', mat='Lens', pts=[(.35, .714), (.58, .762), (.79, .801), (.866, .800), (.79, .808), (.575, .77), (.35, .721)], smooth=False),
        'gup': dict(view='front', mat='Frit', cut=.012, pts=[(0, .66), (.26, .665), (.30, .68), (.26, .70), (0, .70)]),
        'glow': dict(view='front', mat='Trim', barmat='Trim', cut=.035, bars='slats', bp=dict(pitch=.05, t=.018),
                     pts=[(0, .27), (.54, .27), (.61, .33), (.57, .52), (.50, .555), (0, .565)], n=10),
        'corner': dict(view='front', mat='Frit', cut=.016, pts=[(.66, .30), (.79, .31), (.83, .50), (.70, .52)]),
        'cornerled': dict(view='front', mat='Lens', pts=[(.775, .34), (.79, .34), (.815, .455), (.80, .455)], smooth=False),
        'tl': dict(view='rear', mat='LensRed', pts=[(.34, .885), (.62, .87), (.80, .85), (.885, .835), (.895, .93), (.86, 1.0), (.60, 1.005), (.36, .982)]),
        'tlside': dict(view='side', mat='LensRed', nmin=.5, pts=[(4.30, .875), (4.40, .85), (4.66, .835), (4.66, 1.0), (4.36, .975)]),
        'tlled': dict(view='rear', mat='LedR', pts=[(.40, .962), (.80, .955), (.872, .925), (.88, .935), (.80, .966), (.40, .970)], smooth=False),
        'tlled2': dict(view='rear', mat='LedR', pts=[(.62, .90), (.84, .89), (.845, .897), (.62, .907)], smooth=False),
        'garnish': dict(view='rear', mat='Chrome', pts=rect(0, .930, .36, .942), smooth=False),
        'rplate': dict(view='rear', mat='Body', cut=.012, pts=rect(0, .60, .275, .79), smooth=False),
        'diff': dict(view='rear', mat='Trim', pts=[(0, .25), (.74, .25), (.80, .36), (.62, .38), (0, .385)], smooth=False),
        'refl': dict(view='rear', mat='LensRed', pts=rect(.70, .40, .79, .425), smooth=False),
        'dlo': dict(view='side', mat='Glass', smooth=False, pts=[(1.78, .975), (2.40, 1.335), (2.56, 1.40), (3.14, 1.40), (3.36, 1.33), (3.74, 1.065), (3.74, 1.0), (1.78, .96)]),
        'bpil': dict(view='side', mat='Frit', smooth=False, pts=[(2.52, .96), (2.645, .96), (2.625, 1.46), (2.50, 1.46)]),
        'cdiv': dict(view='side', mat='Frit', smooth=False, pts=[(3.28, .98), (3.335, .98), (3.335, 1.40), (3.28, 1.40)]),
    },
    gaps=[
        dict(view='side', pts=[(1.69, 1.0), (1.63, .70), (1.61, .26)]), dict(view='side', pts=[(2.60, 1.0), (2.61, .25)]),
        dict(view='side', pts=[(3.37, 1.04), (3.34, .76), (3.26, .60), (3.20, .45), (3.19, .26)]), dict(view='side', pts=[(1.60, .262), (3.20, .262)]),
        dict(view='side', pts=[(2.28, .885), (2.42, .885), (2.42, .91), (2.28, .91), (2.28, .885)]), dict(view='side', pts=[(3.12, .905), (3.26, .905), (3.26, .93), (3.12, .93), (3.12, .905)]),
        dict(view='top', pts=[(.22, 0), (.24, .40), (.30, .62), (.45, .76), (1.0, .80), (1.52, .78)]),
        dict(view='top', pts=[(3.97, 0), (3.98, .60), (4.02, .78), (4.5, .80), (4.64, .79)]),
        dict(view='rear', pts=[(0, .865), (.40, .862), (.42, .88)]),
    ],
    rim='double5', paint='white', rocker=.055,
    plates=dict(front=(0.0, .425, .52, .11), rear=(.0, .695, .52, .11)),
)
SPECS['shaheen'] = S

# ---------------- RAFTAAR: sporty fastback sedan ----------------
R = dict(
    L=4.68, W=1.80, H=1.415, wr=.323, rimR=0.194, tyreW=.235, track=1.55, axles=[.95, 3.685], agap=.03, wellY=.62,
    top=[(0, .60), (.10, .69), (.3, .745), (.8, .80), (1.3, .86), (1.72, .92), (2.2, .945), (3.0, .97), (3.8, .995), (4.2, 1.015), (4.5, 1.03), (4.61, 1.045), (4.68, 1.03)],
    bot=[(0, .24), (.25, .19), (.6, .155), (4.2, .165), (4.45, .25), (4.68, .33)],
    plan=[(0, .86), (.5, .892), (1.0, .90), (3.7, .90), (4.3, .89), (4.68, .865)],
    sec=[(0, .93), (.1, .965), (.3, .99), (.5, 1.0), (.70, .998), (.85, .985), (1.0, .93), (1.15, .85)],
    creases=[dict(z0=.79, z1=.80, k=.15, dir='up', x0=.2, x1=4.55), dict(z0=.27, z1=.36, k=.10, dir='dn', x0=1.4, x1=3.4)],
    crownp=[(0, .03), (1.6, .05), (2.0, .02), (4.0, .03), (4.68, .05)],
    nose=[(.17, .14), (.25, .06), (.35, .015), (.45, 0), (.55, .015), (.62, .05), (.68, .11), (.74, .22), (.80, .42)], noseA=.36, noseP=2.0,
    tail=[(.3, .14), (.42, .05), (.55, .015), (.75, 0), (.9, .01), (1.0, .028), (1.06, .06)], tailA=.25, tailP=2.4,
    roof=[(1.58, .85), (1.72, .925), (2.0, 1.08), (2.3, 1.25), (2.55, 1.355), (2.8, 1.405), (3.05, 1.413), (3.3, 1.39), (3.6, 1.31), (3.9, 1.19), (4.15, 1.08), (4.30, 1.02)],
    roofmid=2.95, bowf=.18, bowr=.17, gref=.65, rcrown=.03,
    gplan=[(1.6, .70), (1.9, .80), (2.4, .83), (3.4, .82), (3.9, .76), (4.30, .66)], tumble=.48, rg_n=.15,
    r_ts=.03, r_f=.06, r_r=.05, r_roof=.07, r_belt=.016, haunch=.012, lip=.004,
    mirrors=[(2.0, .975, 1.0, .05, .105, .058)],
    ws_frit=.03, beltchrome=(1.95, 3.98), beltmat='Frit', rocker=.06,
    masks={
        'hl': dict(view='front', mat='Smoke', pts=[(.33, .632), (.60, .642), (.82, .655), (.878, .68), (.875, .722), (.70, .718), (.45, .70), (.34, .68)]),
        'hlp1': dict(view='front', mat='Chrome', smooth=False, pts=rect(.56, .66, .60, .69)), 'hlp2': dict(view='front', mat='Chrome', smooth=False, pts=rect(.62, .663, .66, .693)),
        'hlp3': dict(view='front', mat='Chrome', smooth=False, pts=rect(.68, .667, .72, .697)), 'hlp4': dict(view='front', mat='Chrome', smooth=False, pts=rect(.74, .672, .78, .702)),
        'drl': dict(view='front', mat='Lens', smooth=False, pts=[(.36, .685), (.46, .70), (.70, .712), (.86, .714), (.86, .721), (.70, .719), (.45, .707), (.36, .692)]),
        'gup': dict(view='front', mat='Trim', barmat='Trim', cut=.03, bars='slats', bp=dict(pitch=.03, t=.012),
                    pts=[(0, .40), (.40, .40), (.47, .46), (.45, .58), (.38, .615), (0, .62)], n=10),
        'glow': dict(view='front', mat='Trim', cut=.012, pts=[(0, .27), (.44, .27), (.52, .30), (.48, .33), (0, .335)]),
        'corner': dict(view='front', mat='Frit', cut=.018, pts=[(.60, .29), (.77, .30), (.82, .47), (.70, .49), (.64, .40)]),
        'cornerled': dict(view='front', mat='Lens', smooth=False, pts=[(.66, .465), (.80, .45), (.805, .458), (.665, .473)]),
        'tl': dict(view='rear', mat='LensRed', pts=[(.30, .945), (.70, .935), (.862, .915), (.888, .955), (.85, .99), (.32, .992)]),
        'tlside': dict(view='side', mat='LensRed', nmin=.5, pts=[(4.48, .92), (4.70, .91), (4.70, .99), (4.52, 1.0)]),
        'tlled': dict(view='rear', mat='LedR', smooth=False, pts=[(.32, .975), (.84, .968), (.875, .955), (.88, .962), (.84, .976), (.32, .982)]),
        'garn': dict(view='rear', mat='Frit', smooth=False, pts=rect(0, .95, .30, .985)),
        'rplate': dict(view='rear', mat='Body', cut=.012, pts=rect(0, .64, .275, .83), smooth=False),
        'diff': dict(view='rear', mat='Trim', pts=[(0, .25), (.76, .25), (.82, .38), (.66, .40), (0, .40)], smooth=False),
        'refl': dict(view='rear', mat='LensRed', pts=rect(.70, .41, .80, .43), smooth=False),
        'dlo': dict(view='side', mat='Glass', smooth=False, pts=[(1.95, .94), (2.52, 1.31), (2.70, 1.38), (3.25, 1.38), (3.62, 1.26), (3.99, 1.03), (3.99, .97), (1.95, .93)]),
        'bpil': dict(view='side', mat='Frit', smooth=False, pts=[(2.68, .94), (2.80, .94), (2.79, 1.44), (2.67, 1.44)]),
        'cdiv': dict(view='side', mat='Frit', smooth=False, pts=[(3.52, .96), (3.57, .96), (3.57, 1.40), (3.52, 1.40)]),
    },
    gaps=[
        dict(view='side', pts=[(1.86, .96), (1.80, .70), (1.78, .25)]), dict(view='side', pts=[(2.75, .97), (2.76, .24)]),
        dict(view='side', pts=[(3.57, 1.0), (3.53, .76), (3.43, .60), (3.36, .45), (3.35, .25)]), dict(view='side', pts=[(1.78, .252), (3.35, .252)]),
        dict(view='side', pts=[(2.45, .84), (2.59, .84), (2.59, .862), (2.45, .862), (2.45, .84)]), dict(view='side', pts=[(3.27, .855), (3.41, .855), (3.41, .877), (3.27, .877), (3.27, .855)]),
        dict(view='top', pts=[(.20, 0), (.22, .40), (.28, .62), (.45, .77), (1.0, .81), (1.66, .78)]),
        dict(view='top', pts=[(4.26, 0), (4.27, .60), (4.30, .78), (4.6, .80), (4.69, .79)]),
        dict(view='rear', pts=[(0, .905), (.30, .905), (.33, .93)]),
    ],
    rim='multi10', rimdark=True, paint='silver',
    plates=dict(front=(0.0, .40, .52, .11), rear=(.0, .735, .52, .11)),
)
SPECS['raftaar'] = R

# ---------------- BADSHAH: compact crossover SUV ----------------
B = dict(
    L=4.66, W=1.865, H=1.66, wr=.371, rimR=0.225, tyreW=.235, track=1.62, axles=[.92, 3.675], agap=.035, wellY=.63,
    top=[(0, .86), (.10, .95), (.25, 1.0), (.8, 1.05), (1.5, 1.11), (2.0, 1.115), (3.0, 1.14), (3.9, 1.17), (4.4, 1.17), (4.6, 1.14), (4.66, 1.10)],
    bot=[(0, .40), (.2, .34), (.55, .22), (4.2, .22), (4.45, .32), (4.66, .42)],
    plan=[(0, .88), (.4, .92), (.9, .9325), (3.7, .9325), (4.3, .92), (4.66, .89)],
    sec=[(0, .94), (.15, .97), (.35, .995), (.55, 1.0), (.75, .995), (.9, .975), (1.0, .94), (1.15, .86)],
    creases=[dict(z0=.76, z1=.80, k=.10, dir='up', x0=.4, x1=4.45), dict(z0=.30, z1=.33, k=.12, dir='dn', x0=1.3, x1=3.3)],
    crownp=[(0, .03), (1.45, .05), (2.0, .02), (4.66, .02)],
    nose=[(.36, .16), (.45, .06), (.55, .02), (.70, 0), (.85, .01), (.92, .04), (.97, .09), (1.0, .18), (1.05, .40)], noseA=.30, noseP=2.4,
    tail=[(.42, .13), (.52, .05), (.65, .02), (.85, 0), (1.0, .01), (1.10, .05), (1.16, .10)], tailA=.22, tailP=2.6,
    roof=[(1.40, .98), (1.52, 1.11), (1.8, 1.29), (2.05, 1.455), (2.3, 1.57), (2.6, 1.612), (3.2, 1.608), (3.8, 1.585), (4.05, 1.555), (4.3, 1.43), (4.5, 1.28), (4.60, 1.17), (4.68, 1.10)],
    roofmid=3.0, bowf=.16, bowr=.07, gref=.68, rcrown=.025,
    gplan=[(1.45, .75), (1.8, .84), (2.3, .86), (3.8, .85), (4.3, .80), (4.68, .72)], tumble=.40, rg_n=.3,
    r_ts=.035, r_f=.06, r_r=.05, r_roof=.07, r_belt=.016, haunch=.022, lip=.01, lipw=.05,
    mirrors=[(1.86, 1.03, 1.22, .055, .115, .07)], rails=[(2.35, 4.2, .585, .035)],
    ws_frit=.03, beltchrome=(1.85, 4.32), clad=dict(h=.17, ring=.065),
    masks={
        'hl': dict(view='front', mat='Smoke', pts=[(.66, .865), (.84, .866), (.91, .878), (.915, .935), (.68, .937)], smooth=False),
        'hlp1': dict(view='front', mat='Chrome', smooth=False, pts=rect(.72, .885, .77, .915)), 'hlp2': dict(view='front', mat='Chrome', smooth=False, pts=rect(.80, .887, .85, .917)),
        'hlbar': dict(view='front', mat='Lens', smooth=False, pts=[(.68, .926), (.91, .926), (.912, .932), (.68, .932)]),
        'grille': dict(view='front', mat='Frit', barmat='Trim', ring=(.012, 'Smoke'), cut=.035, bars='slats', bp=dict(pitch=.034, t=.012),
                       pts=[(0, .50), (.46, .50), (.58, .58), (.615, .74), (.60, .90), (.55, .935), (0, .94)], n=8),
        'drl1': dict(view='front', mat='Lens', smooth=False, pts=[(.62, .60), (.632, .60), (.672, .935), (.66, .935)]),
        'drl2': dict(view='front', mat='Lens', smooth=False, pts=[(.635, .58), (.70, .56), (.705, .57), (.64, .59)]),
        'fog': dict(view='front', mat='Frit', cut=.015, pts=[(.68, .40), (.84, .41), (.87, .53), (.72, .54)]),
        'low': dict(view='front', mat='Trim', pts=[(0, .30), (.60, .30), (.72, .40), (0, .42)], smooth=False),
        'skid': dict(view='front', mat='Chrome', smooth=False, pts=[(0, .335), (.42, .335), (.44, .36), (0, .36)]),
        'tl': dict(view='rear', mat='LensRed', smooth=False, pts=[(.50, 1.015), (.88, .995), (.905, 1.03), (.88, 1.085), (.52, 1.095)]),
        'tlside': dict(view='side', mat='LensRed', nmin=.5, pts=[(4.48, 1.0), (4.70, .99), (4.70, 1.09), (4.52, 1.09)]),
        'tlled': dict(view='rear', mat='LedR', smooth=False, pts=[(0, 1.052), (.88, 1.045), (.88, 1.055), (0, 1.062)]),
        'rplate': dict(view='rear', mat='Body', cut=.012, pts=rect(0, .70, .275, .89), smooth=False),
        'rlow': dict(view='rear', mat='Trim', smooth=False, pts=[(0, .30), (.84, .30), (.90, .52), (0, .52)]),
        'rskid': dict(view='rear', mat='Chrome', smooth=False, pts=rect(0, .34, .48, .37)),
        'refl': dict(view='rear', mat='LensRed', smooth=False, pts=rect(.70, .46, .82, .48)),
        'dlo': dict(view='side', mat='Glass', smooth=False, ring=(.012, 'Chrome'), pts=[(1.86, 1.125), (2.32, 1.48), (2.50, 1.555), (3.80, 1.535), (4.05, 1.465), (4.30, 1.23), (4.30, 1.18), (1.86, 1.11)]),
        'bpil': dict(view='side', mat='Frit', smooth=False, pts=[(2.66, 1.1), (2.80, 1.1), (2.79, 1.62), (2.65, 1.62)]),
        'cpil': dict(view='side', mat='Frit', smooth=False, pts=[(3.55, 1.1), (3.66, 1.1), (3.66, 1.6), (3.55, 1.6)]),
    },
    gaps=[
        dict(view='side', pts=[(1.72, 1.12), (1.66, .80), (1.64, .40)]), dict(view='side', pts=[(2.72, 1.13), (2.73, .40)]),
        dict(view='side', pts=[(3.64, 1.16), (3.62, .80), (3.50, .64), (3.40, .50), (3.38, .40)]),
        dict(view='side', pts=[(2.42, .985), (2.56, .985), (2.56, 1.01), (2.42, 1.01), (2.42, .985)]), dict(view='side', pts=[(3.36, 1.005), (3.50, 1.005), (3.50, 1.03), (3.36, 1.03), (3.36, 1.005)]),
        dict(view='top', pts=[(.22, 0), (.24, .45), (.30, .70), (.55, .82), (1.0, .845), (1.50, .82)]),
        dict(view='rear', pts=[(0, .97), (.48, .965), (.50, 1.0), (.52, 1.10), (.62, 1.22)]),
    ],
    rim='split5', paint='black',
    plates=dict(front=(0.0, .45, .52, .11), rear=(.0, .795, .52, .11)),
)
SPECS['badshah'] = B

# ---------------- DALA: double-cabin pickup ----------------
DL = dict(
    L=5.33, W=1.855, H=1.815, wr=.388, rimR=0.197, tyreW=.265, track=1.54, axles=[.93, 4.015], agap=.04, wellY=.60, zmin=.25,
    top=[(0, 1.02), (.08, 1.08), (.2, 1.11), (.8, 1.15), (1.55, 1.21), (2.2, 1.215), (3.4, 1.24), (3.6, 1.20), (5.25, 1.20), (5.33, 1.19)],
    bot=[(0, .55), (.3, .44), (.7, .40), (4.6, .42), (5.0, .50), (5.33, .56)],
    plan=[(0, .86), (.4, .912), (.9, .9275), (5.33, .92)],
    sec=[(0, .95), (.15, .98), (.35, .995), (.55, 1.0), (.8, .995), (.95, .98), (1.0, .955), (1.15, .88)],
    creases=[dict(z0=.80, z1=.84, k=.08, dir='up', x0=.4, x1=5.2)],
    crownp=[(0, .03), (1.5, .04), (2.0, .015), (5.33, .0)],
    nose=[(.50, .18), (.60, .08), (.70, .03), (.85, 0), (.95, .01), (1.0, .04), (1.05, .10), (1.10, .24)], noseA=.26, noseP=2.6,
    tail=[(.50, .05), (.58, 0), (1.18, 0), (1.21, .01)], tailA=.03, tailP=3.0,
    roof=[(1.45, 1.10), (1.56, 1.20), (1.85, 1.42), (2.15, 1.64), (2.40, 1.76), (2.7, 1.80), (3.2, 1.80), (3.36, 1.785), (3.42, 1.72), (3.45, 1.30)],
    roofmid=2.9, bowf=.14, bowr=.0, gref=.70, rcrown=.02,
    gplan=[(1.47, .74), (1.8, .82), (2.4, .84), (3.45, .84)], tumble=.30, rg_n=.5,
    r_ts=.03, r_f=.05, r_r=.015, r_roof=.06, r_belt=.014, haunch=.025, lip=.014, lipw=.055,
    bed=dict(x0=3.50, wall=.045, floor=.80),
    mirrors=[(1.80, 1.07, 1.37, .06, .125, .085)],
    boxes=[(3.54, 3.62, .56, .63, 1.18, 1.64, .015), (3.54, 3.62, 0, .63, 1.58, 1.64, .015), (1.70, 3.40, .84, .96, .44, .47, .01),
           (5.27, 5.39, 0, .88, .50, .62, .012)],
    ws_frit=.03, beltchrome=(1.75, 3.33),
    masks={
        'hl': dict(view='front', mat='Smoke', pts=[(.50, .93), (.78, .935), (.905, .955), (.90, 1.035), (.80, 1.045), (.54, 1.03)]),
        'hlp1': dict(view='front', mat='Chrome', pts=circ(.66, .985, .033)), 'hlp2': dict(view='front', mat='Chrome', pts=circ(.78, .99, .03)),
        'drl': dict(view='front', mat='Lens', smooth=False, pts=[(.52, 1.012), (.80, 1.03), (.89, 1.02), (.89, 1.028), (.80, 1.037), (.52, 1.02)]),
        'grille': dict(view='front', mat='Trim', barmat='Chrome', ring=(.02, 'Chrome'), cut=.04, bars='slats', bp=dict(pitch=.075, t=.022, v0=.0),
                       pts=[(0, .66), (.42, .66), (.50, .74), (.53, .92), (.50, 1.02), (0, 1.035)], smooth=False),
        'fog': dict(view='front', mat='Frit', cut=.02, pts=[(.60, .56), (.84, .57), (.88, .70), (.66, .72)]),
        'fogl': dict(view='front', mat='Lens', smooth=False, pts=rect(.68, .62, .82, .64)),
        'low': dict(view='front', mat='Trim', smooth=False, pts=[(0, .42), (.74, .42), (.86, .56), (0, .58)]),
        'skid': dict(view='front', mat='Chrome', smooth=False, pts=[(0, .46), (.46, .46), (.48, .50), (0, .50)]),
        'tl': dict(view='rear', mat='LensRed', smooth=False, pts=[(.82, .82), (.915, .82), (.915, 1.16), (.84, 1.16)]),
        'tlled': dict(view='rear', mat='LedR', smooth=False, pts=[(.86, .86), (.875, .86), (.875, 1.12), (.86, 1.12)]),
        'step': dict(view='rear', mat='Chrome', xlim=.1, nmin=-1.1, smooth=False, pts=rect(0, .49, .90, .63)),
        'rplate': dict(view='rear', mat='Body', cut=.01, pts=rect(0, .80, .275, .98), smooth=False),
        'dlo': dict(view='side', mat='Glass', smooth=False, pts=[(1.77, 1.26), (2.27, 1.66), (2.45, 1.745), (3.30, 1.745), (3.34, 1.70), (3.34, 1.26)]),
        'bpil': dict(view='side', mat='Frit', smooth=False, pts=[(2.62, 1.2), (2.74, 1.2), (2.74, 1.82), (2.62, 1.82)]),
        'bar': dict(view='side', mat='Frit', smooth=False, nmin=-1, pts=rect(3.52, 1.21, 3.64, 1.66)),
        'step2': dict(view='side', mat='Trim', smooth=False, nmin=-1, pts=rect(1.68, .43, 3.42, .48)),
    },
    gaps=[
        dict(view='side', pts=[(1.70, 1.26), (1.64, .90), (1.62, .45)]), dict(view='side', pts=[(2.68, 1.27), (2.69, .45)]),
        dict(view='side', pts=[(3.36, 1.28), (3.36, .45)]), dict(view='side', pts=[(1.62, .455), (3.36, .455)]),
        dict(view='side', pts=[(2.38, 1.13), (2.52, 1.13), (2.52, 1.155), (2.38, 1.155), (2.38, 1.13)]), dict(view='side', pts=[(3.12, 1.145), (3.26, 1.145), (3.26, 1.17), (3.12, 1.17), (3.12, 1.145)]),
        dict(view='top', pts=[(.20, 0), (.22, .45), (.28, .75), (.55, .84), (1.0, .855), (1.52, .83)]),
        dict(view='rear', pts=[(0, .66), (.80, .66), (.80, 1.19)]),
    ],
    rim='six', paint='white',
    plates=dict(front=(0.0, .53, .52, .11), rear=(.0, .89, .52, .11)),
)
SPECS['dala'] = DL

# ---------------- PAHALWAN: full-size 4x4 ----------------
P = dict(
    L=4.985, W=1.98, H=1.925, wr=.40, rimR=0.209, tyreW=.265, track=1.66, axles=[.89, 3.74], agap=.04, wellY=.66, zmin=.2,
    top=[(0, 1.0), (.08, 1.08), (.2, 1.125), (.8, 1.17), (1.40, 1.22), (2.5, 1.235), (4.0, 1.26), (4.9, 1.26), (4.985, 1.22)],
    bot=[(0, .48), (.25, .40), (.6, .31), (4.3, .31), (4.6, .40), (4.985, .50)],
    plan=[(0, .93), (.3, .975), (.8, .99), (4.6, .99), (4.985, .97)],
    sec=[(0, .95), (.12, .98), (.3, .995), (.55, 1.0), (.8, .998), (.95, .985), (1.0, .96), (1.15, .90)],
    creases=[dict(z0=.80, z1=.82, k=.08, dir='up', x0=.3, x1=4.9), dict(z0=.27, z1=.27, k=.10, dir='dn', x0=1.2, x1=3.4)],
    crownp=[(0, .02), (1.4, .03), (2.0, .01), (4.985, .01)],
    nose=[(.45, .14), (.55, .05), (.65, .015), (.8, 0), (1.0, .0), (1.08, .02), (1.12, .06), (1.16, .14)], noseA=.16, noseP=3.0,
    tail=[(.5, .07), (.6, .015), (.9, 0), (1.2, 0), (1.26, .02)], tailA=.08, tailP=3.0,
    roof=[(1.30, 1.12), (1.40, 1.22), (1.7, 1.48), (1.95, 1.72), (2.15, 1.855), (2.45, 1.912), (3.5, 1.925), (4.5, 1.915), (4.72, 1.88), (4.86, 1.62), (4.94, 1.32), (4.98, 1.22)],
    roofmid=3.2, bowf=.12, bowr=.03, gref=.72, rcrown=.02,
    gplan=[(1.32, .80), (1.6, .88), (2.2, .90), (4.4, .90), (4.8, .86), (4.98, .80)], tumble=.25, rg_n=.5,
    r_ts=.03, r_f=.045, r_r=.035, r_roof=.06, r_belt=.014, haunch=.025, lip=.014, lipw=.055,
    mirrors=[(1.64, 1.11, 1.40, .06, .13, .088)], rails=[(2.3, 4.6, .68, .04)],
    ws_frit=.03, beltchrome=(1.62, 4.72), clad=dict(h=.12, ring=.0),
    masks={
        'hl': dict(view='front', mat='Smoke', smooth=False, pts=[(.63, .93), (.92, .93), (.955, .96), (.955, 1.05), (.65, 1.055)]),
        'hlp1': dict(view='front', mat='Chrome', smooth=False, pts=rect(.68, .955, .75, 1.0)), 'hlp2': dict(view='front', mat='Chrome', smooth=False, pts=rect(.78, .955, .85, 1.0)),
        'drl': dict(view='front', mat='Lens', smooth=False, pts=[(.65, 1.03), (.94, 1.03), (.94, 1.04), (.65, 1.04)]),
        'drl2': dict(view='front', mat='Lens', smooth=False, pts=[(.88, .94), (.89, .94), (.89, 1.03), (.88, 1.03)]),
        'grille': dict(view='front', mat='Trim', barmat='Chrome', ring=(.022, 'Chrome'), cut=.045, bars='slats', bp=dict(pitch=.085, t=.03, v0=.02),
                       pts=[(0, .70), (.58, .70), (.61, .73), (.61, 1.04), (.58, 1.065), (0, 1.07)], smooth=False),
        'fog': dict(view='front', mat='Frit', cut=.02, smooth=False, pts=[(.66, .55), (.90, .55), (.92, .66), (.68, .66)]),
        'fogl': dict(view='front', mat='Lens', smooth=False, pts=rect(.70, .585, .86, .605)),
        'low': dict(view='front', mat='Trim', smooth=False, pts=[(0, .40), (.84, .40), (.92, .52), (0, .54)]),
        'skid': dict(view='front', mat='Chrome', smooth=False, pts=[(0, .43), (.50, .43), (.52, .48), (0, .48)]),
        'tl': dict(view='rear', mat='LensRed', smooth=False, pts=[(.66, 1.02), (.955, 1.0), (.96, 1.22), (.70, 1.225)]),
        'tlled': dict(view='rear', mat='LedR', smooth=False, pts=[(.70, 1.10), (.95, 1.095), (.95, 1.105), (.70, 1.11)]),
        'garn': dict(view='rear', mat='Chrome', smooth=False, pts=rect(0, 1.14, .66, 1.165)),
        'rplate': dict(view='rear', mat='Body', cut=.012, pts=rect(0, .90, .275, 1.09), smooth=False),
        'rlow': dict(view='rear', mat='Trim', smooth=False, pts=[(0, .40), (.90, .40), (.96, .60), (0, .60)]),
        'tlside': dict(view='side', mat='LensRed', nmin=.5, smooth=False, pts=[(4.86, 1.0), (5.0, 1.0), (5.0, 1.22), (4.86, 1.22)]),
        'dlo': dict(view='side', mat='Glass', smooth=False, ring=(.012, 'Chrome'), pts=[(1.66, 1.25), (2.12, 1.77), (2.28, 1.85), (4.52, 1.85), (4.62, 1.80), (4.62, 1.25)]),
        'bpil': dict(view='side', mat='Frit', smooth=False, pts=[(2.55, 1.2), (2.68, 1.2), (2.68, 1.93), (2.55, 1.93)]),
        'cpil': dict(view='side', mat='Frit', smooth=False, pts=[(3.58, 1.2), (3.70, 1.2), (3.70, 1.93), (3.58, 1.93)]),
    },
    gaps=[
        dict(view='side', pts=[(1.62, 1.25), (1.56, .90), (1.55, .38)]), dict(view='side', pts=[(2.62, 1.26), (2.62, .36)]),
        dict(view='side', pts=[(3.68, 1.27), (3.66, .85), (3.56, .72), (3.42, .55), (3.38, .36)]), dict(view='side', pts=[(1.55, .37), (3.38, .37)]),
        dict(view='side', pts=[(2.32, 1.10), (2.47, 1.10), (2.47, 1.125), (2.32, 1.125), (2.32, 1.10)]), dict(view='side', pts=[(3.40, 1.11), (3.55, 1.11), (3.55, 1.135), (3.40, 1.135), (3.40, 1.11)]),
        dict(view='top', pts=[(.14, 0), (.15, .55), (.22, .86), (.5, .93), (1.0, .95), (1.36, .93)]),
        dict(view='rear', pts=[(0, .62), (.66, .62), (.66, 1.0), (.70, 1.25), (.80, 1.86)]),
    ],
    rim='six', paint='white',
    plates=dict(front=(0.0, .49, .52, .11), rear=(.0, .995, .52, .11)),
)
SPECS['pahalwan'] = P

# ---------------- BULBUL: small sporty hatch ----------------
BL = dict(
    L=3.86, W=1.735, H=1.495, wr=.305, rimR=0.194, tyreW=.185, track=1.52, axles=[.73, 3.18], agap=.03, wellY=.60,
    top=[(0, .68), (.1, .76), (.25, .81), (.6, .86), (1.0, .93), (1.2, .955), (2.0, .99), (2.8, 1.03), (3.5, 1.05), (3.80, 1.02), (3.86, .98)],
    bot=[(0, .27), (.2, .20), (.45, .16), (3.3, .17), (3.6, .25), (3.86, .33)],
    plan=[(0, .82), (.4, .86), (.8, .8675), (3.1, .8675), (3.86, .84)],
    sec=[(0, .93), (.1, .965), (.3, .99), (.5, 1.0), (.72, .997), (.88, .978), (1.0, .94), (1.15, .86)],
    creases=[dict(z0=.79, z1=.86, k=.10, dir='up', x0=.3, x1=3.7)],
    crownp=[(0, .03), (1.1, .05), (1.5, .02), (3.86, .02)],
    nose=[(.17, .12), (.25, .05), (.35, .012), (.45, 0), (.56, .015), (.64, .05), (.72, .12), (.80, .25), (.85, .40)], noseA=.34, noseP=2.0,
    tail=[(.33, .10), (.45, .03), (.6, 0), (.9, 0), (1.0, .02), (1.05, .05)], tailA=.22, tailP=2.5,
    roof=[(1.08, .86), (1.20, .955), (1.45, 1.13), (1.75, 1.35), (2.0, 1.465), (2.3, 1.495), (2.9, 1.488), (3.3, 1.46), (3.52, 1.40), (3.70, 1.24), (3.80, 1.07), (3.87, .98)],
    roofmid=2.4, bowf=.16, bowr=.08, gref=.62, rcrown=.03,
    gplan=[(1.12, .68), (1.45, .78), (2.0, .80), (3.3, .79), (3.7, .74), (3.87, .66)], tumble=.42, rg_n=.35,
    r_ts=.035, r_f=.06, r_r=.06, r_roof=.07, r_belt=.016, haunch=.022, lip=.006,
    mirrors=[(1.38, .95, 1.0, .048, .10, .058)],
    ws_frit=.03, beltchrome=(1.30, 3.62), beltmat='Frit', rocker=.05,
    masks={
        'hl': dict(view='front', mat='Smoke', pts=[(.40, .625), (.62, .64), (.80, .675), (.852, .735), (.82, .79), (.62, .755), (.42, .69)]),
        'hlp1': dict(view='front', mat='Chrome', pts=circ(.56, .68, .028)), 'hlp2': dict(view='front', mat='Chrome', pts=circ(.68, .70, .028)),
        'drl': dict(view='front', mat='Lens', smooth=False, pts=[(.44, .69), (.62, .745), (.81, .78), (.81, .787), (.62, .752), (.44, .697)]),
        'grille': dict(view='front', mat='Trim', barmat='Trim', ring=(.012, 'Chrome'), cut=.03, bars='slats', bp=dict(pitch=.034, t=.013),
                       pts=[(0, .44), (.30, .44), (.38, .50), (.36, .62), (.28, .66), (0, .665)], n=10),
        'glow': dict(view='front', mat='Trim', cut=.015, pts=[(0, .27), (.40, .27), (.50, .31), (.44, .36), (0, .365)]),
        'corner': dict(view='front', mat='Frit', cut=.015, pts=[(.58, .30), (.72, .31), (.77, .44), (.64, .46)]),
        'tl': dict(view='rear', mat='LensRed', pts=[(.60, .83), (.80, .81), (.835, .90), (.80, 1.03), (.70, 1.04), (.62, .96)]),
        'tlled': dict(view='rear', mat='LedR', smooth=False, pts=[(.66, .90), (.80, .885), (.805, .895), (.665, .91)]),
        'tlside': dict(view='side', mat='LensRed', nmin=.5, pts=[(3.70, .84), (3.88, .83), (3.88, 1.03), (3.72, 1.04)]),
        'rplate': dict(view='rear', mat='Body', cut=.012, pts=rect(0, .74, .275, .93), smooth=False),
        'diff': dict(view='rear', mat='Trim', smooth=False, pts=[(0, .27), (.72, .27), (.78, .42), (0, .42)]),
        'refl': dict(view='rear', mat='LensRed', smooth=False, pts=rect(.62, .44, .74, .46)),
        'dlo': dict(view='side', mat='Glass', smooth=False, pts=[(1.28, .955), (1.98, 1.42), (2.12, 1.465), (3.2, 1.465), (3.42, 1.40), (3.64, 1.08), (3.64, 1.0), (1.28, .945)]),
        'apil': dict(view='side', mat='Frit', smooth=False, nmin=.2, pts=[(1.16, .93), (1.30, .95), (2.08, 1.47), (1.95, 1.52)]),
        'bpil': dict(view='side', mat='Frit', smooth=False, pts=[(2.15, .97), (2.26, .97), (2.25, 1.50), (2.14, 1.50)]),
        'cpil': dict(view='side', mat='Frit', smooth=False, pts=[(2.96, 1.0), (3.22, 1.0), (3.22, 1.47), (2.96, 1.47)]),
        'chdl': dict(view='side', mat='Trim', smooth=False, pts=rect(3.02, 1.12, 3.12, 1.145)),
    },
    gaps=[
        dict(view='side', pts=[(1.36, .96), (1.30, .70), (1.28, .25)]), dict(view='side', pts=[(2.20, .99), (2.21, .24)]),
        dict(view='side', pts=[(2.98, 1.02), (2.96, .76), (2.86, .58), (2.82, .40), (2.81, .25)]), dict(view='side', pts=[(1.28, .252), (2.81, .252)]),
        dict(view='side', pts=[(1.92, .88), (2.05, .88), (2.05, .905), (1.92, .905), (1.92, .88)]),
        dict(view='top', pts=[(.22, 0), (.24, .40), (.30, .62), (.45, .74), (.8, .78), (1.16, .76)]),
        dict(view='rear', pts=[(0, .70), (.56, .70), (.58, .80), (.60, 1.10), (.66, 1.40)]),
    ],
    rim='double5', rimdark=True, paint='red',
    plates=dict(front=(0.0, .40, .52, .11), rear=(.0, .835, .52, .11)),
)
SPECS['bulbul'] = BL

# ---------------- CHHOTU: tall 660cc city hatch ----------------
C = dict(
    L=3.395, W=1.475, H=1.49, wr=.281, rimR=0.187, tyreW=.145, track=1.30, axles=[.58, 2.96], agap=.03, wellY=.50,
    top=[(0, .66), (.08, .73), (.25, .79), (.5, .84), (.9, .89), (1.05, .905), (1.8, .93), (2.8, .96), (3.3, .97), (3.395, .95)],
    bot=[(0, .27), (.2, .21), (.4, .17), (2.75, .17), (3.0, .24), (3.395, .30)],
    plan=[(0, .70), (.3, .73), (.6, .7375), (3.0, .7375), (3.395, .725)],
    sec=[(0, .93), (.1, .965), (.3, .99), (.5, 1.0), (.75, .997), (.9, .985), (1.0, .955), (1.15, .88)],
    creases=[dict(z0=.78, z1=.80, k=.08, dir='up', x0=.3, x1=3.3)],
    crownp=[(0, .025), (1.0, .035), (1.4, .015), (3.395, .015)],
    nose=[(.17, .10), (.25, .04), (.35, .01), (.45, 0), (.55, .012), (.63, .04), (.70, .09), (.78, .20), (.84, .34)], noseA=.22, noseP=2.2,
    tail=[(.30, .06), (.40, .02), (.5, 0), (.9, 0), (.96, .012)], tailA=.12, tailP=2.8,
    roof=[(.95, .84), (1.05, .905), (1.3, 1.10), (1.55, 1.31), (1.78, 1.44), (2.0, 1.475), (2.8, 1.478), (3.15, 1.462), (3.30, 1.42), (3.36, 1.30), (3.39, 1.10), (3.40, .96)],
    roofmid=2.2, bowf=.12, bowr=.03, gref=.55, rcrown=.02,
    gplan=[(.97, .58), (1.25, .64), (1.8, .66), (3.0, .66), (3.3, .63), (3.40, .60)], tumble=.22, rg_n=.5,
    r_ts=.035, r_f=.06, r_r=.07, r_roof=.07, r_belt=.014, haunch=.008, lip=.004,
    mirrors=[(1.20, .80, .97, .045, .085, .055)],
    ws_frit=.045, beltchrome=(1.12, 2.88), beltmat='Frit',
    masks={
        'hl': dict(view='front', mat='Smoke', pts=[(.44, .675), (.62, .668), (.715, .70), (.722, .78), (.62, .792), (.47, .755)]),
        'hlp1': dict(view='front', mat='Chrome', pts=circ(.585, .728, .036)),
        'drl': dict(view='front', mat='Lens', smooth=False, pts=[(.48, .755), (.62, .782), (.70, .775), (.70, .782), (.62, .789), (.48, .762)]),
        'gup': dict(view='front', mat='Trim', barmat='Trim', ring=(.01, 'Chrome'), cut=.02, bars='slats', bp=dict(pitch=.022, t=.009), pts=[(0, .675), (.36, .68), (.40, .72), (.36, .75), (0, .752)], n=8),
        'glow': dict(view='front', mat='Trim', barmat='Trim', cut=.025, bars='slats', bp=dict(pitch=.036, t=.013), pts=[(0, .29), (.40, .29), (.46, .35), (.42, .43), (0, .44)], n=8),
        'fog': dict(view='front', mat='Frit', cut=.012, pts=circ(.58, .40, .045, 12)),
        'tl': dict(view='rear', mat='LensRed', pts=[(.50, .80), (.68, .79), (.715, .86), (.70, .97), (.56, .975), (.51, .90)]),
        'tlw': dict(view='rear', mat='Lens', pts=circ(.61, .84, .025)),
        'tlside': dict(view='side', mat='LensRed', nmin=.5, pts=[(3.24, .80), (3.40, .79), (3.40, .97), (3.27, .975)]),
        'rlow': dict(view='rear', mat='Trim', smooth=False, pts=[(0, .27), (.68, .27), (.73, .45), (0, .45)]),
        'refl': dict(view='rear', mat='LensRed', smooth=False, pts=rect(.40, .38, .56, .41)),
        'rplate': dict(view='rear', mat='Body', cut=.01, pts=rect(0, .47, .275, .64), smooth=False),
        'dlo': dict(view='side', mat='Glass', smooth=False, pts=[(1.12, .915), (1.58, 1.33), (1.75, 1.415), (2.80, 1.415), (2.88, 1.36), (2.88, .96), (1.12, .905)]),
        'bpil': dict(view='side', mat='Frit', smooth=False, pts=[(2.02, .92), (2.12, .92), (2.12, 1.48), (2.02, 1.48)]),
    },
    gaps=[
        dict(view='side', pts=[(1.14, .92), (1.08, .66), (1.06, .25)]), dict(view='side', pts=[(2.08, .94), (2.09, .23)]),
        dict(view='side', pts=[(2.92, .97), (2.90, .72), (2.78, .55), (2.70, .40), (2.68, .23)]), dict(view='side', pts=[(1.06, .235), (2.68, .235)]),
        dict(view='side', pts=[(1.76, .84), (1.88, .84), (1.88, .862), (1.76, .862), (1.76, .84)]), dict(view='side', pts=[(2.55, .86), (2.67, .86), (2.67, .882), (2.55, .882), (2.55, .86)]),
        dict(view='top', pts=[(.18, 0), (.20, .40), (.28, .60), (.5, .68), (1.0, .67)]),
        dict(view='rear', pts=[(0, .46), (.45, .46), (.48, .78), (.50, 1.0), (.55, 1.40)]),
    ],
    rim='six', paint='white',
    plates=dict(front=(0.0, .48, .52, .11), rear=(.0, .555, .52, .11)),
)
SPECS['chhotu'] = C

# ---------------- JEETA: small cab-over pickup ----------------
J = dict(
    L=3.395, W=1.475, H=1.765, wr=.275, rimR=0.159, tyreW=.145, track=1.25, axles=[.62, 2.46], agap=.035, wellY=.50,
    top=[(0, 1.0), (.05, 1.04), (.2, 1.06), (1.3, 1.08), (1.42, 1.06), (3.395, 1.06)],
    bot=[(0, .40), (.2, .36), (.5, .33), (3.2, .34), (3.395, .40)],
    plan=[(0, .70), (.2, .735), (3.395, .7375)],
    sec=[(0, .96), (.15, .985), (.5, 1.0), (.9, .995), (1.0, .97), (1.15, .9)],
    creases=[dict(z0=.55, z1=.55, k=.06, dir='dn', x0=.0, x1=1.35)],
    crownp=[(0, .01), (3.395, .0)],
    nose=[(.38, .02), (.45, 0), (.95, 0), (1.0, .02), (1.05, .06)], noseA=.08, noseP=3.0,
    tail=[(.40, .01), (.45, 0), (1.06, 0)], tailA=.01, tailP=3.0,
    roof=[(-.05, .9), (0.0, 1.0), (.10, 1.12), (.25, 1.40), (.42, 1.64), (.58, 1.745), (.75, 1.765), (1.20, 1.765), (1.27, 1.74), (1.31, 1.60), (1.33, 1.1)],
    roofmid=.9, bowf=.06, bowr=.0, gref=.62, rcrown=.015,
    gplan=[(0, .67), (.2, .70), (1.2, .705), (1.33, .69)], tumble=.06, rg_n=.5,
    r_ts=.03, r_f=.04, r_r=.015, r_roof=.06, r_belt=.012, haunch=.0, lip=.006,
    bed=dict(x0=1.42, wall=.04, floor=.80),
    mirrors=[(.38, .86, 1.30, .04, .07, .085)],
    ws_frit=.04,
    masks={
        'hl': dict(view='front', mat='Smoke', smooth=False, pts=[(.46, .64), (.69, .64), (.70, .76), (.47, .76)]),
        'hlp1': dict(view='front', mat='Chrome', pts=circ(.555, .70, .04)),
        'drl': dict(view='front', mat='Lens', smooth=False, pts=rect(.62, .66, .66, .745)),
        'grille': dict(view='front', mat='Trim', barmat='Trim', cut=.02, bars='slats', bp=dict(pitch=.03, t=.012), smooth=False, pts=rect(0, .64, .42, .76)),
        'low': dict(view='front', mat='Trim', smooth=False, pts=rect(0, .40, .75, .52)),
        'tl': dict(view='rear', mat='LensRed', smooth=False, pts=rect(.52, .55, .72, .68)),
        'tla': dict(view='rear', mat='Lens', smooth=False, pts=rect(.52, .55, .58, .68)),
        'dlo': dict(view='side', mat='Glass', smooth=False, pts=[(.26, 1.10), (.46, 1.60), (.58, 1.70), (1.22, 1.70), (1.22, 1.10)]),
    },
    gaps=[
        dict(view='side', pts=[(.22, 1.08), (.22, .45)]), dict(view='side', pts=[(1.24, 1.10), (1.24, .45)]), dict(view='side', pts=[(.22, .45), (1.24, .45)]),
        dict(view='side', pts=[(1.06, .98), (1.16, .98), (1.16, 1.0), (1.06, 1.0), (1.06, .98)]),
        dict(view='rear', pts=[(0, .78), (.70, .78)]),
    ],
    rim='steel', paint='white',
    plates=dict(front=(0.0, .47, .45, .10), rear=(.0, .62, .45, .10)),
)
SPECS['jeeta'] = J

# ================= v3 changes (fronts, stance, mirrors, tyres) =================
def _upd(D, **kw): D.update(kw)
def _shift(pts, dz=0): return [(x, z + dz) for x, z in pts]

# SHAHEEN: sharper front, slim swept lamps, lighter rear quarter
_upd(S, noseA=.32, r_f=.045, beltchrome=(1.82, 3.82))
S['masks'].update(
    hl=dict(view='front', mat='Smoke', smooth=False, pts=[(.36, .700), (.56, .716), (.74, .742), (.858, .768), (.866, .802), (.80, .800), (.58, .762), (.38, .732)]),
    hlproj1=dict(view='front', mat='Chrome', smooth=False, pts=rect(.60, .726, .64, .748)),
    hlproj2=dict(view='front', mat='Chrome', smooth=False, pts=rect(.67, .734, .71, .757)),
    hlproj3=dict(view='front', mat='Chrome', smooth=False, pts=rect(.74, .745, .78, .768)),
    drl=dict(view='front', mat='Lens', smooth=False, pts=[(.38, .703), (.58, .719), (.76, .746), (.852, .771), (.852, .778), (.76, .753), (.58, .726), (.38, .710)]),
    gup=dict(view='front', mat='Frit', cut=.010, smooth=False, pts=[(0, .688), (.30, .692), (.37, .706), (.30, .718), (0, .72)]),
    gbar=dict(view='front', mat='Chrome', smooth=False, pts=[(0, .722), (.34, .72), (.38, .713), (.34, .726), (0, .728)]),
    glow=dict(view='front', mat='Trim', barmat='Trim', cut=.035, bars='slats', bp=dict(pitch=.042, t=.014), smooth=False,
              pts=[(0, .27), (.50, .27), (.60, .35), (.555, .52), (.40, .565), (0, .58)]),
    corner=dict(view='front', mat='Frit', cut=.016, smooth=False, pts=[(.64, .30), (.80, .32), (.845, .53), (.75, .565), (.62, .42)]),
    cornerled=dict(view='front', mat='Lens', smooth=False, pts=[(.785, .345), (.80, .345), (.832, .51), (.817, .51)]),
    dlo=dict(view='side', mat='Glass', smooth=False, pts=[(1.78, .975), (2.40, 1.335), (2.56, 1.40), (3.14, 1.40), (3.42, 1.33), (3.86, 1.045), (3.86, .99), (1.78, .96)]),
)

# RAFTAAR: low slim nose, long bonnet, sloping fastback roof (clearly lower and longer than Shaheen)
_upd(R, H=1.40, noseA=.34, r_f=.045, roofmid=3.0, beltchrome=(2.06, 4.06),
     top=[(0, .56), (.10, .645), (.3, .705), (.8, .768), (1.3, .83), (1.72, .885), (2.2, .925), (3.0, .96), (3.8, .99), (4.2, 1.012), (4.5, 1.03), (4.61, 1.045), (4.68, 1.03)],
     nose=[(.17, .14), (.25, .06), (.35, .015), (.45, 0), (.53, .02), (.58, .06), (.63, .13), (.68, .25)],
     roof=[(1.72, .87), (1.86, .94), (2.1, 1.07), (2.4, 1.24), (2.65, 1.345), (2.9, 1.393), (3.1, 1.40), (3.35, 1.38), (3.65, 1.30), (3.95, 1.18), (4.2, 1.08), (4.36, 1.025)],
     gplan=[(1.74, .70), (2.0, .80), (2.5, .83), (3.4, .82), (3.95, .75), (4.36, .64)])
R['mirrors'] = [(2.12, .975, .99, .05, .105, .058)]
R['masks'].update(
    hl=dict(view='front', mat='Smoke', smooth=False, pts=[(.40, .600), (.62, .606), (.80, .622), (.872, .645), (.870, .676), (.78, .662), (.60, .636), (.42, .620)]),
    hlp1=dict(view='front', mat='Chrome', smooth=False, pts=rect(.60, .614, .63, .631)), hlp2=dict(view='front', mat='Chrome', smooth=False, pts=rect(.66, .618, .69, .636)),
    hlp3=dict(view='front', mat='Chrome', smooth=False, pts=rect(.72, .624, .75, .643)), hlp4=dict(view='front', mat='Chrome', smooth=False, pts=rect(.78, .632, .81, .652)),
    drl=dict(view='front', mat='Lens', smooth=False, pts=[(.42, .619), (.60, .635), (.78, .661), (.866, .674), (.866, .680), (.78, .667), (.60, .641), (.42, .625)]),
    gup=dict(view='front', mat='Frit', barmat='Trim', cut=.016, bars='mesh', bp=dict(pitch=.024, t=.007), smooth=False, pts=[(0, .545), (.28, .55), (.36, .572), (.31, .598), (0, .602)]),
    glow=dict(view='front', mat='Trim', barmat='Trim', cut=.035, bars='mesh', bp=dict(pitch=.036, t=.010), smooth=False,
              pts=[(0, .255), (.58, .255), (.665, .30), (.61, .44), (.46, .468), (0, .474)]),
    corner=dict(view='front', mat='Frit', cut=.02, smooth=False, pts=[(.68, .30), (.81, .31), (.845, .46), (.75, .49), (.66, .43)]),
    cornerled=dict(view='front', mat='Lens', smooth=False, pts=[(.70, .468), (.83, .452), (.835, .46), (.705, .476)]),
    dlo=dict(view='side', mat='Glass', smooth=False, pts=[(2.08, .935), (2.62, 1.285), (2.80, 1.36), (3.30, 1.365), (3.70, 1.245), (4.06, 1.03), (4.06, .965), (2.08, .925)]),
    bpil=dict(view='side', mat='Frit', smooth=False, pts=[(2.76, .94), (2.88, .94), (2.87, 1.43), (2.75, 1.43)]),
    cdiv=dict(view='side', mat='Frit', smooth=False, pts=[(3.58, .96), (3.63, .96), (3.63, 1.36), (3.58, 1.36)]),
)
R['gaps'] = [
    dict(view='side', pts=[(1.98, .95), (1.92, .70), (1.90, .25)]), dict(view='side', pts=[(2.83, .965), (2.84, .24)]),
    dict(view='side', pts=[(3.64, 1.0), (3.60, .76), (3.50, .60), (3.42, .45), (3.40, .25)]), dict(view='side', pts=[(1.90, .252), (3.40, .252)]),
    dict(view='side', pts=[(2.55, .84), (2.69, .84), (2.69, .862), (2.55, .862), (2.55, .84)]), dict(view='side', pts=[(3.33, .855), (3.47, .855), (3.47, .877), (3.33, .877), (3.33, .855)]),
    dict(view='top', pts=[(.20, 0), (.22, .40), (.28, .62), (.45, .77), (1.0, .81), (1.78, .78)]),
    dict(view='top', pts=[(4.32, 0), (4.33, .60), (4.36, .78), (4.6, .80), (4.69, .79)]),
    dict(view='rear', pts=[(0, .905), (.30, .905), (.33, .93)]),
]
R['plates'] = dict(front=(0.0, .375, .52, .11), rear=(.0, .735, .52, .11))

# BADSHAH: slim wide upper grille, lamps high at its top corners, separate lower intake (crossover nose)
for k in ('drl1', 'drl2', 'hlbar'): B['masks'].pop(k, None)
B['masks'].update(
    grille=dict(view='front', mat='Frit', barmat='Trim', ring=(.010, 'Chrome'), cut=.03, bars='slats', bp=dict(pitch=.024, t=.009), smooth=False,
                pts=[(0, .79), (.50, .79), (.565, .83), (.565, .885), (.525, .905), (0, .91)]),
    hl=dict(view='front', mat='Smoke', smooth=False, pts=[(.535, .858), (.70, .862), (.86, .872), (.918, .892), (.918, .936), (.70, .938), (.56, .930), (.535, .905)]),
    hlp1=dict(view='front', mat='Chrome', smooth=False, pts=rect(.65, .876, .71, .912)), hlp2=dict(view='front', mat='Chrome', smooth=False, pts=rect(.75, .879, .81, .915)),
    hlled=dict(view='front', mat='Lens', smooth=False, pts=[(.56, .921), (.912, .923), (.914, .930), (.56, .928)]),
    lowg=dict(view='front', mat='Trim', barmat='Trim', cut=.035, bars='mesh', bp=dict(pitch=.04, t=.011), smooth=False, pts=[(0, .42), (.50, .42), (.59, .49), (.555, .615), (0, .625)]),
    fog=dict(view='front', mat='Frit', cut=.016, smooth=False, pts=[(.66, .42), (.84, .43), (.875, .60), (.70, .625)]),
    fogl=dict(view='front', mat='Lens', smooth=False, pts=[(.70, .585), (.85, .575), (.853, .585), (.703, .595)]),
    low=dict(view='front', mat='Trim', smooth=False, pts=[(0, .30), (.60, .30), (.72, .40), (0, .405)]),
)
B['plates'] = dict(front=(0.0, .705, .52, .11), rear=(.0, .795, .52, .11))

# DALA: taller, heavier, upright front, black flares
Z6 = .06
_upd(DL, H=1.875, noseA=.16, r_f=.04, haunch=.035, lip=.022, lipw=.06, clad=dict(h=.13, ring=.055),
     top=[(0, 1.10), (.08, 1.15), (.2, 1.18), (.8, 1.21), (1.55, 1.27), (2.2, 1.275), (3.4, 1.30), (3.6, 1.26), (5.25, 1.26), (5.33, 1.25)],
     bot=[(0, .58), (.3, .47), (.7, .43), (4.6, .45), (5.0, .53), (5.33, .59)],
     nose=[(.50, .16), (.60, .07), (.70, .025), (.85, 0), (.95, .005), (1.02, .02), (1.10, .05), (1.17, .12)],
     roof=_shift(DL['roof'], Z6), bed=dict(x0=3.50, wall=.045, floor=.84))
DL['boxes'] = [(3.54, 3.62, .56, .63, 1.24, 1.70, .015), (3.54, 3.62, 0, .63, 1.64, 1.70, .015), (1.70, 3.40, .84, .96, .47, .50, .01), (5.27, 5.39, 0, .88, .53, .65, .012)]
DL['mirrors'] = [(1.80, 1.07, 1.43, .06, .125, .085)]
DL['masks'].update(
    hl=dict(view='front', mat='Smoke', smooth=False, pts=[(.52, .985), (.80, .99), (.912, 1.015), (.905, 1.095), (.80, 1.105), (.56, 1.09)]),
    hlp1=dict(view='front', mat='Chrome', pts=circ(.66, 1.04, .034)), hlp2=dict(view='front', mat='Chrome', pts=circ(.785, 1.045, .031)),
    drl=dict(view='front', mat='Lens', smooth=False, pts=[(.54, .995), (.80, 1.0), (.90, 1.022), (.90, 1.03), (.80, 1.008), (.54, 1.003)]),
    grille=dict(view='front', mat='Trim', barmat='Chrome', ring=(.026, 'Chrome'), cut=.045, bars='slats', bp=dict(pitch=.072, t=.026, v0=.0), smooth=False,
                pts=[(0, .69), (.46, .69), (.54, .77), (.565, .98), (.535, 1.085), (0, 1.10)]),
    fog=dict(view='front', mat='Frit', cut=.02, smooth=False, pts=[(.60, .58), (.86, .59), (.90, .72), (.66, .74)]),
    fogl=dict(view='front', mat='Lens', smooth=False, pts=rect(.68, .64, .82, .66)),
    low=dict(view='front', mat='Trim', smooth=False, pts=[(0, .44), (.76, .44), (.88, .58), (0, .60)]),
    skid=dict(view='front', mat='Chrome', smooth=False, pts=[(0, .475), (.48, .475), (.50, .515), (0, .515)]),
    tl=dict(view='rear', mat='LensRed', smooth=False, pts=[(.82, .86), (.915, .86), (.915, 1.22), (.84, 1.22)]),
    tlled=dict(view='rear', mat='LedR', smooth=False, pts=[(.86, .90), (.875, .90), (.875, 1.18), (.86, 1.18)]),
    rplate=dict(view='rear', mat='Body', cut=.01, pts=rect(0, .84, .275, 1.02), smooth=False),
    step=dict(view='rear', mat='Chrome', xlim=.1, nmin=-1.1, smooth=False, pts=rect(0, .52, .90, .66)),
    dlo=dict(view='side', mat='Glass', smooth=False, pts=_shift([(1.77, 1.26), (2.27, 1.66), (2.45, 1.745), (3.30, 1.745), (3.34, 1.70), (3.34, 1.26)], Z6)),
    bpil=dict(view='side', mat='Frit', smooth=False, pts=_shift([(2.62, 1.2), (2.74, 1.2), (2.74, 1.82), (2.62, 1.82)], Z6)),
    bar=dict(view='side', mat='Frit', smooth=False, nmin=-1, pts=rect(3.52, 1.27, 3.64, 1.72)),
    step2=dict(view='side', mat='Trim', smooth=False, nmin=-1, pts=rect(1.68, .46, 3.42, .51)),
)
DL['gaps'] = [
    dict(view='side', pts=[(1.70, 1.32), (1.64, .94), (1.62, .50)]), dict(view='side', pts=[(2.68, 1.33), (2.69, .50)]),
    dict(view='side', pts=[(3.36, 1.34), (3.36, .50)]), dict(view='side', pts=[(1.62, .505), (3.36, .505)]),
    dict(view='side', pts=[(2.38, 1.19), (2.52, 1.19), (2.52, 1.215), (2.38, 1.215), (2.38, 1.19)]), dict(view='side', pts=[(3.12, 1.205), (3.26, 1.205), (3.26, 1.23), (3.12, 1.23), (3.12, 1.205)]),
    dict(view='top', pts=[(.20, 0), (.22, .45), (.28, .75), (.55, .84), (1.0, .855), (1.52, .83)]),
    dict(view='rear', pts=[(0, .70), (.80, .70), (.80, 1.25)]),
]
DL['plates'] = dict(front=(0.0, .555, .52, .11), rear=(.0, .93, .52, .11))

# PAHALWAN: bigger headlamps (narrower grille between them)
P['masks'].update(
    hl=dict(view='front', mat='Smoke', smooth=False, pts=[(.595, .895), (.935, .895), (.968, .935), (.968, 1.078), (.61, 1.082)]),
    hlp1=dict(view='front', mat='Chrome', pts=circ(.70, .985, .048, 14)), hlp2=dict(view='front', mat='Chrome', pts=circ(.835, .985, .048, 14)),
    drl=dict(view='front', mat='Lens', smooth=False, pts=[(.615, .91), (.95, .91), (.95, .922), (.615, .922)]),
    drl2=dict(view='front', mat='Lens', smooth=False, pts=[(.935, .93), (.95, .93), (.95, 1.065), (.935, 1.065)]),
    grille=dict(view='front', mat='Trim', barmat='Chrome', ring=(.022, 'Chrome'), cut=.045, bars='slats', bp=dict(pitch=.085, t=.03, v0=.02), smooth=False,
                pts=[(0, .70), (.535, .70), (.565, .73), (.565, 1.04), (.535, 1.065), (0, 1.07)]),
)

# BULBUL: shorter roof, wider track, sportier stance
_upd(BL, H=1.445, wr=.31, rimR=.199, track=1.55,
     bot=[(0, .26), (.2, .19), (.45, .15), (3.3, .16), (3.6, .24), (3.86, .32)],
     roof=[(1.08, .86), (1.20, .955), (1.45, 1.115), (1.75, 1.31), (2.0, 1.415), (2.3, 1.445), (2.9, 1.438), (3.3, 1.41), (3.52, 1.355), (3.70, 1.21), (3.80, 1.06), (3.87, .98)])
BL['masks'].update(
    dlo=dict(view='side', mat='Glass', smooth=False, pts=[(1.28, .955), (1.98, 1.375), (2.12, 1.415), (3.2, 1.415), (3.42, 1.355), (3.64, 1.07), (3.64, 1.0), (1.28, .945)]),
    apil=dict(view='side', mat='Frit', smooth=False, nmin=.2, pts=[(1.16, .93), (1.30, .95), (2.08, 1.43), (1.95, 1.48)]),
    bpil=dict(view='side', mat='Frit', smooth=False, pts=[(2.15, .97), (2.26, .97), (2.25, 1.46), (2.14, 1.46)]),
    cpil=dict(view='side', mat='Frit', smooth=False, pts=[(2.96, 1.0), (3.22, 1.0), (3.22, 1.43), (2.96, 1.43)]),
)

# ---------------- POLICE: Shaheen body in police colours ----------------
PO = copy.deepcopy(S); PO['paint'] = 'police'; PO['police'] = True
SPECS['police'] = PO
