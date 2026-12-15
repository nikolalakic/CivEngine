# CivEngine
Softver za dimenzionisanje elemenata konstrukcije i kreiranje izveštaja u Word-u i LaTeX-u.

Dokumentacija i GUI je vajbkodovan uz pomoć Claude-a. Proračun je testiran na rešenim primerima sa vežbi na Građevinskom fakultetu u Beogradu.


## Pokretanje programa

Potrebni su [Git](https://git-scm.com/) i [uv](https://docs.astral.sh/uv/getting-started/installation/). Program koristi Python 3.13 ili noviji; ako ga nema na računaru, uv ga sam preuzima.

```bash
git clone https://github.com/nikolalakic/CivEngine.git
cd CivEngine
uv run main.py
```

Pri prvom pokretanju uv pravi virtuelno okruženje i instalira potrebne pakete, pa ono traje duže. Svaki sledeći put dovoljno je u folderu `CivEngine` pokrenuti `uv run main.py`.

Bez uv-a, u istom folderu (na Windows-u se okruženje aktivira sa `.venv\Scripts\activate`):

```bash
python -m venv .venv
source .venv/bin/activate
pip install jinja2 matplotlib numpy openpyxl pandas pypandoc-binary pyqt6
python main.py
```

Za izveštaje u PDF formatu potreban je i `pdflatex` ([TeX Live](https://tug.org/texlive/) ili [MiKTeX](https://miktex.org/)). Za Word i LibreOffice izveštaje nije potrebna dodatna instalacija.

## Dokumentacija

Teorijska osnova, formule po Evrokodu i opis rada svake funkcije programa nalaze se u folderu [`docs/`](docs/README.md):

- [Dijagram interakcije](docs/dijagram_interakcije.md)
- [Moment nosivosti preseka](docs/moment_nosivosti.md)
- [Složeno savijanje](docs/slozeno_savijanje.md)
- [Smicanje](docs/smicanje.md)
- [Utezanje stuba](docs/utezanje_stuba.md)
- [Utezanje zida](docs/utezanje_zida.md)
- [Potporni zid](docs/potporni_zid.md)
- [Izveštaji (PDF / Word / LibreOffice / LaTeX)](docs/izvestaji.md)
