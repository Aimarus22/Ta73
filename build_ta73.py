#!/usr/bin/env python3
"""
build_ta73.py — Compilador y verificador determinista del atomo Ta73 (cero dependencias).

Comprime los 73 libros de la Vulgata Clementina (1598, eBible.org latVUC_vpl.txt,
Dominio Publico) en los 73 electrones del atomo neutro de Tantalo (181-Ta, Z = 73),
asignando a cada libro una cuaterna cuantica estrictamente unica (n, l, m_l, m_s)
segun el principio de exclusion de Pauli, la regla de Hund y el orden fisico real de
energias de enlace electronicas en Tantalo neutro:

  - Nucleo interno (1s..4d, >200 eV)    : 46 e- <-> Antiguo Testamento (46 libros)
      * Capas K+L+M (1s..3d)            : 28 e- <-> Pentateuco(5) + Historicos(16) + Sapienciales(7)
      * Subcapas 4s, 4p, 4d             : 18 e- <-> Profetas mayores y menores (18)
  - Capas exteriores (5s..5d, <80 eV)   : 27 e- <-> Nuevo Testamento (27 libros)
      * Subcapas 5s, 5p                 :  8 e- <-> Epistolas Catolicas(7) + Apocalipsis(1)
      * Subcapa 4f^14 (lantanida)       : 14 e- <-> Corpus Paulino + Hebreos (14)
      * Banda de valencia 6s^2 5d^3     :  5 e- <-> Evangelios(4) + Hechos(1) [3 espines desapareados]

Genera:
  - ta73_dataset.csv  (73 filas x 20 columnas, formato FAIR UTF-8 LF)
  - ta73_atom.txt     (diagrama atomico completo en texto plano con hashes SHA-256)
  - ta73_atom.bin     (2.368 bytes exactos: 32 B raiz Merkle + 73 x 32 B electrones)

Uso:
  python3 build_ta73.py latVUC_vpl.txt
  python3 build_ta73.py latVUC_vpl.txt --verify

Autor conceptual y haiku: Aimar Rollán-González
Asistencia en codigo: IA generativa (Gemini) bajo direccion humana (Human in the loop)
Repo: https://github.com/Aimarus22/Ta73
Licencia: CC BY-NC-ND 4.0 (ver LICENSE.md)
Aviso: Obra de arte conceptual ofrecida "tal cual" (as-is), sin garantias tecnicas.
"""

from __future__ import annotations
import argparse
import collections
import csv
import hashlib
import re
import sys
from pathlib import Path

# =============================================================================
# 1. CANON DE TRENTO / VULGATA CLEMENTINA (73 LIBROS)
#    Agrupado por los 5 estratos que biyectan exactamente con las subcapas de Ta
# =============================================================================

# (vpl_code, nombre_latin, nombre_es, testamento, seccion)
CANON_ORDER: list[tuple[str, str, str, str, str]] = [
    # --- ESTRATO I: Capas K+L+M (1s..3d) = 28 electrones ---
    # Pentateuco (5)
    ("GEN", "Genesis",              "Génesis",                "AT", "Pentateuco"),
    ("EXO", "Exodus",               "Éxodo",                  "AT", "Pentateuco"),
    ("LEV", "Leviticus",            "Levítico",               "AT", "Pentateuco"),
    ("NUM", "Numeri",               "Números",                "AT", "Pentateuco"),
    ("DEU", "Deuteronomium",        "Deuteronomio",           "AT", "Pentateuco"),
    # Históricos (16)
    ("JOS", "Josue",                "Josué",                  "AT", "Históricos"),
    ("JDG", "Judicum",              "Jueces",                 "AT", "Históricos"),
    ("RUT", "Ruth",                 "Rut",                    "AT", "Históricos"),
    ("1SA", "I Regum (1 Samuel)",   "1 Samuel",               "AT", "Históricos"),
    ("2SA", "II Regum (2 Samuel)",  "2 Samuel",               "AT", "Históricos"),
    ("1KI", "III Regum (1 Reyes)",  "1 Reyes",                "AT", "Históricos"),
    ("2KI", "IV Regum (2 Reyes)",   "2 Reyes",                "AT", "Históricos"),
    ("1CH", "I Paralipomenon",      "1 Crónicas",             "AT", "Históricos"),
    ("2CH", "II Paralipomenon",     "2 Crónicas",             "AT", "Históricos"),
    ("EZR", "I Esdræ",              "Esdras",                 "AT", "Históricos"),
    ("NEH", "II Esdræ (Nehemias)",  "Nehemías",               "AT", "Históricos"),
    ("TOB", "Tobiæ",                "Tobías",                 "AT", "Históricos"),
    ("JDT", "Judith",               "Judit",                  "AT", "Históricos"),
    ("EST", "Esther",               "Ester",                  "AT", "Históricos"),
    ("1MA", "I Machabæorum",        "1 Macabeos",             "AT", "Históricos"),
    ("2MA", "II Machabæorum",       "2 Macabeos",             "AT", "Históricos"),
    # Sapienciales (7) -> 5 + 16 + 7 = 28 exacto (K=2, L=8, M=18)
    ("JOB", "Job",                  "Job",                    "AT", "Sapienciales"),
    ("PSA", "Psalmi",               "Salmos",                 "AT", "Sapienciales"),
    ("PRO", "Proverbia",            "Proverbios",             "AT", "Sapienciales"),
    ("ECC", "Ecclesiastes",         "Eclesiastés",            "AT", "Sapienciales"),
    ("SOL", "Canticum Canticorum",  "Cantar de los Cantares", "AT", "Sapienciales"),
    ("WIS", "Sapientia",            "Sabiduría",              "AT", "Sapienciales"),
    ("SIR", "Ecclesiasticus",       "Eclesiástico (Sirácida)","AT", "Sapienciales"),

    # --- ESTRATO II: Subcapas 4s^2 4p^6 4d^10 = 18 electrones (28 + 18 = 46 = AT) ---
    # Profetas mayores y menores (18)
    ("ISA", "Isaias",               "Isaías",                 "AT", "Profetas"),
    ("JER", "Jeremias",             "Jeremías",               "AT", "Profetas"),
    ("LAM", "Lamentationes",        "Lamentaciones",          "AT", "Profetas"),
    ("BAR", "Baruch",               "Baruc",                  "AT", "Profetas"),
    ("EZE", "Ezechiel",             "Ezequiel",               "AT", "Profetas"),
    ("DAN", "Daniel",               "Daniel",                 "AT", "Profetas"),
    ("HOS", "Osee",                 "Oseas",                  "AT", "Profetas"),
    ("JOE", "Joel",                 "Joel",                   "AT", "Profetas"),
    ("AMO", "Amos",                 "Amós",                   "AT", "Profetas"),
    ("OBA", "Abdias",               "Abdías",                 "AT", "Profetas"),
    ("JON", "Jonas",                "Jonás",                  "AT", "Profetas"),
    ("MIC", "Michæas",              "Miqueas",                "AT", "Profetas"),
    ("NAH", "Nahum",                "Nahúm",                  "AT", "Profetas"),
    ("HAB", "Habacuc",              "Habacuc",                "AT", "Profetas"),
    ("ZEP", "Sophonias",            "Sofonías",               "AT", "Profetas"),
    ("HAG", "Aggæus",               "Ageo",                   "AT", "Profetas"),
    ("ZEC", "Zacharias",            "Zacarías",               "AT", "Profetas"),
    ("MAL", "Malachias",            "Malaquías",              "AT", "Profetas"),

    # --- ESTRATO III: Subcapas 5s^2 5p^6 = 8 electrones (subvalencia ~33-70 eV) ---
    # Epístolas Católicas (7) + Apocalipsis (1) = 8
    ("JAM", "Epistola Jacobi",      "Santiago",               "NT", "Católicas y Apocalipsis"),
    ("1PE", "I Petri",              "1 Pedro",                "NT", "Católicas y Apocalipsis"),
    ("2PE", "II Petri",             "2 Pedro",                "NT", "Católicas y Apocalipsis"),
    ("1JO", "I Joannis",            "1 Juan",                 "NT", "Católicas y Apocalipsis"),
    ("2JO", "II Joannis",           "2 Juan",                 "NT", "Católicas y Apocalipsis"),
    ("3JO", "III Joannis",          "3 Juan",                 "NT", "Católicas y Apocalipsis"),
    ("JUD", "Epistola Judæ",        "Judas",                  "NT", "Católicas y Apocalipsis"),
    ("REV", "Apocalypsis",          "Apocalipsis",            "NT", "Católicas y Apocalipsis"),

    # --- ESTRATO IV: Subcapa 4f^14 = 14 electrones (contracción lantánida ~22-24 eV) ---
    # Corpus Paulino + Hebreos (14)
    ("ROM", "Ad Romanos",           "Romanos",                "NT", "Corpus Paulino"),
    ("1CO", "I ad Corinthios",      "1 Corintios",            "NT", "Corpus Paulino"),
    ("2CO", "II ad Corinthios",     "2 Corintios",            "NT", "Corpus Paulino"),
    ("GAL", "Ad Galatas",           "Gálatas",                "NT", "Corpus Paulino"),
    ("EPH", "Ad Ephesios",          "Efesios",                "NT", "Corpus Paulino"),
    ("PHI", "Ad Philippenses",      "Filipenses",             "NT", "Corpus Paulino"),
    ("COL", "Ad Colossenses",       "Colosenses",             "NT", "Corpus Paulino"),
    ("1TH", "I ad Thessalonicenses","1 Tesalonicenses",       "NT", "Corpus Paulino"),
    ("2TH", "II ad Thessalonicenses","2 Tesalonicenses",      "NT", "Corpus Paulino"),
    ("1TI", "I ad Timotheum",       "1 Timoteo",              "NT", "Corpus Paulino"),
    ("2TI", "II ad Timotheum",      "2 Timoteo",              "NT", "Corpus Paulino"),
    ("TIT", "Ad Titum",             "Tito",                   "NT", "Corpus Paulino"),
    ("PHM", "Ad Philemonem",        "Filemón",                "NT", "Corpus Paulino"),
    ("HEB", "Ad Hebræos",           "Hebreos",                "NT", "Corpus Paulino"),

    # --- ESTRATO V: Banda de valencia 6s^2 5d^3 = 5 electrones (<10 eV, interactivos) ---
    # Evangelios (4) + Hechos (1) = 5 (6s^2 apareados + 5d^3 desapareados por regla de Hund)
    ("MAT", "Secundum Matthæum",    "Mateo",                  "NT", "Evangelios y Hechos"),
    ("MAR", "Secundum Marcum",      "Marcos",                 "NT", "Evangelios y Hechos"),
    ("LUK", "Secundum Lucam",       "Lucas",                  "NT", "Evangelios y Hechos"),
    ("JOH", "Secundum Joannem",     "Juan",                   "NT", "Evangelios y Hechos"),
    ("ACT", "Actus Apostolorum",    "Hechos de los Apóstoles","NT", "Evangelios y Hechos"),
]

# =============================================================================
# 2. CONFIGURACION CUANTICA REAL DE 181-Ta (Z = 73) POR ENERGIA DE ENLACE
#    (subcapa, n, l, ocupacion, capa_letra, region_fisica, energia_aprox_eV)
# =============================================================================

TANTALUM_SUBSHELLS: list[tuple[str, int, int, int, str, str, str]] = [
    ("1s", 1, 0,  2, "K", "Núcleo profundo",       "67416 eV"),
    ("2s", 2, 0,  2, "L", "Núcleo profundo",       "11682 eV"),
    ("2p", 2, 1,  6, "L", "Núcleo profundo",       "9881-11136 eV"),
    ("3s", 3, 0,  2, "M", "Núcleo profundo",       "2708 eV"),
    ("3p", 3, 1,  6, "M", "Núcleo profundo",       "2194-2469 eV"),
    ("3d", 3, 2, 10, "M", "Núcleo profundo",       "1735-1793 eV"),
    ("4s", 4, 0,  2, "N", "Núcleo intermedio",     "563 eV"),
    ("4p", 4, 1,  6, "N", "Núcleo intermedio",     "401-463 eV"),
    ("4d", 4, 2, 10, "N", "Núcleo intermedio",     "226-238 eV"),
    ("5s", 5, 0,  2, "O", "Subvalencia",           "70 eV"),
    ("5p", 5, 1,  6, "O", "Subvalencia",           "33-42 eV"),
    ("4f", 4, 3, 14, "N", "Capa 4f (lantánida)",   "22-24 eV"),
    ("6s", 6, 0,  2, "P", "Valencia (apareada)",   "~8 eV"),
    ("5d", 5, 2,  3, "O", "Valencia (Hund S=3/2)", "<8 eV"),
]


def generate_73_quantum_states() -> list[dict]:
    """
    Genera los 73 estados cuanticos (n, l, m_l, m_s) del Tantalo neutro (Z = 73)
    respetando el principio de exclusion de Pauli y la regla de maxima multiplicidad
    de Hund (primero todos los m_s = +1/2 para m_l = -l..+l, luego m_s = -1/2).
    """
    states: list[dict] = []
    z = 0
    for subshell, n, l, occ, shell_let, region, be_ev in TANTALUM_SUBSHELLS:
        # Orden de llenado de Hund: primero espines +1/2 (m_l = -l..+l), luego -1/2
        slots = [(ml, "+1/2") for ml in range(-l, l + 1)] + [(ml, "-1/2") for ml in range(-l, l + 1)]
        assert occ <= len(slots)
        for ml, ms in slots[:occ]:
            z += 1
            states.append({
                "z_electron": z,
                "capa": shell_let,
                "subcapa": subshell,
                "n": n,
                "l": l,
                "m_l": ml,
                "m_s": ms,
                "region_fisica": region,
                "energia_enlace_aprox": be_ev,
            })

    assert len(states) == 73
    # Verificar Principio de Exclusion de Pauli: 73 cuaternas estrictamente distintas
    tuples = {(s["n"], s["l"], s["m_l"], s["m_s"]) for s in states}
    assert len(tuples) == 73, "Violacion del principio de exclusion de Pauli"
    # Verificar Regla de Hund en 5d^3: 3 espines paralelos (+1/2) -> S = 3/2 (^4F_3/2)
    d5 = [s for s in states if s["subcapa"] == "5d"]
    assert len(d5) == 3 and all(s["m_s"] == "+1/2" for s in d5), "Violacion de la regla de Hund en 5d^3"
    return states


# =============================================================================
# 3. PARSEO DE LA VULGATA CLEMENTINA (VPL) Y ARBOL DE MERKLE DEL NUCLEO
# =============================================================================

VPL_RE = re.compile(r"^([A-Z0-9]{3})\s+(\d+):(\d+)\s+(.*)$")


def parse_vpl(vpl_path: Path) -> tuple[str, dict[str, list[tuple[int, int, str, str]]]]:
    raw_bytes = vpl_path.read_bytes()
    src_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    text = raw_bytes.decode("utf-8-sig")

    books: dict[str, list[tuple[int, int, str, str]]] = collections.defaultdict(list)
    for lineno, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        m = VPL_RE.match(line)
        if not m:
            raise ValueError(f"Linea VPL no reconocida ({lineno}): {line[:80]!r}")
        code, ch, vs, body = m.groups()
        books[code].append((int(ch), int(vs), body, line))

    expected_codes = {row[0] for row in CANON_ORDER}
    found_codes = set(books.keys())
    if found_codes != expected_codes:
        raise ValueError(
            f"Los libros del VPL no coinciden con el canon de 73 libros. "
            f"Faltan: {expected_codes - found_codes}; sobran: {found_codes - expected_codes}"
        )
    return src_sha256, books


def merkle_root_sha256(leaf_digests: list[bytes]) -> bytes:
    """
    Raiz de Merkle binaria con separacion de dominio RFC-style:
      - Hoja: SHA-256(0x00 || digest_electron)
      - Nodo: SHA-256(0x01 || hijo_izq || hijo_der)
    Si un nivel tiene numero impar de nodos, el ultimo se duplica.
    """
    assert len(leaf_digests) > 0
    level = [hashlib.sha256(b"\x00" + d).digest() for d in leaf_digests]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        next_level = []
        for i in range(0, len(level), 2):
            next_level.append(hashlib.sha256(b"\x01" + level[i] + level[i + 1]).digest())
        level = next_level
    return level[0]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_ta73(vpl_path: Path, out_dir: Path) -> dict:
    src_sha256, books = parse_vpl(vpl_path)
    qstates = generate_73_quantum_states()

    rows: list[dict] = []
    electron_digests: list[bytes] = []

    tot_chapters = 0
    tot_verses = 0
    tot_words = 0
    tot_bytes = 0

    for qs, (code, lat_name, es_name, testamento, seccion) in zip(qstates, CANON_ORDER):
        entries = books[code]
        chapters = len({ch for ch, _, _, _ in entries})
        verses = len(entries)
        words = sum(len(body.split()) for _, _, body, _ in entries)

        # Payload canonico determinista: lineas VPL del libro unidas por LF en UTF-8
        canonical_payload = ("\n".join(full_line for _, _, _, full_line in entries) + "\n").encode("utf-8")
        n_bytes = len(canonical_payload)
        book_sha256 = hashlib.sha256(canonical_payload).hexdigest()

        # Enlace criptografico cuantico-textual del electron z
        binding_str = (
            f"Ta73|z={qs['z_electron']:02d}|sub={qs['subcapa']}|"
            f"n={qs['n']}|l={qs['l']}|ml={qs['m_l']:+d}|ms={qs['m_s']}|"
            f"code={code}|ch={chapters}|vs={verses}|w={words}|"
            f"sha256_libro={book_sha256}"
        )
        e_digest = hashlib.sha256(binding_str.encode("utf-8")).digest()
        electron_digests.append(e_digest)

        tot_chapters += chapters
        tot_verses += verses
        tot_words += words
        tot_bytes += n_bytes

        rows.append({
            "z_electron": qs["z_electron"],
            "capa": qs["capa"],
            "subcapa": qs["subcapa"],
            "n": qs["n"],
            "l": qs["l"],
            "m_l": qs["m_l"],
            "m_s": qs["m_s"],
            "region_fisica": qs["region_fisica"],
            "energia_enlace_aprox": qs["energia_enlace_aprox"],
            "codigo_vpl": code,
            "libro_latin": lat_name,
            "libro_es": es_name,
            "testamento": testamento,
            "seccion": seccion,
            "capitulos": chapters,
            "versiculos": verses,
            "palabras": words,
            "bytes_utf8": n_bytes,
            "sha256_libro": book_sha256,
            "sha256_electron": e_digest.hex(),
        })

    nucleus_root = merkle_root_sha256(electron_digests)
    nucleus_hex = nucleus_root.hex()

    # 1) Exportar dataset FAIR (73 filas x 20 columnas, UTF-8 LF)
    csv_path = out_dir / "ta73_dataset.csv"
    with csv_path.open("w", encoding="utf-8", newline="\n") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    # 2) Exportar artefacto binario puro (32 B nucleo + 73 x 32 B electrones = 2.368 B)
    bin_path = out_dir / "ta73_atom.bin"
    raw_atom = nucleus_root + b"".join(electron_digests)
    assert len(raw_atom) == 32 + 73 * 32 == 2368
    bin_path.write_bytes(raw_atom)

    # 3) Exportar artefacto en texto plano (ta73_atom.txt)
    txt_lines: list[str] = [
        "=" * 104,
        "  Ta73 :: BIBLIA SACRA VULGATA (CLEMENTINA 1598) IN ATOMO TANTALI (181-Ta, Z = 73)",
        "  73 libros -> 73 electrones (Pauli + Hund) -> 2.336 bytes irreversibles + 32 bytes nucleo Merkle",
        "=" * 104,
        "  Isotopo estable    : 181-Ta (73 protones, 108 neutrones, 73 electrones, T_fusion = 3017 C)",
        "  Estado fundamental : [Xe] 4f^14 5d^3 6s^2  |  Termino espectroscopico: 4F_{3/2} (S = 3/2)",
        "  Principio de Pauli : 73 cuaternas cuanticas (n, l, m_l, m_s) estrictamente unicas",
        "  Fuente VPL (PD)    : eBible.org latVUC_vpl.txt (Biblia Vulgata Clementina 1598, Dominio Publico)",
        f"  SHA-256 fuente VPL : {src_sha256}",
        f"  Corpus medido      : 73 libros | {tot_chapters:,} capitulos | {tot_verses:,} versiculos | {tot_words:,} palabras | {tot_bytes:,} B",
        f"  Ratio compresion   : {tot_bytes:,} B -> 2.368 B (factor {tot_bytes / 2368:,.1f}:1, unidireccional / Tantalus)",
        f"  NUCLEO MERKLE (Ta) : {nucleus_hex}",
        "=" * 104,
        "",
        "  MAPA DE CAPAS (ORDEN FISICO REAL DE ENERGIA DE ENLACE EN TANTALO NEUTRO):",
        "    [AT : 46 e-]  K+L+M (1s..3d)    = 28 e-  <->  Pentateuco(5) + Historicos(16) + Sapienciales(7)",
        "                  4s^2 4p^6 4d^10   = 18 e-  <->  Profetas mayores y menores (18)",
        "    ----------------------------------------------------------------------------------------------",
        "    [NT : 27 e-]  5s^2 5p^6         =  8 e-  <->  Epistolas Catolicas(7) + Apocalipsis(1)",
        "                  4f^14 (lantanida) = 14 e-  <->  Corpus Paulino + Hebreos (14)",
        "                  6s^2 5d^3 (val.)  =  5 e-  <->  Evangelios(4) + Hechos(1) [5d^3: ↑ ↑ ↑ Hund]",
        "",
        "-" * 104,
        f"{'Z':>2} {'Sub':<3} {'(n,l,ml,ms)':<14} {'Cod':<3} {'AT/NT':<5} {'Libro (ES)':<23} {'Cap':>3} {'Vers':>4} {'Palab':>6}  {'SHA-256 del libro (Vulgata)'}",
        "-" * 104,
    ]

    prev_sub = None
    for r in rows:
        if r["z_electron"] == 47:
            txt_lines.append("=" * 104)
            txt_lines.append("  FRONTERA ELECTRONICA 4d^10 (46 e-, >200 eV)  --->  5s^2 (47..73, <80 eV)  ::  AT -> NT")
            txt_lines.append("=" * 104)
        elif prev_sub is not None and r["subcapa"] != prev_sub:
            txt_lines.append("-" * 104)
        prev_sub = r["subcapa"]

        qstr = f"({r['n']},{r['l']},{r['m_l']:+d},{r['m_s']})"
        txt_lines.append(
            f"{r['z_electron']:2d} {r['subcapa']:<3} {qstr:<14} {r['codigo_vpl']:<3} "
            f"{r['testamento']:<5} {r['libro_es']:<23} {r['capitulos']:3d} {r['versiculos']:4d} "
            f"{r['palabras']:6d}  {r['sha256_libro']}"
        )

    txt_lines.extend([
        "-" * 104,
        "",
        "  SELLOS CUANTICO-CRIPTOGRAFICOS DE LOS 73 ELECTRONES (SHA-256 = hojas del Arbol de Merkle):",
        "-" * 104,
    ])
    for r in rows:
        txt_lines.append(
            f"  e-{r['z_electron']:02d} [{r['subcapa']:>2s} {r['m_s']}] {r['codigo_vpl']} "
            f"({r['versiculos']:4d} v.) :: {r['sha256_electron']}"
        )

    txt_lines.extend([
        "-" * 104,
        f"  RAIZ DE MERKLE DEL NUCLEO 181-Ta (32 bytes): {nucleus_hex}",
        "=" * 104,
        "",
    ])

    txt_path = out_dir / "ta73_atom.txt"
    txt_path.write_text("\n".join(txt_lines), encoding="utf-8", newline="\n")

    return {
        "src_sha256": src_sha256,
        "nucleus_merkle": nucleus_hex,
        "tot_chapters": tot_chapters,
        "tot_verses": tot_verses,
        "tot_words": tot_words,
        "tot_bytes": tot_bytes,
        "hashes": {
            "ta73_dataset.csv": sha256_file(csv_path),
            "ta73_atom.txt": sha256_file(txt_path),
            "ta73_atom.bin": sha256_file(bin_path),
        },
        "rows": rows,
    }


def verify_existing(vpl_path: Path, base_dir: Path) -> None:
    tmp_dir = base_dir / ".ta73_verify_tmp"
    tmp_dir.mkdir(exist_ok=True)
    try:
        res = build_ta73(vpl_path, tmp_dir)
        ok = True
        for name, h_new in res["hashes"].items():
            existing = base_dir / name
            if not existing.exists():
                print(f"[FALTA] {name}")
                ok = False
                continue
            h_old = sha256_file(existing)
            status = "OK" if h_old == h_new else "DIFERENTE"
            if h_old != h_new:
                ok = False
            print(f"  [{status:9s}] {name:18s}  {h_new}")
        if not ok:
            sys.exit(1)
        print(f"\nVerificacion bit a bit superada. Nucleo Merkle 181-Ta:\n  {res['nucleus_merkle']}")
    finally:
        for f in tmp_dir.iterdir():
            f.unlink()
        tmp_dir.rmdir()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compila y verifica la Vulgata Clementina (VPL) en el atomo 181-Ta (Z=73)."
    )
    parser.add_argument("vpl", type=Path, help="Ruta a latVUC_vpl.txt (eBible.org, Dominio Publico).")
    parser.add_argument("--verify", action="store_true", help="Verifica los archivos generados bit a bit sin sobrescribirlos.")
    ns = parser.parse_args()

    if not ns.vpl.exists():
        sys.exit(f"Error: no se encontro {ns.vpl}")

    base_dir = Path(__file__).resolve().parent
    if ns.verify:
        verify_existing(ns.vpl, base_dir)
        return

    res = build_ta73(ns.vpl, base_dir)
    print("Ta73 compilado y verificado (cero dependencias externas):")
    print(f"  - Vulgata fuente : {res['tot_chapters']} capitulos | {res['tot_verses']} versiculos | {res['tot_words']} palabras | {res['tot_bytes']} B")
    print(f"  - Atomo 181-Ta   : 73 electrones (46 nucleo AT + 27 exteriores NT) | Pauli + Hund [OK]")
    print(f"  - Nucleo Merkle  : {res['nucleus_merkle']}")
    print("\nHuellas SHA-256 de los artefactos:")
    for name, h in res["hashes"].items():
        sz = (base_dir / name).stat().st_size
        print(f"  {name:18s} ({sz:6d} B)  {h}")


if __name__ == "__main__":
    main()
