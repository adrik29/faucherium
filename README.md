# Faucherium

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22115566.svg)](https://doi.org/10.5281/zenodo.22115566)

**Distributional checklists of Opiliones for the countries and states of the world.**

Faucherium is a living, continuously updated edition of the country-level
harvestman checklists of **Kury, Kury & Ramos-Oliveira (2024)**
([Zootaxa 5515(1): 1–162](https://www.mapress.com/zt/)), which cover every
country of the world. Where the 2024 article is a fixed snapshot, Faucherium
tracks the **World Catalogue of Opiliones (WCO)**: as the catalogue is revised,
the per-country and per-state lists update here.

Beyond the checklists, it provides a heraldic **emblem ("shield")** for each
area and a **faunal similarity dendrogram** that groups regions by shared
species composition — without being told what a continent is, Wallace's
biogeographic regions emerge on their own.

🔗 **Live site:** https://wcolite.com/faucherium/

---

## How it works

Faucherium has **no data of its own** — it is a *view* of the WCO. The data
chain, each arrow a manual step:

```
WCO (Word .docx)
   │  tabulated over time into
   ▼
TaxonWorks  ──[ Ian's WcoPipeline pulls from the TW API ]──►  zlist.html / zcount
   │  build_checkdrik.py reads zlist + small-shields/
   ▼
checkdrik.json  ──►  index.html  (the page you see)
```

A number wrong on the page means the error is upstream, in the zlist and
ultimately in the WCO — not in the page itself.

The **relevant-checklists** layer (the references shown on each area card)
lives in `faucherium_refs.json`, curated by hand from the author's own
published lists. Every area shows, as a universal baseline, the worldwide
coverage of Kury et al. (2024); area-specific checklists are added on top
where they exist.

---

## Repository contents

| File / folder            | What it is                                                        |
|--------------------------|-------------------------------------------------------------------|
| `index.html`             | The application (interface, logic, styling — single file).        |
| `dendro.html`            | The faunal similarity dendrogram view.                            |
| `checkdrik.json`         | Generated data: counts, endemics, reconciliation, shield versions.|
| `faucherium_refs.json`   | Curated per-area relevant-checklist references.                   |
| `small-shields/`         | Area emblems used by the page (named by ISO code, e.g. `BR-RJ.png`).|
| `shields/`               | Original high-resolution emblems.                                 |
| `build_checkdrik.py`     | Build tool: reads the zlist, produces `checkdrik.json`.           |
| `LICENSE`                | CC BY 4.0.                                                        |
| `CITATION.cff`           | Machine-readable citation metadata.                              |

> The `small-shields/feitos/` subfolder (working drafts) is intentionally
> **not** part of the package and is excluded via `.gitignore`.

---

## Rebuilding the data

The page only reads `checkdrik.json`. To regenerate it after the WCO /
TaxonWorks has been updated and a fresh `zlist.html` produced by the
WcoPipeline:

```bash
# run FROM the faucherium folder (the script finds small-shields/ relatively)
cd path/to/faucherium
python build_checkdrik.py path/to/zlist.html checkdrik.json
```

Then upload the regenerated `checkdrik.json` together with `index.html`.
The build tool, the `zlist.html` and the shield folders are bench tools —
only `checkdrik.json` + `index.html` need to reach the server.

**Important:** run the command *from inside* the faucherium folder. The
input `zlist.html` is given by full path, but the output and the
`small-shields/` lookup are relative — running from elsewhere leaves the
shield versions empty and breaks the emblem cache.

---

## The shields

The circular emblems were created by the author as visual mnemonic aids,
drawn from public-domain national and regional symbols (flags, coats of
arms, seals). They are original stylized works — **not** reproductions of
any official emblem — and carry no official, political or heraldic
authority. Their choice is practical and aesthetic and should not be read
as a statement on the status, boundaries or symbols of any territory.

---

## License

This work is licensed under a
[Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
You may share and adapt it, including commercially, **provided you give
appropriate credit**.

## How to cite

> Kury, A.B., Kury, I.S. & Ramos-Oliveira, A.B. (2026) *Faucherium 1.0:
> distributional checklists of Opiliones for the countries and states of the
> world.* Museu Nacional/UFRJ, Rio de Janeiro.
> https://doi.org/10.5281/zenodo.22115566

Underlying taxonomy and distributions derive from the **World Catalogue of
Opiliones (WCO)**. Support: CNPq and FAPERJ.
