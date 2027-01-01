# Hallo, Budapest! A GIS database and webGIS of the Budapest telephone directories (1906–1950)

**DOI:** [10.5281/zenodo.24391859](https://doi.org/10.5281/zenodo.24391859) · **Version:** 2.0.0 (2027-01-01) · **Author:** László Ferenczi (Charles University, Prague; ORCID [0009-0000-0341-1997](https://orcid.org/0009-0000-0341-1997)) · **Funding:** Charles University, PRIMUS/24/SSH/012

**Website:** [1asz1o.github.io/hallo-budapest](https://1asz1o.github.io/hallo-budapest/) (this repository, GitHub Pages) · [claude.ai version](https://claude.ai/artifact/CJsjRdnTcQMfUvbE998G1o) (with correction log and the optional AI interpretation module)

Budapest telephone directories (alphabetical sections 1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950; classified directories 1917–1949), processed into a GIS database and an interactive webGIS browser (Hungarian, English, French, German) for urban-topographic and social-historical research. Further sources are linked to the directory entries: real-estate directories (1926, 1931, 1933, 1938, 1942), notarial company records (1920–1944), company registers, criminal case files of the Budapest City Archives, and historical base maps.

## The website
| Menu item | Content |
|---|---|
| Map and search | subscribers, sectors, street character, in every directory year |
| History of technology | phone numbers, exchanges, automation |
| House ownership; Changes | owners, rental income, residents; 1926 → 1931 → 1933 → 1938 → 1942 |
| Industrial topography | classified directories 1917–1949: zones in three representations |
| Changes | comparison of any two years |
| Company stock; Changes; Company networks | company sites 1906–1950 by year; year pairs and notarial records; cross-section 1925–1935: signatories, companies, houses |
| Map of defendants | political trials, press trials, people's courts |
| Crisis phenomena | nine turning points, 1914–1950 |
| Base maps | switching and comparing historical base maps |
| Processed sources and literature; Method and licence | volumes, archival material, literature; processing, data protection, citation |

## Contents of this repository
| Folder / file | Content |
|---|---|
| `index.html`, `en/`, `fr/`, `de/`, `data/`, `img/`, `docs/`, `vendor/`, `fonts/`, `eletkepek.js`, `fortepan.js` | the webGIS browser (static HTML + JSON; Hungarian at the root, English/French/German in subfolders); run locally with `python3 -m http.server` in the repository root |
| `data/db_panelszoveg.json`, `data/db_jovahagyott.json` | read-only copies of the panel texts saved by the author and of the approved corrections, which the claude.ai version keeps in its database |
| `konkordancia/` | street-name corrections (manual table, per-volume topographic corrections), renaming concordance, language-correction dictionary |
| `kod/` | processing and website code (Python, JavaScript, Jupyter notebooks without outputs); file and folder names carry the step numbers of `FOLYAMAT.md` |
| `FOLYAMAT.md` | process description, software background, fixed rules, decision log (in Hungarian) |
| *(Zenodo only)* `tablak/` | the website's data layers as CSV tables (directory entries per year, companies, defendants' map, clusters, districts, streets); list and columns in `tablak/TABLAK.md` |
| `LICENSE`, `LICENSE-DATA.md` | code: MIT; data, figures, texts: CC BY 4.0; OpenStreetMap-derived data: ODbL |

CSV files are UTF-8 (with BOM), semicolon-separated; coordinates in WGS84 (EPSG:4326). Column names and contents are in Hungarian (e.g. *nev* = name, *jelleg* = occupation/type, *cim* = address, *hivoszam* = phone number, *agazat* = sector, *utca_mai* = present-day street).

## Differences between the two website versions
- Corrections: on claude.ai a suggestion is saved in the site's correction log; on GitHub Pages the "I see an error" form offers a pre-filled e-mail or a GitHub issue (GitHub account needed).
- The AI interpretation module works only on claude.ai.
- External tile maps (OSM, WMS) load only on GitHub Pages.

## Notes
- The data were produced by OCR; despite repeated cleaning, reading errors remain. Corrections can be suggested on the website; approved corrections are included in later versions.
- Rights in the source documents remain with the holding institutions (Metropolitan Ervin Szabó Library, Budapest Collection – FSZEK BEA; Hungaricana; Budapest City Archives – BFL). Access links for each volume are on the website's "Processed sources" tab.
- Personal names from archival sources appear only where the person is identified with at least 0.95 certainty in a public telephone directory, and then in the directory's spelling; no place of residence is shown for them. Owner names are masked in the extracts from the real-estate directories.
- If an entry concerns a living person, or a descendant asks for an entry to be hidden, please open an issue in this repository; the entry will be hidden in the next update.

## Citation
Ferenczi, László (2027): *Hallo, Budapest! A GIS database and webGIS of the Budapest telephone directories (1906–1950) – dataset, code and website* (2.0.0). Zenodo. https://doi.org/10.5281/zenodo.24391859

---
**Magyarul:** a budapesti telefonkönyvek (1906–1950) térinformatikai feldolgozása – adatkészlet, kód és webGIS. A honlap, a táblák és a folyamatleírás elsődleges nyelve a magyar.
