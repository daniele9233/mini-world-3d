from t_seat4 import *
for chest, inl, inr in ((16, -.03, -.05), (16, -.04, -.06), (20, -.035, -.06)):
    import clips_sit as S
    o = []
    for inward in (inl, inr):
        o.append(var(chest, .78, inward, -.2, .4)[0])
    print(chest, inl, inr, o)
