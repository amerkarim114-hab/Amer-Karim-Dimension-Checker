"""Amer Karim Dimension Checker: checks a physics formula by SI base dimensions."""
import re, sys
DIM = ["M","L","T"]
UNITS = {"m":(0,1,0),"kg":(1,0,0),"s":(0,0,1),"N":(1,1,-2),"J":(1,2,-2),"W":(1,2,-3),"Pa":(1,-1,-2),
         "m/s":(0,1,-1),"m/s2":(0,1,-2),"Hz":(0,0,-1),"1":(0,0,0)}
def parse(expr, env):
    toks = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+\.?\d*|[()*/^+-]", expr)
    pos = [0]
    def peek(): return toks[pos[0]] if pos[0] < len(toks) else None
    def eat(): pos[0] += 1; return toks[pos[0]-1]
    def atom():
        t = eat()
        if t == "(":
            v = add(); 
            if eat() != ")": raise ValueError("missing )")
            return v
        if re.match(r"\d", t): return (0,0,0)
        if t not in env: raise ValueError("unknown symbol " + t)
        return env[t]
    def power():
        b = atom()
        if peek() == "^":
            eat(); n = int(eat()); return tuple(n*x for x in b)
        return b
    def mul():
        v = power()
        while peek() in ("*","/"):
            op = eat(); w = power()
            v = tuple(a+b if op=="*" else a-b for a,b in zip(v,w))
        return v
    def add():
        v = mul()
        while peek() in ("+","-"):
            eat(); w = mul()
            if v != w: raise ValueError("cannot add %s and %s" % (v, w))
        return v
    r = add()
    if pos[0] != len(toks): raise ValueError("junk at end")
    return r
def check(lhs, rhs, env):
    return parse(lhs, env) == parse(rhs, env)
if __name__ == "__main__":
    env = {k: UNITS[v] for k, v in (a.split("=") for a in sys.argv[3:])}
    print("OK" if check(sys.argv[1], sys.argv[2], env) else "MISMATCH")
