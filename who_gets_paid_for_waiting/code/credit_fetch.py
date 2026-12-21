#!/usr/bin/env python3
"""Turn a saved HTML page into plain text. Usage: python3 -I credit_fetch.py in.html out.txt"""
import re, html, sys
t = open(sys.argv[1], errors='ignore').read()
t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
t = re.sub(r'<[^>]+>', ' ', t)
t = html.unescape(t)
t = re.sub(r'[ \t\r\xa0]+', ' ', t)
t = re.sub(r'\n\s*\n+', '\n', t)
open(sys.argv[2], 'w').write(t)
