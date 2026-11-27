# À éviter : noms sans sens, trois niveaux d'imbrication, nombres magiques
def calc(o, t):
    if o is not None:
        if len(o["items"]) > 0:
            s = 0
            for i in o["items"]:
                s = s + i["price"] * i["qty"]
            if t == "gold":
                s = s - s * 0.2
            elif t == "silver":
                s = s - s * 0.1
            if s < 50:
                s = s + 4.9
            s = s * 1.2
            return round(s, 2)
        else:
            return 0
    else:
        raise Exception("error")
