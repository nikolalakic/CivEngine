"""Potporni zid sa širokom petom (Rankinova teorija), EN 1997-1, projektni pristup 2.

Proračun je prenet iz skripte Scripts/RetainingWall2.py: kontrola napona u
temeljnoj spojnici, preturanja i klizanja, i armatura zida u uklještenju.
Razlike u odnosu na skriptu su navedene u docs/potporni_zid.md.

Sve sile su po dužnom metru zida. Moment oko težišta temeljne spojnice T je
pozitivan kada deluje u smeru preturanja (ka prednjoj ivici O).
"""
import math

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QGroupBox,
                             QLineEdit, QPushButton, QMessageBox, QDialog, QTextEdit)

from GUI.ConcreteElementsWindows.section_drawings import RetainingWallDrawing
from GUI.ConcreteElementsWindows.docs_link import DocsLink
from GUI.ConcreteElementsWindows.report_buttons import ReportButtons

GAMA_W = 9.807  # zapreminska težina vode [kN/m³]


class PotporniZid:
    """Dimenzije u [m], uglovi u [°], zapreminske težine u [kN/m³], naponi i q u [kPa].

    b = 0 znači zid konstantne debljine (b = ts); hw1 = 0 znači da nema podzemne vode.
    """

    # Parcijalni koeficijenti (kao u skripti)
    gama_g, gama_q, gama_g_fav = 1.35, 1.5, 1.0                    # STR/GEO
    gama_g_stb, gama_g_dstb, gama_q_stb, gama_q_dstb = 0.9, 1.1, 0.0, 1.5  # EQU
    gama_fi_stb = 1.25                                             # EQU, na tan(φ)
    gama_rh = 1.1                                                  # klizanje
    fyd = 434.8    # [MPa]
    d1 = 0.05      # [m]

    def __init__(self, h, tb, ts, b, bt, B, Df, beta, hw1, gama_k1, fi_k1, gama_k1w,
                 gama_k2, fi_k2, c, k_c, sigma_Rd, q, gama_c):
        self.h, self.tb, self.ts, self.bt, self.B_uneto, self.Df = h, tb, ts, bt, B, Df
        self.b = b if b > 0 else ts
        self.beta_deg, self.hw1 = beta, hw1
        self.gama_k1, self.fi_k1, self.gama_k1w = gama_k1, fi_k1, gama_k1w
        self.gama_k2, self.fi_k2, self.c, self.k_c = gama_k2, fi_k2, c, k_c
        self.sigma_Rd, self.q, self.gama_c = sigma_Rd, q, gama_c

        self.H = h + tb
        self.hw2 = self.H - hw1
        self.beta = math.radians(beta)
        self.voda = hw1 > 0
        self.kos = self.b > ts          # kosa zadnja strana zida
        self.nagib = beta > 0           # nagnut teren
        self._proveri()
        # Deo zasipa iznad nivoa vode, a iznad stope
        self.hs = self.hw2 if self.voda else h
        self.tan_a = (self.b - ts) / h
        self.alfa_deg = math.degrees(math.atan(self.tan_a))
        self.gama_prim = gama_k1w - GAMA_W

    def _proveri(self):
        if min(self.h, self.tb, self.ts, self.B_uneto) <= 0 or self.bt < 0:
            raise ValueError('Dimenzije h, tb, ts i B moraju biti veće od nule, a bt ne sme biti negativno.')
        if self.b < self.ts:
            raise ValueError('Debljina zida u dnu b ne sme biti manja od ts (b = 0 za konstantnu debljinu).')
        if self.ts <= self.d1:
            raise ValueError('Debljina zida ts mora biti veća od 5 cm.')
        if self.Df < self.tb:
            raise ValueError('Dubina fundiranja Df ne sme biti manja od visine stope tb.')
        if self.voda and not self.tb <= self.hw1 <= self.H:
            raise ValueError('Nivo vode hw1 mora biti 0 (nema vode) ili između tb i H = h + tb.')
        if self.voda and self.gama_k1w <= GAMA_W:
            raise ValueError('Zapreminska težina zasićenog tla γk1,w mora biti veća od 9.807 kN/m³.')
        if not 0 < self.fi_k1 < 90 or not 0 <= self.fi_k2 < 90:
            raise ValueError('Uglovi unutrašnjeg trenja moraju biti između 0° i 90°.')
        if min(self.gama_k1, self.gama_k2, self.gama_c, self.sigma_Rd) <= 0:
            raise ValueError('Zapreminske težine i σRd moraju biti veći od nule.')
        if min(self.c, self.k_c, self.q, self.hw1) < 0:
            raise ValueError('Kohezija, koeficijent kohezije, q i hw1 ne smeju biti negativni.')
        fi_stb = math.degrees(math.atan(math.tan(math.radians(self.fi_k1)) / self.gama_fi_stb))
        if not 0 <= self.beta_deg < fi_stb:
            raise ValueError(f'Nagib terena β mora biti između 0° i redukovanog ugla trenja φd,stb = {fi_stb:.2f}°.')

    # --- pritisak tla ------------------------------------------------------
    def Ka(self, fi):
        """Rankinov koeficijent aktivnog pritiska; fi u radijanima."""
        cb = math.cos(self.beta)
        koren = math.sqrt(math.sin(fi) ** 2 - math.sin(self.beta) ** 2)
        return (cb - koren) / (cb + koren)

    def _pritisci(self, Ka):
        """Sile pod uglom β na vertikalnu ravan kroz kraj pete, visine Hu."""
        cb = math.cos(self.beta)
        h2 = self.hw2 + self.w * math.tan(self.beta)       # visina iznad nivoa vode
        return dict(
            Hg1=self.gama_k1 * h2 ** 2 * Ka * cb / 2,
            Hg2=self.gama_k1 * h2 * Ka * cb * self.hw1,
            Hg3=self.gama_prim * self.hw1 ** 2 * Ka * cb / 2 if self.voda else 0.0,
            Hq=self.q * Ka * self.Hu * cb)

    # --- koraci ------------------------------------------------------------
    def _sirina(self):
        self.fi_1 = math.radians(self.fi_k1)
        self.bh_min = self.h * math.tan(math.pi / 4 - self.fi_1 / 2)
        self.bh_geom = round(self.B_uneto - self.b - self.bt, 6)
        self.B_povecano = self.bh_min > self.bh_geom
        self.bh = math.ceil(round(self.bh_min * 10, 6)) / 10 if self.B_povecano else self.bh_geom
        self.B = self.bh + self.b + self.bt
        self.w = self.B - self.bt - self.ts                # širina tla (i q) iza vrha zida
        self.Hu = self.H + self.w * math.tan(self.beta)
        self.h2 = self.hw2 + self.w * math.tan(self.beta)

    def _tezine(self):
        x0 = self.bt + self.ts
        a, hs, B = self.tan_a, self.hs, self.B
        hv = self.hw1 - self.tb if self.voda else 0.0      # potopljeni zasip iznad stope
        # (oznaka, opis, sila, krak oko prednje ivice O)
        self.tezine = [dict(ime=i, opis=o, G=G, x=x) for i, o, G, x in (
            ('G_{c1}', 'zid', self.h * self.ts * self.gama_c, self.bt + self.ts / 2),
            ('G_{c2}', 'zid, kosi deo', (self.b - self.ts) * self.h / 2 * self.gama_c, x0 + (self.b - self.ts) / 3),
            ('G_{c3}', 'stopa', B * self.tb * self.gama_c, B / 2),
            ('G_{s1}', 'tlo ispred zida', self.bt * (self.Df - self.tb) * self.gama_k2, self.bt / 2),
            ('G_{s2}', 'tlo iznad kosine', a * hs ** 2 / 2 * self.gama_k1, x0 + 2 / 3 * a * hs),
            ('G_{s3}', 'zasip', (self.w - a * hs) * hs * self.gama_k1, (B + x0 + a * hs) / 2),
            ('G_{s4}', 'tlo iznad vrha zida', math.tan(self.beta) * self.w ** 2 / 2 * self.gama_k1, B - self.w / 3),
            ('G_{s5}', 'potopljeno tlo iznad kosine', a * hv ** 2 / 2 * self.gama_k1w, x0 + a * hs + 2 / 3 * a * hv),
            ('G_{s6}', 'potopljeni zasip', self.bh * hv * self.gama_k1w, B - self.bh / 2),
        )]
        self.G = {t['ime'].replace('_{', '').replace('}', ''): t['G'] for t in self.tezine}
        self.sum_G = sum(t['G'] for t in self.tezine)
        self.W2 = self.hw1 * GAMA_W * B / 2                # uzgon, trougao od O ka peti
        self.Hw = self.hw1 ** 2 * GAMA_W / 2
        self.Vq_tlo = self.q * self.w
        self.x_q = x0 + self.w / 2

    def _naponi(self):
        B, sb, cb = self.B, math.sin(self.beta), math.cos(self.beta)
        self.Ka_k = self.Ka(self.fi_1)
        p = self.p = self._pritisci(self.Ka_k)
        self.krak = dict(Hg1=self.hw1 + self.h2 / 3, Hg2=self.hw1 / 2, Hg3=self.hw1 / 3,
                         Hw=self.hw1 / 3, Hq=self.Hu / 2)
        self.sum_Hg = p['Hg1'] + p['Hg2'] + p['Hg3']
        self.Vg = self.sum_Hg * sb + self.sum_G - self.W2
        self.Vq = self.Vq_tlo + p['Hq'] * sb
        self.Hg_h = self.sum_Hg * cb + self.Hw
        self.Hq_h = p['Hq'] * cb
        # Momenti oko T
        for t in self.tezine:
            t['r'] = B / 2 - t['x']
            t['M'] = t['G'] * t['r']
        self.Mg_tezine = sum(t['M'] for t in self.tezine)
        self.Mg_horiz = sum(p[i] * cb * self.krak[i] for i in ('Hg1', 'Hg2', 'Hg3')) + self.Hw * self.krak['Hw']
        self.Mg_vert = self.sum_Hg * sb * B / 2
        self.Mg_uzgon = self.W2 * B / 6
        self.Mg = self.Mg_tezine + self.Mg_horiz - self.Mg_vert + self.Mg_uzgon
        self.r_q = self.x_q - B / 2
        self.Mq = self.Hq_h * self.krak['Hq'] - p['Hq'] * sb * B / 2 - self.Vq_tlo * self.r_q
        self.VEd = self.gama_g * self.Vg + self.gama_q * self.Vq
        self.MEd = self.gama_g * self.Mg + self.gama_q * self.Mq
        self.F, self.W = B, B ** 2 / 6
        self.sigma_max = self.VEd / self.F + self.MEd / self.W
        self.sigma_min = self.VEd / self.F - self.MEd / self.W

    def _preturanje(self):
        B, sb, cb = self.B, math.sin(self.beta), math.cos(self.beta)
        self.fi_stb = math.atan(math.tan(self.fi_1) / self.gama_fi_stb)
        self.fi_stb_deg = math.degrees(self.fi_stb)
        self.Ka_stb = self.Ka(self.fi_stb)
        p = self.p_stb = self._pritisci(self.Ka_stb)
        self.M_tezine_O = sum(t['G'] * t['x'] for t in self.tezine)
        self.sum_Hg_stb = p['Hg1'] + p['Hg2'] + p['Hg3']
        self.Mg_stb = self.M_tezine_O + self.sum_Hg_stb * sb * B
        self.Mq_stb = p['Hq'] * sb * B + self.Vq_tlo * self.x_q
        self.M_stb = self.gama_g_stb * self.Mg_stb + self.gama_q_stb * self.Mq_stb
        self.Mg_dstb = (sum(p[i] * cb * self.krak[i] for i in ('Hg1', 'Hg2', 'Hg3'))
                        + self.Hw * self.krak['Hw'] + self.W2 * 2 / 3 * B)
        self.Mq_dstb = p['Hq'] * cb * self.krak['Hq']
        self.M_dstb = self.gama_g_dstb * self.Mg_dstb + self.gama_q_dstb * self.Mq_dstb

    def _klizanje(self):
        # Korisno opterećenje je povoljno za otpornost na klizanje (koeficijent 0), pa ne ulazi u Vd
        self.Vd_kl = self.gama_g_fav * (self.Vg + self.W2) - self.gama_g * self.W2
        self.HRd = (self.Vd_kl * math.tan(math.radians(self.fi_k2)) + self.k_c * self.c * self.B) / self.gama_rh
        self.Hd = self.gama_g * self.Hg_h + self.gama_q * self.Hq_h

    def _zid(self):
        """Moment u uklještenju zida (gornja ivica stope) od horizontalnih pritisaka."""
        cb = math.cos(self.beta)
        z = self.z = dict()
        z['h1'] = self.h2 if self.voda else self.h2 - self.tb       # visina iznad vode / iznad stope
        z['hv'] = self.hw1 - self.tb if self.voda else 0.0
        z['Hg1'] = self.gama_k1 * z['h1'] ** 2 * self.Ka_k * cb / 2
        z['Hg2'] = self.gama_k1 * z['h1'] * self.Ka_k * cb * z['hv']
        z['Hg3'] = self.gama_prim * z['hv'] ** 2 * self.Ka_k * cb / 2 if self.voda else 0.0
        z['Hw'] = GAMA_W * z['hv'] ** 2 / 2
        z['hq'] = self.Hu - self.tb
        z['Hq'] = self.q * self.Ka_k * z['hq'] * cb
        z['Mg'] = (cb * (z['Hg1'] * (z['hv'] + z['h1'] / 3) + z['Hg2'] * z['hv'] / 2 + z['Hg3'] * z['hv'] / 3)
                   + z['Hw'] * z['hv'] / 3)
        z['Mq'] = cb * z['Hq'] * z['hq'] / 2
        z['MEd'] = self.gama_g * z['Mg'] + self.gama_q * z['Mq']
        z['d'] = self.ts - self.d1
        z['As1'] = z['MEd'] / (0.9 * z['d'] * self.fyd * 1000) * 1e4   # [cm²/m]

    def proracun(self):
        self._sirina()
        self._tezine()
        self._naponi()
        self._preturanje()
        self._klizanje()
        self._zid()

        k = dict(sigma_max=self.sigma_max <= self.sigma_Rd, sigma_min=self.sigma_min >= 0,
                 preturanje=self.M_dstb <= self.M_stb, klizanje=self.Hd <= self.HRd)
        sve = all(k.values())

        def znak(ok):
            return 'zadovoljava' if ok else 'NE ZADOVOLJAVA'

        p = []
        p.append(f'Širina pete:    bh = {self.bh:.2f} m  (potrebno za Rankinovu teoriju: {self.bh_min:.2f} m)')
        p.append(f'Širina temelja: B = {self.B:.2f} m')
        if self.B_povecano:
            p.append(f'Uneta širina B = {self.B_uneto:.2f} m nije dovoljna za uslov široke pete, pa je povećana.')
        p += ['', 'Naponi u temeljnoj spojnici:',
              f'  σmax = {self.sigma_max:.2f} kPa ≤ σRd = {self.sigma_Rd:.2f} kPa  →  {znak(k["sigma_max"])}',
              f'  σmin = {self.sigma_min:.2f} kPa ≥ 0  →  {znak(k["sigma_min"])}',
              '', 'Preturanje oko prednje ivice O:',
              f'  MEd,dstb = {self.M_dstb:.2f} kNm/m ≤ MEd,stb = {self.M_stb:.2f} kNm/m  →  {znak(k["preturanje"])}',
              '', 'Klizanje po temeljnoj spojnici:',
              f'  Hd = {self.Hd:.2f} kN/m ≤ HRd = {self.HRd:.2f} kN/m  →  {znak(k["klizanje"])}', '']
        if sve:
            p += ['Zid u uklještenju (d1 = 5 cm):',
                  f'  MEd = {self.z["MEd"]:.2f} kNm/m,  As1 = {self.z["As1"]:.2f} cm²/m']
        else:
            p.append('Dimenzionisanje zida se ne sprovodi dok sve kontrole nisu zadovoljene.')
        return dict(kontrole=k, sve=sve, poruke=p)


class RezultatiWindow(QDialog):
    """Poseban prozor za prikaz rezultata proračuna."""

    def __init__(self, tekst, naziv=''):
        super().__init__()
        self.setWindowTitle(f'Rezultati - Potporni zid - {naziv}' if naziv else 'Rezultati - Potporni zid')
        self.resize(720, 420)
        lay = QVBoxLayout(self)
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setPlainText(tekst)
        self.text_edit.setStyleSheet('font-family: Consolas, monospace; font-size: 13px;')
        lay.addWidget(self.text_edit)


class Window(QWidget):
    # (ključ, natpis, podrazumevana vrednost, objašnjenje); vrednosti su primer iz skripte
    GEOMETRIJA = [
        ('h', 'h [m]:', '2.5', 'Visina zida iznad stope.'),
        ('tb', 'tb [m]:', '0.4', 'Visina (debljina) temeljne stope.'),
        ('ts', 'ts [m]:', '0.25', 'Debljina zida u vrhu.'),
        ('b', 'b [m]:', '0', 'Debljina zida u dnu, kod kose zadnje strane. Za konstantnu debljinu uneti 0.'),
        ('bt', 'bt [m]:', '0.4', 'Prepust stope ispred zida.'),
        ('B', 'B [m]:', '2.4', 'Širina temeljne stope, orijentaciono (0.5–0.7)·H. Program je povećava ako\n'
                               'nije ispunjen uslov široke pete.'),
        ('Df', 'Df [m]:', '0.8', 'Dubina fundiranja, od terena ispred zida do dna stope.'),
        ('beta', 'β [°]:', '0', 'Nagib terena iza zida.'),
        ('hw1', 'hw1 [m]:', '0', 'Nivo podzemne vode iza zida, od dna stope. Bez vode uneti 0.'),
    ]
    TLO = [
        ('gama_k1', 'γk1 [kN/m³]:', '20', 'Zapreminska težina zasipa iznad nivoa vode.'),
        ('fi_k1', 'φk1 [°]:', '20', 'Ugao unutrašnjeg trenja zasipa.'),
        ('gama_k1w', 'γk1,w [kN/m³]:', '22', 'Zapreminska težina zasićenog zasipa ispod nivoa vode (samo za hw1 > 0).'),
        ('gama_k2', 'γk2 [kN/m³]:', '20', 'Zapreminska težina tla ispred zida.'),
        ('fi_k2', 'φk2 [°]:', '20', 'Ugao unutrašnjeg trenja tla ispod temelja (za klizanje).'),
        ('c', 'c [kPa]:', '15', 'Kohezija tla ispod temelja (za klizanje). Za proračun bez kohezije uneti 0.'),
        ('k_c', 'kc:', '0.667', 'Deo kohezije koji se uzima u obzir kod klizanja (u skripti 2/3).'),
        ('sigma_Rd', 'σRd [kPa]:', '260', 'Proračunska nosivost tla.'),
        ('q', 'q [kPa]:', '3', 'Korisno opterećenje na terenu iza zida, po horizontalnoj projekciji.'),
        ('gama_c', 'γc [kN/m³]:', '25', 'Zapreminska težina armiranog betona.'),
    ]
    # Redosled argumenata klase PotporniZid
    REDOSLED = ('h', 'tb', 'ts', 'b', 'bt', 'B', 'Df', 'beta', 'hw1', 'gama_k1', 'fi_k1', 'gama_k1w',
                'gama_k2', 'fi_k2', 'c', 'k_c', 'sigma_Rd', 'q', 'gama_c')

    def __init__(self):
        super().__init__()
        self.setWindowTitle('Potporni zid')
        self.resize(1120, 640)

        main_layout = QVBoxLayout()
        naslov = QLabel('Proračun potpornog zida')
        naslov.setStyleSheet('font-size: 20px; font-weight: bold;')
        naslov.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(naslov)

        levo = QVBoxLayout()
        self.ime_zida_input = QLineEdit('PZ1')
        ime = QFormLayout()
        ime.addRow(QLabel('Ime zida:'), self._red(self.ime_zida_input,
                                                  'Oznaka zida; koristi se u izveštaju i u imenu fajla.'))
        levo.addLayout(ime)

        self.polja = {}
        grupe = QHBoxLayout()
        for naziv, polja in (('Geometrija i voda', self.GEOMETRIJA), ('Tlo i opterećenje', self.TLO)):
            grupa = QGroupBox(naziv)
            forma = QFormLayout(grupa)
            for kljuc, tekst, vrednost, pomoc in polja:
                self.polja[kljuc] = QLineEdit(vrednost)
                forma.addRow(QLabel(tekst), self._red(self.polja[kljuc], pomoc))
            grupe.addWidget(grupa)
        levo.addLayout(grupe)

        self.calc_button = QPushButton('Izračunaj zid')
        self.calc_button.clicked.connect(self.pokreni_proracun)
        levo.addWidget(self.calc_button)

        self.izvestaj_dugmici = ReportButtons(self.napravi_izvestaj, lambda: 'Potporni_zid_' + self.ime_zida())
        levo.addWidget(self.izvestaj_dugmici)
        levo.addWidget(DocsLink('potporni_zid.md'))
        levo.addStretch()

        self.slika = RetainingWallDrawing(480, 480)
        glavni = QHBoxLayout()
        glavni.addLayout(levo)
        glavni.addWidget(self.slika, 1)
        main_layout.addLayout(glavni)
        self.setLayout(main_layout)
        self.rezultati_prozor = None

    @staticmethod
    def _red(polje, pomoc):
        red = QHBoxLayout()
        red.addWidget(polje)
        upitnik = QLabel('❓')
        upitnik.setToolTip(pomoc)
        red.addWidget(upitnik)
        return red

    def ime_zida(self):
        return self.ime_zida_input.text().strip() or 'PZ1'

    def procitaj_ulaz(self):
        """Argumenti za PotporniZid, redom iz REDOSLED."""
        natpisi = {p[0]: p[1].rstrip(':') for p in self.GEOMETRIJA + self.TLO}
        vrednosti = []
        for kljuc in self.REDOSLED:
            try:
                v = float(self.polja[kljuc].text().replace(',', '.'))
            except ValueError:
                v = math.nan
            if not math.isfinite(v):
                raise ValueError(f'Polje {natpisi[kljuc]} nije ispravno popunjeno.')
            vrednosti.append(v)
        return vrednosti

    def napravi_izvestaj(self):
        from LatexScripts.RetainingWall_tex import RetainingWallTex
        return RetainingWallTex(*self.procitaj_ulaz(), naziv=self.ime_zida())

    def pokreni_proracun(self):
        try:
            rezultat = PotporniZid(*self.procitaj_ulaz()).proracun()
        except ValueError as e:
            QMessageBox.critical(self, 'Greška u podacima', f'Došlo je do greške:\n{e}')
            return
        except Exception as e:
            QMessageBox.critical(self, 'Greška', f'Neočekivana greška:\n{e}')
            return
        self.rezultati_prozor = RezultatiWindow('\n'.join(rezultat['poruke']), self.ime_zida())
        self.rezultati_prozor.show()
