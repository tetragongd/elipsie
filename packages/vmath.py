import random

def add_cmd(interp, stmt):
    inner = stmt[len("vmath.add("):-1]
    a_s, b_s = [x.strip() for x in inner.split(",", 1)]
    res = int(interp.val(a_s)) + int(interp.val(b_s))
    interp.vars["output"] = res
    print(res)

def sub_cmd(interp, stmt):
    inner = stmt[len("vmath.sub("):-1]
    a_s, b_s = [x.strip() for x in inner.split(",", 1)]
    res = int(interp.val(a_s)) - int(interp.val(b_s))
    interp.vars["output"] = res
    print(res)

def mul_cmd(interp, stmt):
    inner = stmt[len("vmath.mul("):-1]
    a_s, b_s = [x.strip() for x in inner.split(",", 1)]
    res = int(interp.val(a_s)) * int(interp.val(b_s))
    interp.vars["output"] = res
    print(res)

def div_cmd(interp, stmt):
    inner = stmt[len("vmath.div("):-1]
    a_s, b_s = [x.strip() for x in inner.split(",", 1)]
    a = float(interp.val(a_s))
    b = float(interp.val(b_s))
    if b == 0:
        res = "ERR:DIV0"
    else:
        val = a / b
        res = int(val) if val.is_integer() else round(val, 6)
    interp.vars["output"] = res
    print(res)

def rand_cmd(interp, stmt):
    inner = stmt[len("vmath.rand("):-1]
    lo_s, hi_s = [x.strip() for x in inner.split(",", 1)]
    res = random.randint(int(interp.val(lo_s)), int(interp.val(hi_s)))
    interp.vars["output"] = res
    print(res)

def register(interp):
    interp.extensions["vmath.add("] = add_cmd
    interp.extensions["vmath.sub("] = sub_cmd
    interp.extensions["vmath.mul("] = mul_cmd
    interp.extensions["vmath.div("] = div_cmd
    interp.extensions["vmath.rand("] = rand_cmd
