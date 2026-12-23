import sys,json,csv
from pathlib import Path
roles="observer director writer growth critic analyst".split()
def need(ok,msg):
    if not ok: raise ValueError(msg)

post="continuity prompt voice sync editor sound captions qc".split()

def team(folder):
    result=check(folder)
    def read(k):
        return json.loads((Path(folder)/(k+".json")).read_text("utf-8-sig"))
    for role in post:
        item=read(role)
        require((item["project"],item["version"],item["role"],item["status"])==(read("brief")["id"],1,role,"ready"),role+" unresolved")
        require(isinstance(item["data"],dict) and item["data"],role+" empty")
    require(item["data"]["verdict"]=="pass","QC blocked")
    return result+" | post structure OK"

def check(folder):
    def read(k):
        return json.loads((Path(folder)/(k+".json")).read_text("utf-8-sig"))
    b=read("brief")
    d={}
    for k in roles:
        r=read(k)
        need((r["project"],r["version"],r["role"])==(b["id"],1,k),k)
        need(r["status"]=="ready" or k=="analyst" and r["status"]=="awaiting_data",k+" unresolved")
        d[k]=r["data"]
        need(isinstance(d[k],dict) and d[k],k+" empty")
    h=d["writer"]["hooks"]
    need(set(h)==set("ABCDE") and len({s.strip() for s in h.values() if s.strip()})==5,"hooks")
    t=2
    for a,z,action,line in d["writer"]["body"]:
        need(a==t and z>a and action.strip(),"timeline gap or overlap")
        t=z
    need(t==b["duration"] and t>2,"duration")
    need(d["critic"]["verdict"]=="pass","revision needed")
    return "Structure OK | analytics "+r["status"]

def report(path):
    groups=set()
    rates={}
    with open(path,encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            g=tuple(r[x].strip() for x in "source platform account window test".split())
            need(all(g) and g[0] in ("demo","measured"),"metadata")
            groups.add(g)
            k=r["variant"]
            need(k in set("ABCDE") and k not in rates,"variant")
            n,s,c,v=[int(r[x]) for x in "views shares complete follows".split()]
            need(n>0 and min(s,c,v)>=0 and c<=n,"counts")
            rates[k]=[n,1000*s/n,1000*c/n,1000*v/n]
    need(len(groups)==1,"mixed or empty cohorts")
    lines=[str(groups.pop()),"variant views shares/1k complete/1k follows/1k"]
    for k,(n,*values) in sorted(rates.items()):
        lines.append(f"{k} {n} "+" ".join(f"{x:.2f}" for x in values))
    top=max(x[1] for x in rates.values())
    lead=[k for k,x in rates.items() if x[1]==top]
    lines.append("Descriptive lead only "+lead[0] if len(lead)==1 and len(rates)==5 else "Inconclusive")
    return "\n".join(lines)

if __name__=="__main__":
    try:
        cmd,path=sys.argv[1:]
        print({"team":team,"check":check,"report":report}[cmd](path))
    except (KeyError,ValueError,TypeError,OSError,AttributeError) as e:
        sys.exit(f"Invalid input {e} | studio.py check FOLDER / report CSV")
