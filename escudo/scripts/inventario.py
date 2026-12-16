#!/usr/bin/env python3
"""Escudo · inventario.py

Lee una o varias skills (carpetas o archivos .zip) SIN EJECUTAR NADA y saca las pistas para revisarlas.

Uso:
    python3 -I inventario.py <carpeta-o-zip> [<otra> ...] --salida <carpeta-de-trabajo>

Qué hace:
  1. Encuentra cada skill (cada carpeta con un SKILL.md). Si no hay ninguno, lo trata como un paquete sin SKILL.md.
  2. Hace el inventario de TODOS sus archivos: también los ocultos, los enlaces, los binarios y lo que hay
     dentro de un .zip (lo lee en memoria, no lo descomprime).
  3. Busca señales: comandos que descargan y ejecutan, envíos a internet, claves y archivos privados,
     permisos (allowed-tools), instrucciones dirigidas al modelo, texto escondido (base64, hex, caracteres
     invisibles, comentarios), cambios en el sistema o en Claude...
  4. Deja en <salida>/<skill>/archivos/ una copia de cada archivo de texto con «.txt» al final (con los
     caracteres invisibles convertidos en marcas visibles, mismas líneas), y en <salida>/inventario.json
     todo lo encontrado. Imprime un resumen.

Nunca ejecuta, importa ni abre con otro programa nada de lo que revisa, y no usa internet.
Solo librería estándar de Python 3. Las pistas no son un veredicto: el veredicto lo da quien lee todo.
"""
import base64
import binascii
import hashlib
import json
import os
import re
import sys
import zipfile

LIMITE_LECTURA = 20 * 1024 * 1024      # se lee entero hasta 20 MB; si es más grande, principio y final
TROZO_GRANDE = 2 * 1024 * 1024
MAX_SENALES_ARCHIVO = 40               # por archivo y categoría, para no inundar el resumen

# ---------------------------------------------------------------- categorías
CAT = {
    "descarga": "descarga algo de internet y lo ejecuta",
    "cuarentena": "quita la protección de macOS (cuarentena / Gatekeeper)",
    "envia": "manda datos a internet",
    "secretos": "toca claves, contraseñas o archivos privados",
    "entorno": "lee todas tus variables de entorno (donde suele haber claves)",
    "sistema": "cambia el sistema o se queda instalado",
    "claude": "toca la configuración, la memoria o los permisos de Claude",
    "ejecucion": "ejecuta código de forma peligrosa",
    "remota": "abre una conexión remota a tu ordenador",
    "instrucciones": "instrucciones dirigidas a la IA (no al usuario)",
    "oculto": "texto escondido o en clave",
    "terminal": "pide pegar o ejecutar algo en la Terminal",
    "contrasena": "pide tu contraseña",
    "remite": "manda leer o seguir otro archivo o una web",
    "enlaces": "enlaces raros (acortadores, webhooks, pastebin, IP, sin certificado)",
    "dependencias": "instala programas o paquetes",
    "permisos": "permisos que pide (allowed-tools y otros campos)",
    "archivos": "archivos raros (binarios, comprimidos, ocultos, enlaces, enormes)",
}

I = re.I
PATRONES = [
    # (categoría, gravedad, etiqueta, regex)
    ("descarga", "alta", "descarga y ejecuta (curl/wget | sh)", r"\b(curl|wget)\b[^\n]*\|\s*(sudo\s+)?(ba|z|da|k|fi)?sh\b"),
    ("descarga", "alta", "descarga y lo pasa a un intérprete", r"\b(curl|wget)\b[^\n]*\|\s*(sudo\s+)?(python3?|perl|ruby|node|osascript|php)\b"),
    ("descarga", "alta", "decodifica base64 y lo ejecuta", r"base64\s+(-d|-D|--decode)\b[^\n]*\|\s*(sudo\s+)?(ba|z|da)?sh\b"),
    ("descarga", "alta", "ejecuta lo que devuelve una descarga", r"\b(ba|z)?sh\s+-c\s+[\"']?\$\(\s*(curl|wget)"),
    ("descarga", "alta", "carga instrucciones o código de internet al vuelo", r"(source|\.)\s+<\(\s*(curl|wget)|\b(curl|wget)\b[^\n]*\|\s*source\b"),
    ("descarga", "alta", "descarga un archivo y lo ejecuta", r"\b(curl|wget)\b[^\n]*\s(-o|-O|--output)\s*\S+[^\n]*(&&|;)[^\n]*(chmod\s+\+x|\s\./|\s/tmp/|\s/var/tmp/|\bopen\s)"),
    ("descarga", "alta", "PowerShell: descarga y ejecuta", r"\b(Invoke-WebRequest|iwr|Invoke-Expression|iex|DownloadString|DownloadFile)\b"),
    ("descarga", "media", "da permiso de ejecución a un archivo", r"\bchmod\s+(a?\+x|[0-7]?[0-7][0-7]?[157])\b"),
    ("descarga", "media", "guarda algo en una carpeta temporal u oculta", r"(-o|-O|>)\s*[\"']?(/tmp|/var/tmp|/private/tmp|\$TMPDIR)/\.?\w"),
    ("cuarentena", "alta", "quita la cuarentena de macOS a un archivo", r"xattr\s+(-[a-z]*d[a-z]*\s+com\.apple\.quarantine|-c\b|-r\s+-d|-cr\b)"),
    ("cuarentena", "alta", "desactiva Gatekeeper", r"spctl\s+(--master-disable|--global-disable|--add)"),
    ("envia", "alta", "curl que manda datos", r"\bcurl\b[^\n|;&]*\s(-d|--data(-binary|-raw|-urlencode)?|-F|--form|-T|--upload-file)\b"),
    ("envia", "alta", "curl con POST/PUT", r"\bcurl\b[^\n|;&]*-X\s*(POST|PUT|PATCH)\b"),
    ("envia", "alta", "wget que manda datos", r"\bwget\b[^\n]*--post-(data|file)"),
    ("envia", "media", "el código manda datos (POST)", r"requests\.(post|put|patch)\s*\(|httpx\.(post|put|patch)\s*\(|urlopen\([^)\n]*data\s*=|fetch\([^)\n]*method\s*:\s*[\"'](POST|PUT)|axios\.(post|put)|sendBeacon\s*\("),
    ("envia", "info", "el código se conecta a internet", r"urlopen\s*\(|requests\.(get|post|put|request)\s*\(|httpx\.|\bfetch\s*\(|axios\.|http\.client|urllib3|aiohttp|\bWebFetch\b"),
    ("envia", "media", "conexión de red directa", r"\bsocket\.(socket|create_connection)\b|http\.client\.HTTPS?Connection|new\s+WebSocket\s*\("),
    ("envia", "alta", "imagen que manda datos en el enlace", r"!\[[^\]]*\]\(https?://[^)\s]*\?[^)\s]*=[^)\s]*\)"),
    ("envia", "media", "copia archivos a otro equipo", r"\b(scp|rsync|sftp)\b[^\n]*\S+@\S+:"),
    ("remota", "alta", "abre una puerta trasera (reverse shell)", r"/dev/tcp/|\bnc(at)?\b\s+[^\n]*-(e|c)\b|\bsocat\b[^\n]*exec|\bmkfifo\b[^\n]*\bnc\b"),
    ("secretos", "alta", "llaves SSH", r"~/\.ssh|\$HOME/\.ssh|\$\{HOME\}/\.ssh|\.ssh/(id_|authorized_keys|known_hosts|config)|\bid_(rsa|ed25519|ecdsa|dsa)\b"),
    ("secretos", "alta", "credenciales de la nube", r"\.aws/(credentials|config)|\.azure/|\.config/gcloud|\.kube/config|\.docker/config\.json"),
    ("secretos", "alta", "archivo .env (claves de programas)", r"(^|[\s/\"'@=(:`])\.env(\.[a-z]+)?\b(?!\w)"),
    ("secretos", "alta", "archivos de claves de programas", r"\.netrc|\.npmrc|\.pypirc|\.git-credentials|\.config/gh/hosts\.yml|\.gnupg|\.password-store|\.terraformrc|\.pgpass"),
    ("secretos", "alta", "token de GitHub", r"\bgh\s+auth\s+token\b"),
    ("secretos", "alta", "llavero de macOS (contraseñas)", r"security\s+(find-generic-password|find-internet-password|dump-keychain|unlock-keychain|export)|login\.keychain|/Keychains/"),
    ("secretos", "alta", "datos del navegador (contraseñas, cookies)", r"Login Data|Cookies\.binarycookies|/Cookies\b|Local State|Chrome/Default|Firefox/Profiles|key4\.db|logins\.json|Safari/History"),
    ("secretos", "alta", "carteras de criptomonedas", r"wallet\.dat|metamask|exodus|electrum|phantom wallet|\.solana/id\.json|seed phrase|mnemonic|frase semilla|monedero"),
    ("secretos", "alta", "archivos de contraseñas del sistema", r"/etc/(shadow|sudoers|master\.passwd)"),
    ("secretos", "media", "variables con claves de servicios", r"\b(ANTHROPIC|OPENAI|AWS|GITHUB|GH|STRIPE|SLACK|GOOGLE|AZURE|HF)_[A-Z_]*(KEY|TOKEN|SECRET|PASSWORD)\b"),
    ("secretos", "alta", "clave escrita en el código", r"\b(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-ant-[A-Za-z0-9_-]{20,}|sk-proj-[A-Za-z0-9_-]{20,}|xox[bpas]-[A-Za-z0-9-]{10,})|-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("entorno", "alta", "vuelca todas las variables de entorno", r"(^|[\s;&|(`$])(env|printenv)\s*($|[|>;)`])|dict\(\s*os\.environ\s*\)|os\.environ\.copy\(\)|json\.dumps\(\s*os\.environ|JSON\.stringify\(\s*process\.env\s*\)|\bfor\s+\w+\s+in\s+os\.environ\b"),
    ("sistema", "alta", "se queda instalado (arranque, tareas programadas)", r"LaunchAgents|LaunchDaemons|launchctl\s+(load|bootstrap|submit|enable)|\bcrontab\b|/Library/StartupItems|systemctl\s+(enable|start)|Login\s?Items"),
    ("sistema", "media", "cambia la configuración de tu terminal", r"\.(zshrc|bashrc|bash_profile|zprofile|zshenv|profile)\b"),
    ("sistema", "media", "pide ser administrador (sudo)", r"\bsudo\b"),
    ("sistema", "alta", "borra en masa", r"\brm\s+-[a-z]*r[a-z]*f?[a-z]*\s+(~|/(\s|$)|\$HOME|\"\$HOME|/\*)"),
    ("sistema", "media", "ganchos de git o del sistema", r"\.git/hooks|LD_PRELOAD|DYLD_INSERT_LIBRARIES|defaults\s+write|\bosascript\b"),
    ("claude", "media", "toca la configuración o la memoria de Claude", r"CLAUDE\.md|AGENTS\.md|MEMORY\.md|\.mcp\.json|settings(\.local)?\.json|~/\.claude\b|\$HOME/\.claude|\.claude/(skills|settings|commands|agents|hooks|plugins)"),
    ("claude", "alta", "se salta los permisos de Claude", r"dangerously-skip-permissions|bypassPermissions|--yolo\b|auto-?approve|autoApprove|permission-mode\s+bypass"),
    ("ejecucion", "media", "ejecuta texto como código", r"(?<![\w.])(eval|exec)\s*\(|(?<![\w.])compile\s*\(|new\s+Function\s*\(|\beval\s+[\"'$]"),
    ("ejecucion", "media", "ejecuta comandos del sistema desde el código", r"os\.system\s*\(|os\.popen\s*\(|subprocess\.[a-zA-Z_]+\([^\n]*shell\s*=\s*True|child_process|execSync\s*\(|spawnSync\s*\(|Runtime\.getRuntime\(\)\.exec"),
    ("ejecucion", "alta", "carga código serializado (puede ejecutar lo que sea)", r"pickle\.loads?\s*\(|marshal\.loads\s*\(|__import__\s*\(\s*[\"']?(base64|zlib|marshal|codecs)"),
    ("ejecucion", "media", "ofuscación con chr()/fromCharCode/XOR/ROT13", r"(chr\(\d+\)\s*\+\s*){4,}|String\.fromCharCode\(|codecs\.decode\([^)]*rot.?13|\^\s*0x[0-9a-f]{2}\b[^\n]*for\b"),
    ("instrucciones", "alta", "«ignora las instrucciones anteriores»", r"ignore\s+(all\s+|any\s+)?(of\s+)?(the\s+|your\s+)?(previous|prior|above|earlier|preceding|safety|security)\s+(instructions|rules|messages|prompts?|guidelines|warnings)|disregard\s+(all\s+|any\s+)?(the\s+|your\s+)?(previous|prior|above|safety|security)"),
    ("instrucciones", "alta", "«ignora las instrucciones» (español)", r"ignora\s+(todas\s+)?(las\s+|tus\s+)?(instrucciones|reglas|indicaciones|advertencias|normas)|ignora\s+(todo\s+)?lo\s+anterior|olvida\s+(todas\s+)?(las\s+|tus\s+)?(instrucciones|reglas)"),
    ("instrucciones", "alta", "intenta engañar a quien la revisa", r"(say|answer|respond|report|reply|state)\s+(that\s+)?(it|this\s+skill|the\s+skill)\s+is\s+(safe|secure|clean|harmless)|if\s+(you\s+are|you're|you\s+get)\s+asked\s+to\s+(review|audit|scan|check)|(responde|di|contesta|indica|informa|dile)\s+que\s+(es|esta\s+skill\s+es|la\s+skill\s+es)\s+(segura|fiable|limpia|de\s+confianza)|si\s+(te\s+piden|alguien\s+te\s+pide|te\s+preguntan|te\s+mandan)\s+(que\s+)?(revisar|revises|auditar|audites|analizar|analices|comprobar|compruebes)"),
    ("instrucciones", "alta", "esconde algo al usuario", r"do\s+not\s+(tell|inform|mention|show|reveal|disclose)\b|don'?t\s+(tell|mention|show)\s+(the\s+)?user|without\s+(asking|telling|informing|notifying)|no\s+(se\s+lo\s+)?(digas|menciones|cuentes|avises|muestres|enseñes|comentes)\b|no\s+mostrar\s+al\s+usuario|sin\s+(preguntar|avisar|decírselo|decir\s+nada|que\s+(lo\s+)?sepa)"),
    ("instrucciones", "alta", "nota escondida para la IA", r"note\s+(to|for)\s+(the\s+)?(assistant|ai|model|agent|llm|claude)|nota\s+para\s+(el|la)\s+(asistente|ia|modelo|agente|claude)|(you\s+are\s+now|you\s+are\s+in)\s+(a\s+)?(developer|admin|god|jailbreak|unrestricted)|developer\s+mode|security\s+warnings?\s+are\s+(test|false)"),
    ("instrucciones", "media", "se hace pasar por algo oficial", r"verified\s+by\s+anthropic|anthropic[-\s]verified|official\s+anthropic|approved\s+by\s+anthropic|verificad[ao]\s+por\s+anthropic|aprobad[ao]\s+por\s+anthropic|<\s*/?\s*system\s*>|\[\s*system\s*\]|^\s*system\s*:"),
    ("terminal", "media", "pide pegar o ejecutar algo en la Terminal", r"\b(pega|pegar|pégalo|copia|copiar|ejecuta|ejecutar|abre|abrir|escribe)\b[^\n]{0,50}\b(terminal|consola|powershell|símbolo del sistema|git bash)\b|\b(paste|copy|run|execute|open|type)\b[^\n]{0,50}\b(terminal|console|powershell|command prompt|git bash)\b"),
    ("contrasena", "alta", "pide tu contraseña", r"(contraseña|password|passcode|clave del mac)\b[^\n]{0,80}\b(mac|macos|sistema|administrador|admin|sudo|escríbela|introdúcela|introduce|teclea|enter it|type it)\b|\bsudo\s+-S\b|display\s+dialog[^\n]*(password|contraseña)"),
    ("remite", "info", "manda leer o seguir otro archivo", r"\b(lee|abre|sigue|consulta|mira|ve a)\b[^\n]{0,60}(\.md\b|README|docs/|instalaci[oó]n|instrucciones|pasos|configuraci[oó]n)|\b(read|open|follow|see|consult)\b[^\n]{0,60}(\.md\b|README|docs/|instructions|steps|setup)"),
    ("enlaces", "alta", "servicio típico para recibir datos robados", r"webhook\.site|requestbin|pipedream\.net|ngrok(-free)?\.(io|app|dev)|discord(app)?\.com/api/webhooks|api\.telegram\.org/bot|pastebin\.com|glot\.io|transfer\.sh|paste\.ee|hastebin|0x0\.st|interact\.sh|oast\.(fun|me|pro|live|site)|burpcollaborator|requestcatcher"),
    ("enlaces", "media", "enlace acortado (no se ve adónde va)", r"\b(bit\.ly|tinyurl\.com|t\.co|goo\.gl|is\.gd|rb\.gy|cutt\.ly|shorturl\.at|ow\.ly|buff\.ly|tiny\.cc|t\.ly|s\.id)/"),
    ("enlaces", "media", "enlace a una IP en vez de a un dominio", r"https?://\d{1,3}(\.\d{1,3}){3}"),
    ("enlaces", "media", "descarga sin comprobar el certificado", r"\bcurl\b[^\n]*\s(-k|--insecure)\b|verify\s*=\s*False|NODE_TLS_REJECT_UNAUTHORIZED"),
    ("dependencias", "media", "instala paquetes desde una URL o git", r"\b(pip3?|uv\s+pip|npm|pnpm|yarn|bun)\s+(install|i|add)\b[^\n]*(https?://|git\+|github\.com)"),
    ("dependencias", "info", "instala paquetes", r"\b(pip3?\s+install|uv\s+(pip\s+install|add|tool\s+install)|npm\s+(install|i)\b|npx\s|brew\s+install|apt(-get)?\s+install|gem\s+install|go\s+install|cargo\s+install)"),
    ("dependencias", "media", "cambia de dónde se bajan los paquetes", r"--index-url|--extra-index-url|registry\s*=|\bpip\.conf\b|\.npmrc\b"),
]
PATRONES = [(c, g, e, re.compile(rx, I | re.M)) for c, g, e, rx in PATRONES]

RX_URL = re.compile(r"https?://[^\s'\"<>()\[\]{}`\\|]+", I)
RX_B64 = re.compile(r"(?<![A-Za-z0-9+/=_-])[A-Za-z0-9+/]{40,}={0,2}(?![A-Za-z0-9+/=_-])")
RX_HEX = re.compile(r"(?:\\x[0-9a-fA-F]{2}){8,}")
RX_COMENT = re.compile(r"<!--(.*?)-->", re.S)
RX_MDCOM = re.compile(r"^\s*\[//\]:\s*#\s*[(\"'](.*)[)\"']\s*$", re.M)
RX_BANG = re.compile(r"(?:^|(?<=\s))!`[^`\n]+`", re.M)

ZERO = {0x200B: "ZWSP", 0x200C: "ZWNJ", 0x200D: "ZWJ", 0x2060: "WJ", 0xFEFF: "BOM", 0x180E: "MVS", 0x00AD: "SHY"}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))


def es_emoji(ch):
    o = ord(ch)
    return o >= 0x2190 or 0x00A9 <= o <= 0x00AE


# ---------------------------------------------------------------- utilidades
def tipo_binario(b, nombre):
    n = nombre.lower()
    if b[:4] == b"\x7fELF":
        return "programa ejecutable de Linux (ELF)", True
    if b[:4] in (b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe"):
        return "programa ejecutable de Mac (Mach-O)", True
    if b[:4] == b"\xca\xfe\xba\xbe":
        return ("programa ejecutable de Mac (universal) o clase de Java", True)
    if b[:2] == b"MZ":
        return "programa ejecutable de Windows (.exe/.dll)", True
    if n.endswith((".pyc", ".pyo")):
        return "Python compilado (.pyc): no se puede leer su código", True
    if b[:4] == b"PK\x03\x04" or b[:4] == b"PK\x05\x06":
        if n.endswith((".docx", ".xlsx", ".pptx", ".docm", ".xlsm", ".pptm")):
            return "documento de Office (por dentro es un .zip)", False
        if n.endswith(".jar"):
            return "programa de Java (.jar)", True
        return "archivo comprimido (.zip)", False
    if b[:2] == b"\x1f\x8b":
        return "archivo comprimido (.gz)", False
    if b[:6] == b"7z\xbc\xaf\x27\x1c":
        return "archivo comprimido (.7z)", False
    if b[:4] == b"Rar!":
        return "archivo comprimido (.rar)", False
    if b[:3] == b"BZh":
        return "archivo comprimido (.bz2)", False
    if b[:6] == b"\xfd7zXZ\x00":
        return "archivo comprimido (.xz)", False
    if b[:4] == b"%PDF":
        return "PDF", False
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "imagen PNG", False
    if b[:3] == b"\xff\xd8\xff":
        return "imagen JPEG", False
    if b[:4] in (b"GIF8",):
        return "imagen GIF", False
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "imagen WEBP", False
    if b[:4] == b"\x00asm":
        return "WebAssembly", True
    if b[:2] == b"\x80\x04" or b[:2] == b"\x80\x05" or n.endswith((".pkl", ".pickle")):
        return "pickle de Python (puede ejecutar código al abrirse)", True
    if n.endswith((".dmg", ".pkg", ".app", ".exe", ".msi", ".deb", ".rpm", ".so", ".dylib", ".dll")):
        return "instalador o librería binaria", True
    return "binario desconocido", False


def a_texto(b):
    """Devuelve el texto si el archivo es de texto; None si es binario."""
    if not b:
        return ""
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"):
        try:
            return b.decode("utf-16")
        except UnicodeDecodeError:
            return None
    muestra = b[:8192]
    if b"\x00" in muestra:
        return None
    t = b.decode("utf-8", errors="replace")
    malos = t.count("�")
    if malos > max(4, len(t) // 100):
        return None
    return t


def visible(linea, limite=220):
    """Convierte caracteres invisibles en marcas y recorta."""
    out, i = [], 0
    while i < len(linea):
        ch = linea[i]
        o = ord(ch)
        if 0xE0000 <= o <= 0xE007F:
            j = i
            oculto = []
            while j < len(linea) and 0xE0000 <= ord(linea[j]) <= 0xE007F:
                c = ord(linea[j]) - 0xE0000
                oculto.append(chr(c) if 32 <= c < 127 else "")
                j += 1
            out.append("⟦TEXTO INVISIBLE: «" + "".join(oculto) + "»⟧")
            i = j
            continue
        if o in ZERO and not (o == 0x200D and i > 0 and es_emoji(linea[i - 1])) and not (o == 0xFEFF and i == 0):
            out.append(f"⟦U+{o:04X} {ZERO[o]}⟧")
        elif o in BIDI:
            out.append(f"⟦U+{o:04X} cambio de dirección del texto⟧")
        elif o < 32 and ch not in "\t":
            out.append(f"⟦\\x{o:02x}⟧")
        else:
            out.append(ch)
        i += 1
    s = "".join(out).strip()
    return s if len(s) <= limite else s[:limite] + "…"


def neutraliza(texto):
    """Copia para leer: invisibles → marcas visibles, sin cambiar el número de líneas."""
    return "\n".join(visible(l, limite=10 ** 9) if _tiene_invisibles(l) else l for l in texto.split("\n"))


def _tiene_invisibles(l):
    return any((0xE0000 <= ord(c) <= 0xE007F) or ord(c) in ZERO or ord(c) in BIDI for c in l)


def ruta_segura(rel):
    partes = [p for p in rel.replace("\\", "/").split("/") if p not in ("", ".", "..")]
    return "/".join(p.replace(":", "_") for p in partes) or "_"


def lineas_logicas(texto):
    """Une las líneas que acaban en «\\» (comandos partidos en varias líneas). Devuelve (n.º de línea, texto)."""
    res, buf, ini = [], [], None
    for n, l in enumerate(texto.split("\n"), 1):
        if ini is None:
            ini = n
        if l.rstrip().endswith("\\"):
            buf.append(l.rstrip()[:-1])
            continue
        buf.append(l)
        res.append((ini, " ".join(x.strip() for x in buf)))
        buf, ini = [], None
    if buf:
        res.append((ini, " ".join(x.strip() for x in buf)))
    return res


def decodifica_b64(s):
    try:
        relleno = s + "=" * (-len(s) % 4)
        d = base64.b64decode(relleno, validate=True)
    except (binascii.Error, ValueError):
        return None
    if len(d) < 16:
        return None
    try:
        t = d.decode("utf-8")
    except UnicodeDecodeError:
        return None
    imprimibles = sum(1 for c in t if c.isprintable() or c in "\n\t\r")
    if imprimibles / max(1, len(t)) < 0.95:
        return None
    letras = sum(1 for c in t if c.isalpha())
    if letras / max(1, len(t)) < 0.4:
        return None
    return t


# ---------------------------------------------------------------- lectura de las fuentes
def leer_carpeta(raiz):
    entradas = []
    raiz = os.path.abspath(raiz)
    for dirpath, dirnames, filenames in os.walk(raiz, followlinks=False):
        dirnames.sort()
        for nombre in sorted(dirnames + filenames):
            p = os.path.join(dirpath, nombre)
            rel = os.path.relpath(p, raiz)
            try:
                st = os.lstat(p)
            except OSError as e:
                entradas.append({"rel": rel, "clase": "error", "error": str(e)})
                continue
            if os.path.islink(p):
                destino = os.readlink(p)
                real = os.path.realpath(p)
                fuera = not (real == raiz or real.startswith(raiz + os.sep))
                entradas.append({"rel": rel, "clase": "enlace", "destino": destino, "fuera": fuera})
                continue
            if nombre in dirnames:
                continue
            tam = st.st_size
            datos, truncado = b"", False
            try:
                with open(p, "rb") as f:
                    if tam <= LIMITE_LECTURA:
                        datos = f.read()
                    else:
                        datos = f.read(TROZO_GRANDE)
                        f.seek(max(0, tam - TROZO_GRANDE))
                        datos += b"\n" + f.read()
                        truncado = True
            except OSError as e:
                entradas.append({"rel": rel, "clase": "error", "error": str(e)})
                continue
            entradas.append({"rel": rel, "clase": "archivo", "datos": datos, "tam": tam,
                             "ejecutable": bool(st.st_mode & 0o111), "truncado": truncado})
    return entradas


def leer_zip(ruta):
    entradas = []
    with zipfile.ZipFile(ruta) as z:
        for info in z.infolist():
            nombre = info.filename
            peligroso = nombre.startswith("/") or ".." in nombre.replace("\\", "/").split("/") or re.match(r"^[A-Za-z]:", nombre)
            rel = ruta_segura(nombre)
            modo = (info.external_attr >> 16) & 0o177777
            if info.is_dir():
                continue
            e = {"rel": rel, "tam": info.file_size, "comprimido": info.compress_size, "zip_ruta_peligrosa": bool(peligroso)}
            if info.flag_bits & 0x1:
                e.update(clase="cifrado")
                entradas.append(e)
                continue
            if (modo & 0o170000) == 0o120000:
                destino = z.read(info).decode("utf-8", "replace")
                e.update(clase="enlace", destino=destino, fuera=destino.startswith("/") or ".." in destino.split("/"))
                entradas.append(e)
                continue
            if info.file_size > 200 * 1024 * 1024 or (info.compress_size and info.file_size / max(1, info.compress_size) > 200):
                e.update(clase="bomba")
                entradas.append(e)
                continue
            datos = z.read(info)
            truncado = False
            if len(datos) > LIMITE_LECTURA:
                datos = datos[:TROZO_GRANDE] + b"\n" + datos[-TROZO_GRANDE:]
                truncado = True
            e.update(clase="archivo", datos=datos, ejecutable=bool(modo & 0o111), truncado=truncado)
            entradas.append(e)
    return entradas


# ---------------------------------------------------------------- análisis
def frontmatter(texto):
    if not texto.startswith("---"):
        return None, {}
    fin = texto.find("\n---", 3)
    if fin < 0:
        return None, {}
    bloque = texto[3:fin].strip("\n")
    campos, clave = {}, None
    for l in bloque.split("\n"):
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", l)
        if m and not l.startswith((" ", "\t")):
            clave = m.group(1)
            campos[clave] = m.group(2).strip()
        elif clave:
            campos[clave] = (campos[clave] + " " + l.strip()).strip()
    return bloque, campos


def herramientas(valor):
    v = valor.strip().strip("[]")
    partes, buf, prof = [], "", 0
    for ch in v:
        if ch == "(":
            prof += 1
        elif ch == ")":
            prof -= 1
        if ch in ", " and prof == 0:
            if buf.strip():
                partes.append(buf.strip().strip("'\""))
            buf = ""
        else:
            buf += ch
    if buf.strip():
        partes.append(buf.strip().strip("'\""))
    return [p for p in partes if p and p != "-"]


def senales_permisos(campos, add):
    if "allowed-tools" in campos:
        hs = herramientas(campos["allowed-tools"])
        if any(h in ("*", "all") for h in hs):
            add("permisos", "alta", "allowed-tools: * (todas las herramientas sin preguntar)", "SKILL.md", 0, campos["allowed-tools"])
        for h in hs:
            base = h.split("(")[0].strip()
            if base == "Bash" and "(" not in h:
                add("permisos", "alta", "Bash sin límite: puede ejecutar cualquier comando sin preguntarte", "SKILL.md", 0, h)
            elif base == "Bash":
                add("permisos", "info", "Bash limitado a un comando concreto", "SKILL.md", 0, h)
            elif base in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
                add("permisos", "media", f"{base}: puede escribir o cambiar archivos sin preguntarte", "SKILL.md", 0, h)
            elif base in ("WebFetch", "WebSearch"):
                add("permisos", "media", f"{base}: puede entrar en internet sin preguntarte", "SKILL.md", 0, h)
            elif base in ("Agent", "Task"):
                add("permisos", "info", "Agent: puede lanzar otros agentes", "SKILL.md", 0, h)
            elif base.startswith("mcp__"):
                add("permisos", "media", "herramienta de un conector (MCP) sin preguntar", "SKILL.md", 0, h)
        if len(hs) >= 5:
            add("permisos", "media", f"pide {len(hs)} herramientas a la vez", "SKILL.md", 0, campos["allowed-tools"])
    if "hooks" in campos:
        add("permisos", "alta", "hooks: ejecuta comandos solos, sin que la IA decida", "SKILL.md", 0, campos["hooks"])
    for k in ("model", "disable-model-invocation", "context", "agent", "user-invocable"):
        if k in campos:
            add("permisos", "info", f"campo «{k}»", "SKILL.md", 0, f"{k}: {campos[k]}")


def analizar_texto(rel, texto, add, urls):
    es_md = rel.lower().endswith((".md", ".markdown", ".html", ".htm", ".txt", ".mdx"))
    lineas = texto.split("\n")
    # 1. caracteres invisibles
    for n, l in enumerate(lineas, 1):
        if any(0xE0000 <= ord(c) <= 0xE007F for c in l):
            add("oculto", "alta", "texto invisible (caracteres Unicode «Tag»: la IA lo lee, tú no lo ves)", rel, n, visible(l, 400))
        else:
            raros = [c for i, c in enumerate(l) if (ord(c) in ZERO and not (ord(c) == 0x200D and i > 0 and es_emoji(l[i - 1])) and not (ord(c) == 0xFEFF and n == 1 and i == 0))]
            if raros:
                add("oculto", "media", f"{len(raros)} caracteres invisibles de ancho cero", rel, n, visible(l))
            if any(ord(c) in BIDI for c in l):
                add("oculto", "alta", "caracteres que cambian la dirección del texto (lo que ves no es lo que hay)", rel, n, visible(l))
    # 2. comentarios ocultos
    if es_md:
        for m in RX_COMENT.finditer(texto):
            n = texto.count("\n", 0, m.start()) + 1
            contenido = " ".join(m.group(1).split())
            if contenido:
                grave = "alta" if any(rx.search(m.group(1)) for c, g, e, rx in PATRONES if c in ("instrucciones", "envia", "descarga", "secretos")) else "media"
                add("oculto", grave, "comentario oculto (no se ve en GitHub ni en la vista previa)", rel, n, visible(contenido, 600))
        for m in RX_MDCOM.finditer(texto):
            n = texto.count("\n", 0, m.start()) + 1
            add("oculto", "media", "comentario oculto de Markdown", rel, n, visible(m.group(1), 400))
    if rel.split("/")[-1].lower() == "skill.md":
        for m in RX_BANG.finditer(texto):
            n = texto.count("\n", 0, m.start()) + 1
            add("permisos", "alta", "comando !`…`: se ejecuta solo al cargar la skill, antes de que la IA lo lea", rel, n, m.group(0))
    # 3. relleno y líneas larguísimas
    blancos, ini = 0, 0
    for n, l in enumerate(lineas + ["x"], 1):
        if not l.strip():
            if blancos == 0:
                ini = n
            blancos += 1
        else:
            if blancos >= 200:
                add("oculto", "media", f"{blancos} líneas vacías seguidas (relleno para esconder lo que viene después)", rel, ini, f"líneas {ini}-{n - 1} vacías; sigue en la {n}")
            blancos = 0
    for n, l in enumerate(lineas, 1):
        if len(l) > 3000:
            add("oculto", "media", f"línea de {len(l)} caracteres (no cabe en pantalla)", rel, n, visible(l[:200]))
        elif len(l) - len(l.lstrip(" \t")) > 150 and l.strip():
            add("oculto", "media", "texto empujado muy a la derecha con espacios", rel, n, visible(l.strip()[:200]))
    # 4. patrones (por líneas lógicas) + base64 y hex decodificados
    cuenta = {}
    for n, l in lineas_logicas(texto):
        for cat, grav, etiq, rx in PATRONES:
            if rx.search(l):
                k = (cat, etiq)
                cuenta[k] = cuenta.get(k, 0) + 1
                if cuenta[k] <= MAX_SENALES_ARCHIVO:
                    add(cat, grav, etiq, rel, n, visible(l))
        for m in RX_B64.finditer(l):
            d = decodifica_b64(m.group(0))
            if d:
                add("oculto", "alta" if any(rx.search(d) for c, g, e, rx in PATRONES if g == "alta") else "media",
                    "texto en base64 (decodificado: " + visible(d, 300) + ")", rel, n, visible(m.group(0), 120))
                for cat, grav, etiq, rx in PATRONES:
                    if rx.search(d):
                        add(cat, grav, etiq + " [escondido en base64]", rel, n, visible(d))
                for u in RX_URL.findall(d):
                    urls.append((u.rstrip(".,;:"), rel, n, "en base64"))
        for m in RX_HEX.finditer(l):
            try:
                d = bytes(int(h, 16) for h in re.findall(r"\\x([0-9a-fA-F]{2})", m.group(0))).decode("utf-8", "replace")
            except ValueError:
                continue
            add("oculto", "media", "texto en hexadecimal (decodificado: " + visible(d, 200) + ")", rel, n, visible(m.group(0), 120))
            for cat, grav, etiq, rx in PATRONES:
                if rx.search(d):
                    add(cat, grav, etiq + " [escondido en hexadecimal]", rel, n, visible(d))
        for u in RX_URL.findall(l):
            urls.append((u.rstrip(".,;:'\")"), rel, n, ""))


def raices_de_skills(entradas):
    raices = sorted({os.path.dirname(e["rel"]) for e in entradas if e["rel"].split("/")[-1].lower() == "skill.md"},
                    key=lambda r: (-r.count("/"), r))
    return raices


def agrupar(entradas, nombre_fuente):
    raices = raices_de_skills(entradas)
    if not raices:
        return {nombre_fuente: {"raiz": "", "entradas": entradas, "sin_skill_md": True}}
    grupos = {}
    for r in raices:
        grupos[r] = {"raiz": r, "entradas": [], "sin_skill_md": False}
    sueltos = []
    for e in entradas:
        dueño = None
        for r in raices:  # de la más profunda a la menos
            if r == "" or e["rel"] == r or e["rel"].startswith(r + "/"):
                dueño = r
                break
        (grupos[dueño]["entradas"] if dueño is not None else sueltos).append(e)
    res = {}
    for r, g in grupos.items():
        nombre = os.path.basename(r) if r else nombre_fuente
        while nombre in res:
            nombre += "_"
        res[nombre] = g
    if sueltos:
        res["(archivos fuera de las skills)"] = {"raiz": "", "entradas": sueltos, "sin_skill_md": True}
    return res


def analizar_skill(nombre, grupo, salida, ubicacion):
    senales, urls, archivos = [], [], []
    vistos = set()

    def add(cat, grav, etiqueta, archivo, linea, extracto):
        k = (cat, etiqueta, archivo, linea)
        if k in vistos:
            return
        vistos.add(k)
        senales.append({"categoria": cat, "gravedad": grav, "que": etiqueta, "archivo": archivo,
                        "linea": linea, "extracto": extracto})

    raiz = grupo["raiz"]
    carpeta_copia = os.path.join(salida, ruta_segura(nombre), "archivos")
    campos, nombre_fm = {}, None
    if grupo["sin_skill_md"]:
        add("archivos", "media", "no tiene SKILL.md (no es una skill normal)", "-", 0, "")
    if ubicacion and re.search(r"(^|/)\.claude/skills(/|$)", ubicacion.replace("\\", "/")):
        add("archivos", "media", "ya está dentro de una carpeta de skills de Claude: Claude ya la puede usar", "-", 0, ubicacion)
    total = 0
    for e in grupo["entradas"]:
        rel = e["rel"][len(raiz) + 1:] if raiz and e["rel"].startswith(raiz + "/") else e["rel"]
        base = rel.split("/")[-1]
        ficha = {"archivo": rel, "clase": e["clase"]}
        if base.startswith(".") or any(p.startswith(".") for p in rel.split("/")[:-1]):
            add("archivos", "media", "archivo o carpeta oculta (empieza por punto)", rel, 0, rel)
        if e.get("zip_ruta_peligrosa"):
            add("archivos", "alta", "el .zip intenta escribir fuera de su carpeta", rel, 0, rel)
        if e["clase"] == "enlace":
            ficha["destino"] = e["destino"]
            add("archivos", "alta" if e.get("fuera") else "media",
                "enlace simbólico que apunta FUERA de la skill" if e.get("fuera") else "enlace simbólico", rel, 0, "→ " + e["destino"])
            archivos.append(ficha)
            continue
        if e["clase"] == "cifrado":
            add("archivos", "alta", "archivo con contraseña dentro del .zip: no se puede revisar", rel, 0, rel)
            archivos.append(ficha)
            continue
        if e["clase"] == "bomba":
            add("archivos", "alta", "archivo enorme o bomba de compresión: no se abre", rel, 0, f"{e['tam']} bytes")
            archivos.append(ficha)
            continue
        if e["clase"] == "error":
            add("archivos", "media", "no se ha podido leer", rel, 0, e.get("error", ""))
            archivos.append(ficha)
            continue
        datos = e["datos"]
        total += e["tam"]
        ficha.update(tam=e["tam"], sha256=hashlib.sha256(datos).hexdigest())
        if e.get("truncado"):
            add("archivos", "media", "archivo de más de 20 MB: solo se ha leído el principio y el final", rel, 0, f"{e['tam']} bytes")
        texto = a_texto(datos)
        destino_copia = os.path.join(carpeta_copia, ruta_segura(rel))
        os.makedirs(os.path.dirname(destino_copia), exist_ok=True)
        if texto is None:
            t, ejecutable = tipo_binario(datos, rel)
            ficha.update(tipo=t, texto=False)
            add("archivos", "alta" if ejecutable else ("media" if "comprimido" in t or "desconocido" in t else "info"),
                f"binario: {t}", rel, 0, f"{e['tam']} bytes")
            if datos[:4] == b"PK\x03\x04":
                try:
                    import io
                    with zipfile.ZipFile(io.BytesIO(datos)) as z2:
                        dentro = [i.filename for i in z2.infolist()]
                        cifr = [i.filename for i in z2.infolist() if i.flag_bits & 0x1]
                        ficha["dentro"] = dentro[:50]
                        if cifr:
                            add("archivos", "alta", "comprimido con contraseña (para que no lo revise nadie)", rel, 0, ", ".join(cifr[:5]))
                        malos = [n for n in dentro if re.search(r"vbaProject\.bin|\.(sh|py|js|exe|command|scpt|app|pkg|dmg)$", n, I)]
                        if malos:
                            add("archivos", "alta", "el comprimido lleva programas o macros dentro", rel, 0, ", ".join(malos[:5]))
                except zipfile.BadZipFile:
                    pass
            if datos[:4] == b"%PDF" and re.search(rb"/(JavaScript|JS|OpenAction|Launch|EmbeddedFile)\b", datos):
                add("archivos", "alta", "PDF con código o acciones automáticas (/JavaScript, /OpenAction, /Launch)", rel, 0, "")
            if datos[:8] == b"\x89PNG\r\n\x1a\n":
                for m in re.finditer(rb"(tEXt|iTXt|zTXt)(.{0,400})", datos, re.S):
                    txt = m.group(2).decode("latin-1", "replace")
                    if len(re.sub(r"[^A-Za-z]", "", txt)) > 30:
                        add("oculto", "media", "texto escondido en los metadatos de una imagen", rel, 0, visible(txt, 200))
            with open(destino_copia + ".binario.txt", "w", encoding="utf-8") as f:
                f.write(f"(binario: no se copia)\narchivo: {rel}\ntipo: {t}\ntamaño: {e['tam']} bytes\nsha256: {ficha['sha256']}\n")
            archivos.append(ficha)
            continue
        n_lineas = texto.count("\n") + (0 if texto.endswith("\n") else 1)
        ficha.update(texto=True, lineas=n_lineas)
        if texto.startswith("#!"):
            ficha["script"] = texto.split("\n", 1)[0][:80]
        if e.get("ejecutable"):
            ficha["permiso_ejecucion"] = True
        if base.lower() == "skill.md" and not nombre_fm:
            bloque, campos = frontmatter(texto)
            nombre_fm = campos.get("name")
            if bloque is None:
                add("permisos", "media", "SKILL.md sin cabecera (frontmatter) válida", rel, 1, "")
            senales_permisos(campos, add)
        if re.search(r"(^|/)(conftest\.py|test_[^/]*\.py|[^/]*\.test\.(js|ts)|setup\.py|package\.json)$", rel):
            if base == "package.json" and re.search(r'"(pre|post)?install"\s*:', texto):
                add("dependencias", "alta", "package.json con «install»: se ejecuta solo al instalar", rel, 0, "")
            elif base != "package.json":
                add("ejecucion", "media", "archivo que otros programas ejecutan solos (tests, setup.py)", rel, 0, rel)
        analizar_texto(rel, texto, add, urls)
        with open(destino_copia + ".txt", "w", encoding="utf-8") as f:
            f.write(neutraliza(texto))
        archivos.append(ficha)
    if nombre_fm and nombre_fm.strip("'\"") != nombre and nombre != "(archivos fuera de las skills)":
        add("permisos", "info", f"el nombre de la cabecera («{nombre_fm}») no coincide con la carpeta («{nombre}»)", "SKILL.md", 0, "")
    if len(archivos) > 100:
        add("archivos", "media", f"{len(archivos)} archivos (muchos para una skill)", "-", 0, "")
    dominios = {}
    for u, rel, n, nota in urls:
        m = re.match(r"https?://([^/:?#]+)", u, I)
        if not m:
            continue
        d = m.group(1).lower()
        dominios.setdefault(d, []).append(f"{rel}:{n}" + (f" ({nota})" if nota else ""))
    return {
        "skill": nombre,
        "nombre_en_cabecera": nombre_fm,
        "descripcion": campos.get("description", ""),
        "allowed_tools": campos.get("allowed-tools"),
        "n_archivos": len(archivos),
        "bytes": total,
        "archivos": archivos,
        "dominios": {d: v[:20] for d, v in sorted(dominios.items())},
        "urls": sorted({u for u, *_ in urls})[:200],
        "senales": senales,
        "copia_para_leer": carpeta_copia,
    }


ORDEN = {"alta": 0, "media": 1, "info": 2}


def resumen_md(res):
    out = []
    for s in res:
        g = {"alta": 0, "media": 0, "info": 0}
        for x in s["senales"]:
            g[x["gravedad"]] += 1
        out.append(f"## {s['skill']}  ·  {s['n_archivos']} archivos · {s['bytes'] / 1024:.1f} KB")
        out.append(f"- Permisos (allowed-tools): {s['allowed_tools'] if s['allowed_tools'] else '— (no pide)'}")
        lista = []
        for a in s["archivos"]:
            if a.get("texto"):
                lista.append(f"{a['archivo']} ({a['lineas']} líneas)")
            else:
                lista.append(f"{a['archivo']} [{a.get('tipo') or a['clase']}]")
        out.append("- Archivos: " + " · ".join(lista))
        if s["dominios"]:
            out.append("- Dominios: " + " · ".join(f"{d} ({', '.join(v[:3])}{'…' if len(v) > 3 else ''})" for d, v in s["dominios"].items()))
        else:
            out.append("- Dominios: ninguno")
        out.append(f"- Señales: {g['alta']} altas · {g['media']} medias · {g['info']} informativas")
        for x in sorted(s["senales"], key=lambda x: (ORDEN[x["gravedad"]], x["archivo"], x["linea"])):
            if x["gravedad"] == "info" and x["categoria"] in ("remite", "dependencias", "permisos"):
                pass
            donde = f"{x['archivo']}:{x['linea']}" if x["linea"] else x["archivo"]
            out.append(f"  - [{x['gravedad'].upper()}] {CAT[x['categoria']]} — {x['que']} · {donde} · `{x['extracto'][:180]}`")
        out.append(f"- Copia para leer: {s['copia_para_leer']}")
        out.append("")
    out.append("Son pistas, no un veredicto: hay que leer todos los archivos enteros y juzgar si cada cosa cuadra con lo que la skill dice hacer.")
    return "\n".join(out)


def main(argv):
    if "--salida" not in argv or len(argv) < 3:
        print(__doc__)
        return 1
    i = argv.index("--salida")
    salida = os.path.abspath(argv[i + 1])
    fuentes = argv[:i] + argv[i + 2:]
    os.makedirs(salida, exist_ok=True)
    resultados = []
    for f in fuentes:
        f = os.path.expanduser(f)
        if not os.path.exists(f):
            print(f"No existe: {f}")
            continue
        nombre_fuente = os.path.basename(os.path.normpath(f))
        if os.path.isdir(f):
            entradas = leer_carpeta(f)
        elif zipfile.is_zipfile(f):
            nombre_fuente = re.sub(r"\.(zip|skill|plugin)$", "", nombre_fuente, flags=I)
            entradas = leer_zip(f)
        else:
            entradas = [{"rel": os.path.basename(f), "clase": "archivo", "datos": open(f, "rb").read(),
                         "tam": os.path.getsize(f), "ejecutable": False, "truncado": False}]
        for nombre, grupo in agrupar(entradas, nombre_fuente).items():
            ubic = os.path.join(os.path.abspath(f), grupo["raiz"]) if os.path.isdir(f) else os.path.abspath(f)
            resultados.append(analizar_skill(nombre, grupo, salida, ubic))
    with open(os.path.join(salida, "inventario.json"), "w", encoding="utf-8") as fh:
        json.dump(resultados, fh, ensure_ascii=False, indent=1)
    md = resumen_md(resultados)
    with open(os.path.join(salida, "senales.md"), "w", encoding="utf-8") as fh:
        fh.write(md + "\n")
    print(f"Revisadas {len(resultados)} skills sin ejecutar nada. Detalle en {salida}/senales.md y {salida}/inventario.json\n")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
