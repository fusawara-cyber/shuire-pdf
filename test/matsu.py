"""条件が成り立つまで待つ（CSPで eval を止めているので、wait_for_function は使えない）"""
import time
def matsu(q,e,timeout=30000,polling=100,**k):
    t=time.time()+timeout/1000
    while not q.evaluate(e):
        if time.time()>t:raise TimeoutError(e)
        q.wait_for_timeout(polling)
