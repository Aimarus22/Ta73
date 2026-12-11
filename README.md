# Ta73 — *Biblia Sacra Vulgata* in Atomo Tantali ($^{181}\text{Ta}$, $Z = 73$)

* **Autor:** Aimar Rollán-González | Unaffiliated Tinkerer & Transmedia Artist
* **GitHub:** https://github.com/Aimarus22
* **Disponibilidad:** https://github.com/Aimarus22/Ta73
* **Fecha:** Dic 2026

**Abstract:**
Compresión criptográfica unidireccional de los **73 libros** de la *Biblia Vulgata Clementina* (1598, Dominio Público, `35.809` versículos, `612.456` palabras, `4.378.121` bytes) en los **73 electrones** del átomo neutro de Tántalo ($^{181}\text{Ta}$, $Z = 73$). Cada libro ocupa una cuaterna cuántica $(n, \ell, m_\ell, m_s)$ estrictamente única por el principio de exclusión de Pauli y la regla de Hund, sellada mediante `SHA-256` y colapsada en un núcleo de árbol de Merkle de 32 bytes (`2.368 bytes` totales). Cero teología, cero dependencias externas, verificable al bit en Python 3 / Termux.

**Keywords:** Clementine Vulgate, Conceptual Art, Oddities, Human in the Loop Creation, New Media Art

> *Tántalo tiene el agua a la altura del mentón y el fruto al alcance de la mano, pero jamás puede beber ni comer.  
> Aquí yace toda la Vulgata Clementina —4,38 MB de latín— sellada en 2.368 bytes irreversibles: verificable al bit, imposible de leer de vuelta.*

---

## Por qué el átomo de Tántalo ($^{181}\text{Ta}$, $Z = 73$)

En 1802, el químico sueco Anders Ekeberg bautizó el elemento 73 como **Tántalo** porque el metal es prácticamente inmune al ataque de los ácidos (rodeado de ácido sin poder absorberlo, como el rey mítico rodeado de agua). Su número atómico $Z = 73$, su estado fundamental $[\text{Xe}]\,4f^{14}\,5d^3\,6s^2$ (término $^4F_{3/2}$) y sus **energías reales de enlace electrónico** producen una biyección natural, sin ningún ajuste forzado, con la estructura histórica del canon de Trento ($46 + 27 = 73$):

| Región física en $^{181}\text{Ta}$ | Subcapas (orden de energía de enlace) | Electrones | Estrato canónico (Vulgata Clementina) | Versículos |
| :--- | :--- | :---: | :--- | :---: |
| **Núcleo profundo** ($>1{,}7\text{ keV}$) | $K+L+M$ ($1s^2\,2s^2\,2p^6\,3s^2\,3p^6\,3d^{10}$) | **28** | Pentateuco (5) + Históricos (16) + Sapienciales (7) | `21.982` |
| **Núcleo intermedio** ($226$–$563\text{ eV}$) | $4s^2\,4p^6\,4d^{10}$ | **18** | Profetas mayores y menores (18) | `5.876` |
| **Total núcleo interno** | **$1s \dots 4d^{10}$ ($>200\text{ eV}$)** | **46** | **Antiguo Testamento (46 libros)** | **`27.858`** |
| **Subvalencia** ($33$–$70\text{ eV}$) | $5s^2\,5p^6$ | **8** | Epístolas Católicas (7) + Apocalipsis (1) | `836` |
| **Capa lantánida** ($22$–$24\text{ eV}$) | $4f^{14}$ (apantallada) | **14** | Corpus Paulino + Hebreos (14) | `2.334` |
| **Banda de valencia** ($<10\text{ eV}$) | $6s^2\,5d^3$ ($3$ espines desapareados $\uparrow\uparrow\uparrow$) | **5** | Evangelios (4) + Hechos de los Apóstoles (1) | `4.781` |
| **Total capas exteriores** | **$5s\,5p\,4f\,6s\,5d$ ($<80\text{ eV}$)** | **27** | **Nuevo Testamento (27 libros)** | **`7.951`** |
| **Átomo neutro $^{181}\text{Ta}$** | **14 subcapas · Pauli + Hund** | **73** | **Canon completo (73 libros)** | **`35.809`** |

* **Principio de exclusión de Pauli:** ningún par de libros comparte la misma cuaterna cuántica $(n, \ell, m_\ell, m_s)$.
* **Regla de Hund en la banda de valencia ($5d^3$):** los tres electrones más reactivos del metal ($m_\ell = -2, -1, 0$) tienen espines paralelos ($m_s = +1/2$, $S = 3/2$).
* **Anomalía curiosa en los datos reales:** el libro de *Joel* (`JOE`, electrón `36`, subcapa `4p`) cuenta exactamente con **`73` versículos**.

---

## La Maldición de Tántalo

Este repositorio **no incluye** el archivo de texto de la Vulgata (`latVUC_vpl.txt`). Esa ausencia es deliberada: únicamente se conservan el dataset métrico (`ta73_dataset.csv`), el volcado legible (`ta73_atom.txt`) y el artefacto binario (`ta73_atom.bin`, exactamente **`2.368` bytes** = factor de compresión **`1.848,9:1`**).

1. **Huella de cada libro (`sha256_libro`):** `SHA-256` del bloque completo de líneas VPL (`CODIGO CAP:VERS texto`) del libro en UTF-8 con saltos de línea `LF`.
2. **Sello cuántico-criptográfico de cada electrón (`sha256_electron`):**
   ```text
   SHA-256("Ta73|z=<01..73>|sub=<subcapa>|n=<n>|l=<l>|ml=<+m_l>|ms=<m_s>|code=<VPL>|ch=<cap>|vs=<vers>|w=<pal>|sha256_libro=<hex>")
   ```
3. **Núcleo de Merkle (`181-Ta`):** árbol binario `SHA-256` sobre los 73 electrones con separación de dominio (`0x00 || hoja`, `0x01 || izq || der`, duplicando el último nodo en niveles impares):
   ```text
   cd8a2422c41621dd9888fed86572d9a12d44d4c641f5cd02553dddf5786ceb00
   ```
4. **Artefacto binario (`ta73_atom.bin`):** `32 bytes` (raíz Merkle del núcleo) + `73 × 32 = 2.336 bytes` (los 73 electrones en orden $z = 1 \dots 73$) = **`2.368 bytes`**.

---

## Codebook de `ta73_dataset.csv` (`73` filas × `20` columnas, FAIR UTF-8)

| Columna | Tipo | Descripción |
| :--- | :---: | :--- |
| `z_electron` | `int` | Índice electrónico (`1`–`73`) en orden físico de energía de enlace. |
| `capa` | `str` | Capa principal (`K`, `L`, `M`, `N`, `O`, `P`). |
| `subcapa` | `str` | Subcapa orbital (`1s`, `2s`, `2p`, …, `4f`, `6s`, `5d`). |
| `n`, `l`, `m_l`, `m_s` | `int/str` | Cuaterna cuántica única del electrón (exclusión de Pauli + Hund). |
| `region_fisica` | `str` | Estrato físico del átomo (`Núcleo profundo`, `Subvalencia`, `Valencia`, etc.). |
| `energia_enlace_aprox` | `str` | Orden de magnitud experimental de la energía de enlace en Ta neutro (eV). |
| `codigo_vpl` | `str` | Código estándar de 3 caracteres en `latVUC_vpl.txt` (`GEN`–`REV`). |
| `libro_latin` | `str` | Denominación latina tradicional de la Vulgata Clementina. |
| `libro_es` | `str` | Denominación en español. |
| `testamento` | `str` | `AT` (`z = 1..46`) o `NT` (`z = 47..73`). |
| `seccion` | `str` | Agrupación canónica (7 secciones). |
| `capitulos` | `int` | Número exacto de capítulos medido en `latVUC_vpl.txt` (suma: `1.334`). |
| `versiculos` | `int` | Número exacto de versículos medido en `latVUC_vpl.txt` (suma: `35.809`). |
| `palabras` | `int` | Número exacto de palabras separadas por espacio (suma: `612.456`). |
| `bytes_utf8` | `int` | Tamaño en bytes UTF-8 (LF) del libro VPL (suma: `4.378.121`). |
| `sha256_libro` | `str` | Digest `SHA-256` hexadecimal (64 chars) del texto latino íntegro del libro. |
| `sha256_electron` | `str` | Digest `SHA-256` del enlace cuántico-textual (hoja del árbol de Merkle). |

---

## Reproducción y auditoría bit a bit

Requiere únicamente **Python 3.10+** (biblioteca estándar, cero paquetes externos) y el archivo de dominio público `latVUC_vpl.txt` (*Bibbia Vulgata Clementina 1598*, eBible.org, `latVUC_vpl.zip`).

```bash
# 1. Comprobar que tu copia local de la Vulgata coincide con la fuente auditada
sha256sum latVUC_vpl.txt
# Esperado: 41de172765e2209386d273d352695df54dc2ac85a8ce522fd807f52f6e3fc398

# 2. Verificar bit a bit el atomo de Tantalo sin sobrescribir archivos
python3 build_ta73.py latVUC_vpl.txt --verify

# 3. O regenerar todos los artefactos desde cero
python3 build_ta73.py latVUC_vpl.txt
```

**Huellas `SHA-256` verificadas:**
* `latVUC_vpl.txt` *(fuente externa PD, no incluida)*: `41de172765e2209386d273d352695df54dc2ac85a8ce522fd807f52f6e3fc398`
* `ta73_dataset.csv`: `6d577a847b3eca28ffa509ce68c4691f0352c9dffcc31b32285c186f422af4cb`
* `ta73_atom.txt`: `8d3cc039366e3b6c6a31defc7eaf62dd0b65daa0645abd73c5c72eed63a1ee3a`
* `ta73_atom.bin` (`2.368` B): `4c8cd1c1e3ed33ae711b02d5e2ca5ca6185ffd51b3806d46e0c8df05899b94d4`
* `ta73_diagram.png`: `84e31bb00d34dfd4431387ac66508071adf5b3d95619015814f79d3b1b39cd6c`
* **Núcleo Merkle ($^{181}\text{Ta}$):** `cd8a2422c41621dd9888fed86572d9a12d44d4c641f5cd02553dddf5786ceb00`

---

## CRediT (Contributor Roles Taxonomy)

* **Aimar Rollán-González:** Concepto original, arquitectura físico-criptográfica, selección de fuente primaria en dominio público, financiación (pago de tarifa de datos y Gemini Pro), validación y dirección estética.

## Agradecimientos

* A eBible.org y al dominio público de la *Vulgata Clementina* (1598): por mantener el texto latino accesible en texto plano limpio (`VPL`).
* A una LLM (Gemini): por el desarrollo del compilador determinista en Python y la aceleración en la redacción de este readme.
* A Termux: por convertir un teléfono de bolsillo en acelerador de verificación criptográfica.
* A Scio de San Miguel y a la hija de Ibarra, pues gracias a ellos tengo una colección magnífica de biblias del siglo XVIII en mi estantería. No las he leído pero me gusta su olor a lignina y le da caché a mí biblioteca. Y a Todocolección, donde las conseguí en subasta.
* A mi profesor de Química en la UPV (Licenciatura en Física). Su asignatura fue la única que aprobé aquel año de partidas de mus en la cafetería. Me aprendí la tabla periódica en el autobús con un relato mnemotécnico, pero de ahí no pasé; de ahí pasé a la FP de Química Ambiental, eso sí. Se me dio mejor, no había cafetería.

## Licencias

* `MIT`, para el código fuente (`build_ta73.py`).
* `CC0 1.0`, para los datos y el átomo binario (`ta73_dataset.csv`, `ta73_atom.bin`).
* `CC-BY 4.0`, para la documentación y el volcado legible (`README.md`, `ta73_atom.txt`).
* `CC-BY-NC-ND 4.0`, para el haiku final.

## Haiku: Ta Biblia

> Luz agua y barro,
> setenta y tres canónicos;
> higo maduro.
