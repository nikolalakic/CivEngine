"""Izveštaj za potporni zid iz GUI-ja (zamenjuje RetainingWall2_tex.py, po šablonu ostalih izveštaja)."""
import math
import os

from GUI.ConcreteElementsWindows.retaining_wall import PotporniZid
from LatexScripts.report_engine import LatexReport


class RetainingWallTex(PotporniZid, LatexReport):
    template_name = 'RetainingWall.tex'

    def __init__(self, *args, naziv='PZ1'):
        super().__init__(*args)
        self.naziv = naziv
        self.naslov = f'Proračun potpornog zida {naziv}'
        # Isti proračun kao u GUI-ju; međurezultati su atributi modela
        self.rezultat = self.proracun()

    def context(self):
        # Članovi sa nagibom terena ispisuju se samo kada je teren nagnut (β > 0):
        # cosb/sinb u opštem obliku, cosn/sinn sa zamenjenim brojevima.
        cb, sb = math.cos(self.beta), math.sin(self.beta)
        n = self.nagib
        return dict(m=self, r=self.rezultat, k=self.rezultat['kontrole'], G=self.G, z=self.z,
                    p=self.p, ps=self.p_stb, krak=self.krak,
                    tan_b=math.tan(self.beta), cos_b=cb, sin_b=sb,
                    tan_fi2=math.tan(math.radians(self.fi_k2)),
                    cosb=r' \cdot \cos\beta' if n else '', cosn=rf' \cdot {cb:.4f}' if n else '',
                    tezine=[t for t in self.tezine if abs(t['G']) > 1e-9])

    def figures(self, out_dir, ext):
        from GUI.ConcreteElementsWindows.section_drawings import RetainingWallDrawing, RetainingWallLoadsDrawing
        slike = {'geometrija': f'geometrija.{ext}', 'sile': f'sile.{ext}'}
        RetainingWallDrawing().save_image(os.path.join(out_dir, slike['geometrija']), width_mm=100)
        RetainingWallLoadsDrawing().save_image(os.path.join(out_dir, slike['sile']), width_mm=150)
        return slike
