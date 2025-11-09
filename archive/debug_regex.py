"""
Archived debug helper: regex tester for sample statements.
Moved out of project root to keep repo tidy.
"""
import re
s = open('samples/chase.txt','r').read()
patterns = [
    r"Statement Period[:\s]+([A-Za-z0-9 ,./\-]+)",
    r"Statement Period[:\s]+(.+)",
]
for p in patterns:
    m = re.search(p, s, re.IGNORECASE|re.DOTALL)
    print('PATTERN:', p)
    print('MATCH:', bool(m))
    if m:
        print('GROUP1:', repr(m.group(1)))
    print('---')

# show the exact substring location
idx = s.lower().find('statement period')
print('LINE AROUND:', s[max(0, idx-30): idx+60])
print('FULL TEXT:', repr(s))
