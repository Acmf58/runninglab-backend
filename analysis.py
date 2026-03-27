import numpy as np

def interp(x1,x2,y1,y2,target):
    return x1 + (target-y1)*(x2-x1)/(y2-y1)

def analyze(data):
    speeds = [60/x["pace"] for x in data]
    lact = [x["lactate"] for x in data]

    LT1, LT2 = None, None

    for i in range(len(data)-1):
        if lact[i] <= 2 <= lact[i+1]:
            LT1 = interp(speeds[i], speeds[i+1], lact[i], lact[i+1], 2)
        if lact[i] <= 4 <= lact[i+1]:
            LT2 = interp(speeds[i], speeds[i+1], lact[i], lact[i+1], 4)

    start = (speeds[0], lact[0])
    end = (speeds[-1], lact[-1])

    def dist(p):
        return abs((end[1]-start[1])*p[0] - (end[0]-start[0])*p[1] +
                   end[0]*start[1] - end[1]*start[0]) / np.sqrt((end[1]-start[1])**2 + (end[0]-start[0])**2)

    dmax = speeds[np.argmax([dist((s,l)) for s,l in zip(speeds,lact)])]

    return LT1, LT2, dmax

def zones(lt1, lt2):
    return {
        "Z1": f"< {lt1}",
        "Z2": f"{lt1} - {lt2}",
        "Z3": f"> {lt2}"
    }
