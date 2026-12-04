import random
from dimcheck import *
E = {"F":UNITS["N"],"m":UNITS["kg"],"a":UNITS["m/s2"],"v":UNITS["m/s"],"h":UNITS["m"],"g":UNITS["m/s2"],"E":UNITS["J"],"t":UNITS["s"],"x":UNITS["m"]}
assert check("F","m*a",E)
assert check("E","m*v^2",E) and check("E","m*g*h",E)
assert not check("E","m*v",E)
assert check("v","a*t",E) and check("x","v*t+a*t^2",E) and check("x","v*t",E)
try: parse("v*t+a*t",E); assert False
except ValueError: pass
try: parse("F+m",E); assert False
except ValueError: pass
try: parse("q*2",E); assert False
except ValueError: pass
random.seed(1)
for _ in range(300):
    n=random.randint(1,4); e=dict(zip("abc",[tuple(random.randint(-2,2) for _ in range(3)) for _ in range(3)]))
    assert parse("a^%d"%n,e)==tuple(n*x for x in e["a"]) and parse("a*b/b",e)==e["a"]
print("dimcheck tests passed")
