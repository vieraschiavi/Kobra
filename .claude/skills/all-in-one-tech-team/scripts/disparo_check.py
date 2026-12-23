"""Chequeo mecánico de disparo: gatillos de la description contra prompts (con límites de palabra).

Uso: python3 -I disparo_check.py <SKILL.md nuevo> [<SKILL.md anterior>] <casos.txt>
Cada línea de casos.txt: P|prompt (debe disparar), N|prompt (no debe) o D|prompt (lo resuelve la
cláusula de deferencia: no puede disparar por más gatillos que la versión anterior). Sin SKILL.md
anterior, se compara contra el mismo archivo (no detecta regresiones).
"""
import re
import sys
import unicodedata
from pathlib import Path

import yaml


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def gatillos(desc):
    lista = desc.split("ACTIVAR SIEMPRE", 1)[1]
    lista = re.sub(r"^ (que se diga|con):", "", lista)
    frases = re.findall(r'"([^"]+)"', lista) or [x.strip() for x in re.split(r"[,;]", lista.split(". Deferir")[0])]
    nombres = re.findall(r"[A-Z][A-Za-z/]+(?: [A-Z][A-Za-z/]+)*", desc.split("ACTIVAR")[0])
    salida = {norm(f) for f in frases + nombres if len(f) > 2}
    return {g for g in salida if not g.startswith(("o al ", "o se ", "o un "))}


def dispara(prompt, gs):
    p = norm(prompt)
    return sorted(g for g in gs if re.search(r"(?<![\w/])" + re.escape(g) + r"(?![\w/])", p))


def desc_de(skill_md):
    texto = Path(skill_md).read_text(encoding="utf-8")
    return yaml.safe_load(re.match(r"^---\n(.*?)\n---", texto, re.DOTALL).group(1))["description"]


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2:
        args = [args[0], args[0], args[1]]
    nuevo, viejo, casos = args
    gn, gv = gatillos(desc_de(nuevo)), gatillos(desc_de(viejo))
    fallas = 0
    for linea in Path(casos).read_text(encoding="utf-8").splitlines():
        tipo, prompt = linea.split("|", 1)
        mn, mv = dispara(prompt, gn), dispara(prompt, gv)
        if tipo == "P":
            ok = bool(mn) or not mv
            nota = "" if mn else ("(el viejo tampoco: deferencia/módulo suelto)" if not mv else "REGRESIÓN")
        elif tipo == "D":  # negativo que resuelve la cláusula de deferencia, igual que antes
            ok = set(mn) <= set(mv)
            nota = "deferencia (igual que la versión anterior)" if ok else "DISPARA DE MÁS"
        else:
            ok = not mn
            nota = "" if ok else "DISPARA"
        fallas += not ok
        print(f"{'OK ' if ok else 'MAL'} {tipo} {prompt[:70]:70} nuevo={mn} viejo={mv} {nota}")
    print("fallas:", fallas)
    sys.exit(1 if fallas else 0)
