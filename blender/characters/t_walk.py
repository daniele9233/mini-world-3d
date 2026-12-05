from clips_walk import *; from preview_tools import *
P=load_fit(WALK,'walk_fit.json'); P['sw']={k:[tuple(q) for q in v] for k,v in P['sw'].items()}
c=make(P)
print('gap',c['gap'])
quick(c,'t_walk.png',n=10,views=('front','left','q','back'),tw=150,th=240,speed=1.45)
