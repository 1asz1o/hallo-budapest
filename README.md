# Hallo, Budapest! A GIS database and webGIS of the Budapest telephone directories (1906–1950)

**DOI:** [10.5281/zenodo.24391859](https://doi.org/10.5281/zenodo.24391859) · **Version:** 1.0.0 · **Author:** László Ferenczi (Charles University, Prague; ORCID [0009-0000-0341-1997](https://orcid.org/0009-0000-0341-1997)) · **Funding:** Charles University, PRIMUS/24/SSH/012

The alphabetical sections of seven Budapest telephone directories (November 1906, 1917, May 1929, May 1936, March 1948, December 1949, December 1950) and the 1929 classified directory, processed into a GIS database and an interactive webGIS browser (Hungarian, English, French, German) for urban-topographic and social-historical research.

## Contents
This repository holds the website, code and documentation. The full research tables (CSV) are in the Zenodo record (DOI above).

| Folder / file | Content |
|---|---|
| `index.html`, `en/`, `fr/`, `de/`, `data/`, `img/`, `docs/`, `vendor/` | the webGIS browser (static HTML + JSON; Hungarian at the root, English/French/German in subfolders); run locally with `python3 -m http.server` in the repository root |
| *(Zenodo only)* `tablak/terkepi_tetelek_<year>.csv` | mapped entries per volume: ID, name, occupation/type, historical address, phone number, sector, coordinates (WGS84), house-number precision, 1929 street segment, present-day street and address |
| *(Zenodo only)* `tablak/teljes_tetelek_<year>.csv` | all entries of the volume (including unmapped ones), with street-name correction and geocoding fields; for 1929 also the raw OCR line and the link to the classified directory |
| *(Zenodo only)* `szaknevsor_1929/` | 1929 classified directory: headings, entries, 500 m functional zone types |
| `konkordancia/` | street-name corrections (manual table, per-volume topographic corrections), renaming concordance, language-correction dictionary |
| `kod/` | processing code (Python, JavaScript), file names prefixed with step numbers |
| `FOLYAMAT.md` | process description, software background, fixed rules, decision log (in Hungarian) |
| `LICENSE`, `LICENSE-DATA.md` | code: MIT; data, figures, texts: CC BY 4.0; OpenStreetMap-derived data: ODbL |

CSV files are UTF-8 (with BOM), semicolon-separated; coordinates in WGS84 (EPSG:4326). Column names and contents are in Hungarian (e.g. *nev* = name, *jelleg* = occupation/type, *cim* = address, *hivoszam* = phone number, *agazat* = sector, *utca_mai* = present-day street).

## Notes
- The data were produced by OCR; despite repeated cleaning, reading errors remain. Corrections can be suggested on the website; approved corrections will be included in later versions.
- Rights in the source documents remain with the holding institutions: Metropolitan Ervin Szabó Library, Budapest Collection (FSZEK BEA), and Hungaricana. Access links for each volume are on the website's “Processed sources” tab.
- Item-level personal data from notarial deeds and the 1933 Budapest real-estate directory are not included; the website shows only aggregates.

## Citation
Ferenczi, László (2026): *Hallo, Budapest! A GIS database and webGIS of the Budapest telephone directories (1906–1950) – dataset, code and website* (1.0.0). Zenodo. https://doi.org/10.5281/zenodo.24391859

---
**Magyarul:** a budapesti telefonkönyvek (1906–1950) térinformatikai feldolgozása – adatkészlet, kód és webGIS. A honlap, a táblák és a folyamatleírás elsődleges nyelve a magyar.
