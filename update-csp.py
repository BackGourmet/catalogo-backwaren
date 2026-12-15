#!/usr/bin/env python3
"""Recalcula la política de seguridad (CSP) de index.html: solo se ejecutan los scripts en línea cuyo hash figura en ella.
Hay que ejecutarlo SIEMPRE después de cambiar cualquier <script> de index.html:  python3 update-csp.py
Con --check no cambia nada: sale con error si los hashes no coinciden (lo usa la comprobación automática de GitHub).
Si se olvida, el navegador bloquea el script modificado y la página se queda sin funcionar (mejor eso que ejecutar código inyectado)."""
import base64, hashlib, re, sys
P = "index.html"
s = open(P, encoding="utf-8").read()
scripts = re.findall(r"<script>(.*?)</script>", s, re.S)
hashes = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(x.encode("utf-8")).digest()).decode() + "'" for x in scripts)
SB = "https://bjtwtltxqodgickepcen.supabase.co"
csp = ("default-src 'none'; script-src " + hashes + "; style-src 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src https://fonts.gstatic.com data:; img-src 'self' data: blob: https://backwarengourmet.com " + SB + "; "
       "connect-src " + SB + "; object-src 'none'; base-uri 'none'; form-action 'none'")
new, n = re.subn(r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*(">)', lambda m: m.group(1) + csp + m.group(2), s)
if n != 1:
    sys.exit("No encuentro la etiqueta CSP de index.html")
if "--check" in sys.argv:
    if new != s:
        sys.exit("ERROR: los hashes de la CSP no coinciden con los scripts de index.html. Ejecuta: python3 update-csp.py")
    print(f"CSP correcta: {len(scripts)} scripts en línea con hash")
else:
    open(P, "w", encoding="utf-8").write(new)
    print(f"CSP actualizada: {len(scripts)} scripts en línea con hash")
