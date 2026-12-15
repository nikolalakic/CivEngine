# Potporni zid

[← Sadržaj](README.md) · Kod: [`retaining_wall.py`](../GUI/ConcreteElementsWindows/retaining_wall.py) · Skripta: [`RetainingWall2.py`](../Scripts/RetainingWall2.py) · Izveštaj: [`RetainingWall_tex.py`](../LatexScripts/RetainingWall_tex.py), [`RetainingWall.tex`](../LatexTemplates/RetainingWall.tex)

## 1. Namena

Proračun armiranobetonskog konzolnog potpornog zida sa širokom petom, po dužnom metru. Program:

- proverava širinu pete potrebnu za Rankinovu teoriju i po potrebi je povećava,
- računa težine, aktivni pritisak tla, pritisak vode i uzgon,
- kontroliše napone u temeljnoj spojnici, preturanje i klizanje,
- računa potrebnu vertikalnu armaturu zida u uklještenju.

<p align="center"><img src="slike/potporni_zid.png" width="460" alt="Geometrija potpornog zida"></p>

## 2. Ulazni podaci

| Oznaka | Polje u GUI | Jedinica | Napomena |
|---|---|---|---|
| — | Ime zida | — | oznaka u naslovu izveštaja i u imenu fajla |
| $h$ | h | m | visina zida iznad stope |
| $t_b$ | tb | m | visina temeljne stope |
| $t_s$ | ts | m | debljina zida u vrhu |
| $b$ | b | m | debljina zida u dnu; 0 znači $b = t_s$ |
| $b_t$ | bt | m | prepust stope ispred zida |
| $B$ | B | m | pretpostavljena širina stope, orijentaciono (0.5–0.7)·H |
| $D_f$ | Df | m | dubina fundiranja ispred zida |
| $\beta$ | β | ° | nagib terena iza zida, manji od redukovanog ugla trenja |
| $h_{w1}$ | hw1 | m | nivo vode od dna stope; 0 (bez vode) ili između $t_b$ i $H$ |
| $\gamma_{k1}$, $\phi_{k1}$ | γk1, φk1 | kN/m³, ° | zasip iznad nivoa vode |
| $\gamma_{k1,w}$ | γk1,w | kN/m³ | zasićeni zasip; koristi se samo za $h_{w1} > 0$ |
| $\gamma_{k2}$, $\phi_{k2}$ | γk2, φk2 | kN/m³, ° | tlo ispred i ispod temelja |
| $c$, $k_c$ | c, kc | kPa, — | kohezija ispod temelja i njen deo koji se uzima kod klizanja |
| $\sigma_{Rd}$ | σRd | kPa | proračunska nosivost tla (program je ne računa) |
| $q$ | q | kPa | korisno opterećenje po horizontalnoj projekciji terena |
| $\gamma_c$ | γc | kN/m³ | zapreminska težina betona |

## 3. Teorijska osnova i formule

### 3.1 Parcijalni koeficijenti

Naponi, klizanje i armatura se računaju po **projektnom pristupu 2** (A1 + M1 + R2), **EN 1997-1, 2.4.7.3.4.3**.
Preturanje se proverava kao gubitak ravnoteže (EQU), **EN 1997-1, 2.4.7.2**.

| Koeficijent | Vrednost | EN 1997-1, Aneks A |
|---|---|---|
| $\gamma_g$ / $\gamma_{g,fav}$ / $\gamma_q$ | 1.35 / 1.0 / 1.5 | Tabela A.3 |
| $\gamma_{g,dstb}$ / $\gamma_{g,stb}$ | 1.1 / 0.9 | Tabela A.1 |
| $\gamma_{q,dstb}$ / $\gamma_{q,stb}$ | 1.5 / 0 | Tabela A.1 |
| $\gamma_\phi$ (samo preturanje) | 1.25 | Tabela A.2 |
| $\gamma_{R,h}$ | 1.1 | Tabela A.13 |

### 3.2 Širina pete

Da bi se u proračunu koristila vertikalna ravan kroz kraj pete, peta treba da bude dovoljno široka:

```math
b_h \geq h \cdot \tan\left(45^\circ - \frac{\phi_{k1}}{2}\right)
```

Ako pretpostavljena širina $B$ to ne obezbeđuje, potrebna vrednost $b_h$ se zaokružuje naviše na 10 cm i stopa se širi.

### 3.3 Aktivni pritisak tla

Rankinov koeficijent za nagnut teren (za $\beta = 0$ prelazi u $(1-\sin\phi)/(1+\sin\phi)$):

```math
K_a = \frac{\cos\beta - \sqrt{\sin^2\phi - \sin^2\beta}}{\cos\beta + \sqrt{\sin^2\phi - \sin^2\beta}}
```

Sa $H = h + t_b$, $h_{w2} = H - h_{w1}$, $w = B - b_t - t_s$, $h_2 = h_{w2} + w \tan\beta$ i $H_u = H + w \tan\beta$:

```math
H_{g1} = \frac{\gamma_{k1} h_2^2 K_a \cos\beta}{2}, \qquad
H_{g2} = \gamma_{k1} h_2 K_a \cos\beta \, h_{w1}, \qquad
H_{g3} = \frac{(\gamma_{k1,w} - 9.807) h_{w1}^2 K_a \cos\beta}{2}
```

```math
H_q = q K_a H_u \cos\beta, \qquad H_w = \frac{9.807 \, h_{w1}^2}{2}, \qquad W_2 = \frac{9.807 \, h_{w1} B}{2}
```

Pritisci tla deluju pod uglom $\beta$, pa su horizontalne komponente pomnožene sa $\cos\beta$, a vertikalne sa $\sin\beta$.
Uzgon $W_2$ ima trougaonu raspodelu, od nule na prednjoj ivici $O$ (nema vode ispred zida) do pune vrednosti na kraju pete.

<p align="center"><img src="slike/potporni_zid_sile.png" width="620" alt="Sile koje deluju na potporni zid"></p>

### 3.4 Naponi u temeljnoj spojnici

Sva dejstva se svode na težište spojnice $T$. Raspodela napona je linearna:

```math
V_{Ed} = \gamma_g V_g + \gamma_q V_{q,u}, \qquad M_{Ed} = \gamma_g M_g + \gamma_q M_q, \qquad
\sigma_{max,min} = \frac{V_{Ed}}{B} \pm \frac{6 M_{Ed}}{B^2}
```

```math
\sigma_{max} \leq \sigma_{Rd}, \qquad \sigma_{min} \geq 0
```

### 3.5 Preturanje

Oko prednje ivice $O$, sa pritiscima iz redukovanog ugla trenja ($G$ su težine zida i tla, $x$ njihova rastojanja od $O$):

```math
\phi_{d,stb} = \arctan\frac{\tan\phi_{k1}}{\gamma_\phi}, \qquad
M_{Ed,stb} = \gamma_{g,stb} \left[\sum G x + \sum H_{g,stb} \sin\beta \, B\right], \qquad
M_{Ed,dstb} = \gamma_{g,dstb} M_{g,dstb} + \gamma_{q,dstb} M_{q,dstb} \leq M_{Ed,stb}
```

$M_{g,dstb}$ sadrži momente horizontalnih pritisaka tla i vode i moment uzgona $W_2 \cdot 2B/3$.

### 3.6 Klizanje

**EN 1997-1, 6.5.3** (uslov $H_d \leq R_d$, bez pasivnog otpora tla ispred zida):

```math
V_d = \gamma_{g,fav} (V_g + W_2) - \gamma_g W_2, \qquad
H_{Rd} = \frac{V_d \tan\phi_{k2} + k_c \, c \, B}{\gamma_{R,h}}, \qquad
H_d = \gamma_g H_g + \gamma_q H_{q,u} \leq H_{Rd}
```

Korisno opterećenje $V_q$ je povoljno za otpornost na klizanje (koeficijent 0, Tabela A.3), pa ne ulazi u $V_d$;
njegov pritisak na zid $H_{q,u}$ je nepovoljan i ulazi u $H_d$.

### 3.7 Armatura zida

Moment u preseku na gornjoj ivici stope računa se od horizontalnih pritisaka tla, vode i korisnog opterećenja iznad tog
preseka, istim izrazima kao u 3.3, sa visinama merenim od gornje ivice stope:

```math
A_{s1} = \frac{M_{Ed}}{0.9 \, d \, f_{yd}}, \qquad d = t_s - 5 \ \mathrm{cm}, \qquad f_{yd} = 434.8 \ \mathrm{MPa}
```

## 4. Tok proračuna u programu

Klasa `PotporniZid`, metoda `proracun()`:

| Korak | Metoda | Šta radi |
|---|---|---|
| 1 | `_proveri()` | Provera ulaznih podataka. |
| 2 | `_sirina()` | Uslov široke pete, usvojeni $b_h$ i $B$. |
| 3 | `_tezine()` | Težine $G_{c1}$–$G_{c3}$ i $G_{s1}$–$G_{s6}$ sa kracima, $W_2$, $H_w$, $V_q$. |
| 4 | `_naponi()` | $K_a$, pritisci, svođenje na $T$, $\sigma_{max}$ i $\sigma_{min}$. |
| 5 | `_preturanje()` | $K_{a,stb}$, $M_{Ed,stb}$ i $M_{Ed,dstb}$. |
| 6 | `_klizanje()` | $V_d$, $H_{Rd}$ i $H_d$. |
| 7 | `_zid()` | Moment u uklještenju i $A_{s1}$. |

## 5. Rezultati i kontrole

| Kontrola | Uslov |
|---|---|
| Najveći napon | $\sigma_{max} \leq \sigma_{Rd}$ |
| Najmanji napon | $\sigma_{min} \geq 0$ (nema zatezanja u spojnici) |
| Preturanje | $M_{Ed,dstb} \leq M_{Ed,stb}$ |
| Klizanje | $H_d \leq H_{Rd}$ |

Armatura zida se prikazuje samo ako su sve četiri kontrole zadovoljene.
Za podrazumevane vrednosti u prozoru: $B = 2.45$ m, $\sigma_{max} = 116.91$ kPa, $\sigma_{min} = 36.63$ kPa,
$M_{Ed,dstb}/M_{Ed,stb} = 61.00/160.52$ kNm/m, $H_d/H_{Rd} = 62.06/66.40$ kN/m i $A_{s1} = 5.29$ cm²/m.

## 6. Pretpostavke i odstupanja

### Odstupanja od Evrokoda

1. **Kohezija kod klizanja**: EN 1997-1, 6.5.3(10) traži da se efektivna kohezija zanemari. Za takav proračun uneti $c = 0$.
2. Naponi se računaju samo za kombinaciju u kojoj su sva stalna dejstva nepovoljna (1.35). Kombinacija sa povoljnom
   težinom (1.0) može da da veći ekscentricitet i manji $\sigma_{min}$.
3. Nosivost tla $\sigma_{Rd}$ se zadaje i poredi sa ivičnim naponom, a ne računa se preko efektivne površine (Aneks D).

### Pretpostavke

- Pasivni otpor i pritisak vode ispred zida se zanemaruju; težina tla iznad prednjeg prepusta se uzima kao povoljna.
- Zasip nema koheziju. Uslov široke pete ne zavisi od nagiba $\beta$.
- Statička visina zida se računa sa $t_s$ i kada je zid u dnu deblji ($b > t_s$), što je na strani sigurnosti.
- Ne proveravaju se minimalna armatura i smicanje zida, niti se dimenzionišu peta i prednji prepust stope.

### Razlike u odnosu na skriptu `RetainingWall2.py`

Za zid konstantne debljine, horizontalan teren i bez vode rezultati su isti kao u skripti, osim otpornosti na
klizanje. U programu su ispravljena sledeća mesta:

| Slučaj | U skripti | U programu |
|---|---|---|
| klizanje, svi slučajevi | $V_q$ povećava $V_d$ sa $\gamma_q = 1.5$ | $V_q$ se ne uzima u obzir |
| $b > t_s$, bez vode | $G_{s2}$ se računa sa visinom $H$ umesto $h$, a $G_{s5}$ nije nula | visina zasipa je $h$, $G_{s5} = 0$ |
| $\beta > 0$ | $V_q$ se množi sa $\cos\beta$ | $q$ je zadato po horizontalnoj projekciji |
| $\beta > 0$, preturanje | krak sile $H_{g1}$ je $h_{w1} + w\tan\beta + h_{w2}/3$ | $h_{w1} + (h_{w2} + w\tan\beta)/3$ |
| voda, moment zida | visina zasipa iznad vode umanjena je za $t_b$ | pun iznos $h_{w2}$ |
| $\beta > 0$, moment zida | oduzima se moment vertikalne komponente pritiska na kraju pete, krak $H_{g1}$ ne sadrži nagib | samo horizontalni pritisci iznad preseka |

Najveća razlika je kod armature zida: za $\beta = 20^\circ$, $\phi_{k1} = 30^\circ$ i ostale podrazumevane dimenzije
skripta daje 0.95 cm²/m, a program 8.01 cm²/m.
