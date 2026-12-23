cd /home/claude/trench; python3 cx/build.py && python3 -c "
import re
h=open('cross.html').read(); open('/tmp/c.mjs','w').write(re.search(r'<script type=\"module\">\n(.*)</script>',h,re.S).group(1))" && node --check /tmp/c.mjs 2>&1 | head -8 | cut -c1-300
