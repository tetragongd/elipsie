import random

def add_cmd(interp, stmt):
    inner = stmt[len("mathx.add("):-1]
    a_s, b_s = [x.strip() for x in inner.split(",", 1)]
    res = int(interp.val(a_s)) + int(interp.val(b_s))
    interp.vars["output"] = res
    print(res)

def sub_cmd(interp, stmt):
    inner = stmt[len("mathx.sub("):-1]
    a_s, b_s = [x.strip() for x in inner.split(",", 1)]
    res = int(interp.val(a_s)) - int(interp.val(b_s))
    interp.vars["output"] = res
    print(res)

def mul_cmd(interp, stmt):
    inner = stmt[len("mathx.mul("):-1]
    a_s, b_s = [x.strip() for x in inner.split(",", 1)]
    res = int(interp.val(a_s)) * int(interp.val(b_s))
    interp.vars["output"] = res
    print(res)

def rand_cmd(interp, stmt):
    inner = stmt[len("mathx.rand("):-1]
    lo_s, hi_s = [x.strip() for x in inner.split(",", 1)]
    res = random.randint(int(interp.val(lo_s)), int(interp.val(hi_s)))
    interp.vars["output"] = res
    print(res)

def register(interp):
    interp.extensions["mathx.add("] = add_cmd
    interp.extensions["mathx.sub("] = sub_cmd
    interp.extensions["mathx.mul("] = mul_cmd
    interp.extensions["mathx.rand("] = rand_cmd
