"""As musicas da V1: o tema do dia em quatro estacoes, a feira, a casa, as quatro festas e o Grandao. E o ar das estacoes.
A partitura e a mesma ideia de musicas.py: 'nota:tempos', compasso por compasso. Em feira e junina o tempo e a colcheia (compasso de 2/4 em 4)."""
import numpy as np
from sintese import *
from efeitos_vila import coro
from musicas import CORDAS, FUND, QUINTA, Musica, linhas, ondas, pio
CORDAS.update(G7='G4 D4 F4 B4', C7='G4 C4 E4 A#4', A7='G4 C#4 E4 A4', D7='A4 D4 F#4 C5', Bb='A#4 D4 F4 A#4', Fm='G#4 C4 F4 C5', Gm='G4 D4 G4 A#4')
FUND.update(G7='G3', C7='C3', A7='A3', D7='D3', Bb='A#2', Fm='F3', Gm='G3')
QUINTA.update(G7='D4', C7='G3', A7='E4', D7='A3', Bb='F3', Fm='C4', Gm='D4')
PAUSA8 = '\n-:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4'

TEMA = '''
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 -:1 | E5:1.5 G4:.5 -:1 G5:.5 E5:.5 | A4:.5 C5:.5 F5:1 D5:.5 C5:.5 -:1 | E5:2 -:2
C5:.5 E5:.5 A5:1 G5:.5 E5:.5 -:1 | F5:1 D5:1 A4:1 -:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 -:1 | C5:2 -:2'''

PRIMAVERA = dict(bpm=88, tempos=4, balanco=.05, cifra='C C F C Am Dm G C  F G Em Am F G C C  C C F C Am Dm G C',
    kalimba=TEMA + '\n-:4 | -:3 G5:.5 D5:.5 | -:4 | -:3 E5:.5 C5:.5 | -:4 | -:3 D5:.5 B4:.5 | -:4 | -:1 E5:.5 G5:.5 C5:1 -:1' + TEMA, assobio=PAUSA8 + '''
C5:1 F5:1 A5:2 | G5:1.5 D5:.5 B4:1 -:1 | B4:1 E5:1 G5:2 | E5:1.5 C5:.5 A4:1 -:1 | A4:1 C5:1 F5:1.5 E5:.5 | D5:1 E5:.5 D5:.5 B4:1 -:1 | G5:1 E5:1 C5:2 | -:4
E5:2 G5:2 | G5:3 -:1 | A5:2 F5:2 | G5:3 -:1 | A5:2 E5:2 | F5:2 D5:2 | D5:3 -:1 | E5:3 -:1''')

VERAO = dict(bpm=102, tempos=4, balanco=.03, cifra='C F C G C F G C  C F C G C F G C  Am Em F C Am Em F G  C F G C', marimba='''
G4:.5 C5:.5 E5:1.5 D5:.5 C5:1 | A4:.5 C5:.5 F5:1.5 D5:.5 C5:1 | E5:.5 G5:1 E5:.5 C5:1 -:1 | D5:1.5 B4:.5 G4:1 -:1
G4:.5 C5:.5 E5:1.5 D5:.5 C5:1 | A5:1 F5:.5 A5:.5 G5:.5 F5:.5 D5:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 B4:1 | C5:2 -:2
C5:.5 D5:.5 E5:1.5 G5:.5 E5:1 | F5:.5 E5:.5 F5:1.5 A5:.5 F5:1 | G5:.5 E5:1 C5:.5 G4:1 -:1 | B4:1.5 D5:.5 G5:1 -:1
E5:.5 G5:.5 E5:1.5 D5:.5 C5:1 | A4:.5 C5:.5 F5:1 D5:1 C5:1 | B4:.5 D5:.5 G5:.5 F5:.5 D5:1 B4:1 | C5:2 -:2
-:4 | -:3 E5:.5 D5:.5 | -:4 | -:2 C5:.5 E5:.5 G5:1 | -:4 | -:3 B4:.5 D5:.5 | -:4 | -:1 B4:.5 D5:.5 G5:1 -:1
G4:.5 C5:.5 E5:1.5 D5:.5 C5:1 | A4:.5 C5:.5 F5:1.5 D5:.5 C5:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 -:1 | C5:1 E5:.5 G5:.5 C5:1 -:1''', assobio=PAUSA8 + PAUSA8 + '''
A4:1 C5:1 E5:2 | G5:1.5 E5:.5 B4:1 -:1 | A5:1 G5:.5 F5:.5 C5:2 | E5:3 -:1 | A4:.5 B4:.5 C5:1 E5:2 | G5:1 E5:1 B4:1 -:1 | A4:1 C5:1 F5:1.5 E5:.5 | D5:3 -:1
-:4 | -:4 | -:4 | -:4''')

OUTONO = dict(bpm=76, tempos=4, balanco=.04, cifra='Am Em F C Am Dm G Am  F C G Am F C E Am  Am Em F C Am Dm E Am', viola='''
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 -:1 | E5:1.5 G4:.5 -:2 | A4:.5 C5:.5 F5:1 D5:.5 C5:.5 -:1 | E5:2 -:2
C5:.5 E5:.5 A5:1 G5:.5 E5:.5 -:1 | F5:1 D5:1 A4:1 -:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 -:1 | A4:2 -:2''' + PAUSA8 + '''
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 -:1 | E5:1.5 G4:.5 -:2 | A4:.5 C5:.5 F5:1 D5:.5 C5:.5 -:1 | E5:2 -:2
C5:.5 E5:.5 A5:1 G5:.5 E5:.5 -:1 | F5:1 D5:1 A4:1 -:1 | D5:.5 E5:.5 D5:.5 B4:.5 G#4:1 -:1 | A4:2 -:2''', flauta=PAUSA8 + '''
A4:1 C5:1 F5:2 | E5:1.5 D5:.5 C5:1 -:1 | D5:1 B4:1 G4:2 | C5:1.5 B4:.5 A4:1 -:1 | A4:1 C5:1 A5:1.5 G5:.5 | G5:1 E5:1 C5:1 -:1 | B4:.5 C5:.5 B4:.5 G#4:.5 E4:1 -:1 | A4:3 -:1''' + PAUSA8)

INVERNO = dict(bpm=92, tempos=3, balanco=0, cifra='C Em F C Am Dm G C  C Em F C Am Dm G C  F C Dm Am F Em Dm G  C Em F C Am Dm G C', kalimba='''
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 | E5:2 G4:1 | A4:.5 C5:.5 F5:1 D5:.5 C5:.5 | E5:2 -:1 | C5:.5 E5:.5 A5:1 G5:.5 E5:.5 | F5:1 D5:1 A4:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 | C5:2 -:1
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 | B4:1 E5:1 G5:1 | A5:1 F5:1 C5:1 | E5:2 -:1 | A4:.5 C5:.5 E5:1 D5:.5 C5:.5 | D5:1 F5:1 D5:1 | B4:.5 D5:.5 G5:1 F5:.5 D5:.5 | C5:2 -:1
-:3 | -:1 G5:.5 E5:.5 C5:1 | -:3 | -:1 A5:.5 E5:.5 C5:1 | -:3 | -:1 G5:.5 E5:.5 B4:1 | -:3 | -:1 D5:.5 B4:.5 G4:1
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 | E5:2 G4:1 | A4:.5 C5:.5 F5:1 D5:.5 C5:.5 | E5:2 -:1 | C5:.5 E5:.5 A5:1 G5:.5 E5:.5 | F5:1 D5:1 A4:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 | C5:2 -:1''', assobio='''
-:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3
C5:1 F5:1 A5:1 | G5:2 -:1 | D5:1 F5:1 A5:1 | E5:2 -:1 | A4:1 C5:1 F5:1 | E5:2 -:1 | D5:1 F5:1 A5:1 | G5:2 -:1
-:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3 | -:3''')

FEIRA = dict(bpm=188, tempos=4, balanco=.0, cifra='C A7 Dm G7 C A7 D7 G7  C A7 Dm G7 C F G7 C  F F C A7 Dm G7 C C7  F Fm C A7 D7 G7 C C', marimba='''
G4:.5 A4:.5 C5:.5 E5:.5 G5:1 E5:1 | A5:.5 G5:.5 E5:.5 C#5:.5 A4:1 -:1 | D5:.5 F5:.5 A5:.5 F5:.5 D5:1 A4:1 | B4:.5 D5:.5 G5:.5 F5:.5 D5:1 -:1
E5:.5 D5:.5 C5:.5 D5:.5 E5:1 G5:1 | C#5:.5 E5:.5 G5:.5 E5:.5 C#5:1 A4:1 | F#5:.5 E5:.5 D5:.5 C5:.5 A4:1 D5:1 | G5:.5 F5:.5 D5:.5 B4:.5 G4:1 -:1
G4:.5 A4:.5 C5:.5 E5:.5 G5:1 E5:1 | A5:.5 G5:.5 E5:.5 C#5:.5 A4:1 -:1 | D5:.5 F5:.5 A5:.5 F5:.5 D5:1 F5:1 | F5:.5 D5:.5 B4:.5 D5:.5 G5:1 -:1
E5:.5 G5:.5 C6:.5 G5:.5 E5:1 C5:1 | A4:.5 C5:.5 F5:.5 A5:.5 F5:1 C5:1 | B4:.5 D5:.5 G5:.5 F5:.5 D5:.5 B4:.5 D5:1 | C5:1 G4:.5 E4:.5 C4:1 -:1
-:4 | -:3 C5:.5 A4:.5 | -:4 | -:3 A4:.5 C#5:.5 | -:4 | -:3 G4:.5 B4:.5 | -:4 | -:3 C5:.5 A#4:.5
-:4 | -:3 C5:.5 G#4:.5 | -:4 | -:3 A4:.5 C#5:.5 | -:4 | -:3 B4:.5 D5:.5 | -:4 | -:2 G4:.5 E4:.5 C4:1''', assobio=PAUSA8 + PAUSA8 + '''
A5:1.5 G5:.5 F5:1 C5:1 | A4:.5 C5:.5 F5:1 A5:1 -:1 | G5:1.5 E5:.5 C5:1 G4:1 | C#5:.5 E5:.5 G5:1 E5:1 -:1 | F5:1.5 E5:.5 D5:1 A4:1 | B4:.5 D5:.5 F5:1 D5:1 -:1 | E5:1 G5:1 C5:1 E5:1 | A#4:1 C5:1 E5:1 -:1
A5:1.5 G5:.5 F5:1 C5:1 | G#4:.5 C5:.5 F5:1 G#5:1 -:1 | G5:1.5 E5:.5 C5:1 E5:1 | C#5:.5 E5:.5 A5:1 G5:1 -:1 | F#5:1 A5:.5 F#5:.5 D5:1 C5:1 | B4:.5 D5:.5 G5:1 F5:1 -:1 | E5:.5 D5:.5 C5:.5 E5:.5 G5:1 E5:1 | C5:2 -:2''')

DENTRO = dict(bpm=72, tempos=4, balanco=.05, cifra='C Em F C Am Dm G G7  F G Em Am Dm G C C', kalimba='''
G4:1 C5:1 E5:2 | D5:1 B4:1 G4:2 | A4:1 C5:1 F5:2 | E5:3 -:1 | C5:1 E5:1 A5:2 | F5:1 D5:1 A4:2 | B4:1 D5:1 G5:1 D5:1 | F5:1 D5:1 B4:1 -:1
C5:1 F5:1 A5:2 | G5:1 D5:1 B4:2 | B4:1 E5:1 G5:2 | E5:1 C5:1 A4:2 | D5:1 F5:1 A5:1 F5:1 | D5:1 E5:.5 D5:.5 B4:1 -:1 | G4:.5 C5:.5 E5:1 D5:.5 C5:.5 -:1 | C5:3 -:1''')

FLORES = dict(bpm=108, tempos=4, balanco=.04, cifra='C C G G G7 G7 C C  F F C C G7 G7 C C  F C G C', marimba='''
E5:1 E5:1 E5:.5 D5:.5 C5:1 | G4:2 -:2 | D5:1 D5:1 D5:.5 C5:.5 B4:1 | G4:2 -:2 | B4:1 D5:1 G5:1 D5:1 | F5:1 D5:1 B4:1 -:1 | E5:1 D5:1 C5:1 G4:1 | C5:2 -:2
A4:1 C5:1 F5:1 A5:1 | G5:.5 F5:.5 D5:1 C5:1 -:1 | G4:1 C5:1 E5:1 G5:1 | E5:1.5 D5:.5 C5:1 -:1 | B4:1 D5:1 G5:1 F5:1 | D5:1 B4:1 G4:1 -:1 | E5:.5 F5:.5 G5:1 E5:1 D5:1 | C5:2 -:2
F5:1 A5:1 G5:.5 F5:.5 C5:1 | E5:1 G5:1 E5:.5 D5:.5 C5:1 | D5:1 E5:.5 D5:.5 B4:1 G4:1 | C5:2 -:2''', flauta='''
-:4 | -:2 G5:.5 E5:.5 C5:1 | -:4 | -:2 G5:.5 D5:.5 B4:1 | -:4 | -:3 G5:.5 B5:.5 | -:4 | -:2 C5:.5 E5:.5 G5:1
-:4 | -:3 A5:.5 F5:.5 | -:4 | -:3 G5:.5 E5:.5 | -:4 | -:3 B4:.5 D5:.5 | -:4 | -:2 C5:.5 E5:.5 G5:1
A5:2 F5:2 | G5:2 E5:2 | D5:2 G5:2 | E5:1 G5:.5 E5:.5 C5:1 -:1''')

LUAU = dict(bpm=90, tempos=4, balanco=.10, escala={0, 2, 4, 5, 7, 9, 10}, cifra='F Am Bb F Dm Gm C7 F  Bb C Am Dm Gm C7 F F', assobio='''
C5:1 F5:1 A5:1.5 G5:.5 | E5:2 C5:1 -:1 | D5:1 F5:1 A#5:1.5 A5:.5 | A5:3 -:1 | D5:1 F5:1 A5:1 F5:1 | G5:1.5 D5:.5 A#4:1 -:1 | C5:1 E5:1 G5:1 A#5:1 | A5:3 -:1''' + PAUSA8, marimba='''
-:4 | -:2 A4:.5 C5:.5 E5:1 | -:4 | -:2 A4:.5 C5:.5 F5:1 | -:4 | -:2 D5:.5 A#4:.5 G4:1 | -:4 | -:2 A4:.5 C5:.5 F5:1
A#4:.5 D5:.5 F5:1 D5:1 -:1 | C5:.5 E5:.5 G5:1 E5:1 -:1 | C5:.5 E5:.5 A5:1 G5:.5 E5:.5 C5:1 | F5:1.5 D5:.5 A4:1 -:1 | A#4:.5 D5:.5 G5:1 F5:.5 D5:.5 A#4:1 | C5:.5 E5:.5 A#4:1 G4:1 -:1 | A4:.5 C5:.5 F5:1 A5:1 F5:1 | F5:2 -:2''')

COLHEITA = dict(bpm=116, tempos=4, balanco=.05, escala={0, 2, 4, 6, 7, 9, 11}, cifra='G C G D7 G C D7 G  C C G G D7 D7 G G  C G D7 G', viola='''
G4:.5 A4:.5 B4:.5 C5:.5 D5:1 B4:1 | E5:1 D5:.5 C5:.5 E5:1 -:1 | D5:.5 C5:.5 B4:.5 A4:.5 B4:1 G4:1 | A4:2 -:2 | G4:.5 A4:.5 B4:.5 C5:.5 D5:1 G5:1 | E5:1 D5:.5 C5:.5 G4:1 -:1 | F#4:.5 A4:.5 C5:.5 D5:.5 A4:1 F#4:1 | G4:2 -:2
E5:1 E5:.5 F#5:.5 G5:1 E5:1 | D5:.5 C5:.5 D5:.5 E5:.5 C5:1 -:1 | D5:1 D5:.5 E5:.5 D5:1 B4:1 | A4:.5 B4:.5 C5:.5 B4:.5 G4:1 -:1 | A4:1 C5:.5 D5:.5 F#5:1 D5:1 | C5:.5 B4:.5 A4:.5 C5:.5 A4:1 -:1 | B4:.5 C5:.5 D5:.5 E5:.5 D5:1 B4:1 | G4:2 -:2
E5:.5 D5:.5 C5:.5 E5:.5 G5:1 E5:1 | D5:.5 C5:.5 B4:.5 D5:.5 G4:1 B4:1 | A4:.5 B4:.5 C5:.5 A4:.5 F#4:1 A4:1 | G4:1 B4:.5 D5:.5 G4:1 -:1''')

JUNINA = dict(bpm=204, tempos=4, balanco=0, escala={0, 2, 4, 5, 7, 9, 10}, cifra='C C Bb C C C Bb C  F F C C Bb Bb C C  Am G F C Am G F G  C C Bb C C C Bb C', sanfona='''
G4:.5 C5:.5 E5:.5 G5:1 E5:.5 C5:1 | A5:.5 G5:1 E5:.5 G5:1 -:1 | F5:.5 D5:1 A#4:.5 D5:1 F5:1 | E5:1.5 D5:.5 C5:1 -:1 | G4:.5 C5:.5 E5:.5 G5:1 A5:.5 G5:1 | A#5:.5 A5:1 G5:.5 E5:1 -:1 | F5:.5 G5:.5 F5:.5 D5:1 A#4:.5 D5:1 | C5:2 -:2''' + PAUSA8 + '''
A4:1 C5:.5 E5:1 D5:.5 C5:1 | B4:1 D5:.5 G5:1 F5:.5 D5:1 | A5:1 G5:.5 F5:1 E5:.5 C5:1 | E5:1.5 D5:.5 C5:1 -:1 | A4:1 C5:.5 E5:1 D5:.5 C5:1 | D5:1 B4:.5 D5:1 E5:.5 D5:1 | F5:1 A5:.5 G5:1 F5:.5 D5:1 | G5:2 -:2
G4:.5 C5:.5 E5:.5 G5:1 E5:.5 C5:1 | A5:.5 G5:1 E5:.5 G5:1 -:1 | F5:.5 D5:1 A#4:.5 D5:1 F5:1 | E5:1.5 D5:.5 C5:1 -:1 | G4:.5 C5:.5 E5:.5 G5:1 A5:.5 G5:1 | A#5:.5 A5:1 G5:.5 E5:1 -:1 | F5:.5 G5:.5 F5:.5 D5:1 A#4:.5 D5:1 | C5:1 -:3''', flauta=PAUSA8 + '''
A4:.5 C5:.5 F5:1 F5:.5 G5:.5 A5:1 | G5:.5 F5:1 D5:.5 C5:1 -:1 | G4:.5 C5:.5 E5:1 E5:.5 F5:.5 G5:1 | G5:.5 E5:1 D5:.5 C5:1 -:1 | F5:.5 F5:.5 D5:1 A#4:1 D5:1 | G5:.5 F5:1 D5:.5 F5:1 -:1 | E5:.5 G5:1 E5:.5 D5:.5 C5:.5 D5:1 | C5:2 -:2''' + PAUSA8 + '''
-:4 | -:3 G5:.5 E5:.5 | -:4 | -:2 G5:.5 E5:.5 C5:1 | -:4 | -:3 G5:.5 E5:.5 | -:4 | -:1 E5:.5 G5:.5 C5:1 -:1''')

GRANDAO = dict(bpm=126, tempos=4, balanco=.08, cifra='Am Am F E Am Am F E  Dm Am E Am Dm Am E E  Am Am F E Am F E Am', marimba='''
A4:1 -:.5 A4:.5 C5:1 B4:1 | A4:1 E5:2 -:1 | F5:1 E5:.5 C5:.5 A4:1 C5:1 | B4:1 G#4:1 E4:1 -:1 | A4:1 -:.5 A4:.5 C5:1 B4:1 | A4:1 E5:1 A5:1 -:1 | F5:1 E5:.5 D5:.5 C5:1 A4:1 | G#4:1 B4:1 E4:1 -:1
D5:.5 D5:.5 F5:1 D5:.5 D5:.5 A4:1 | C5:.5 C5:.5 E5:1 C5:.5 C5:.5 A4:1 | B4:.5 C5:.5 B4:.5 G#4:.5 E4:1 -:1 | A4:1 C5:1 E5:1 -:1 | D5:.5 D5:.5 F5:1 A5:1 F5:1 | E5:.5 E5:.5 C5:1 E5:1 C5:1 | G#4:.5 B4:.5 E5:.5 B4:.5 G#4:1 B4:1 | E5:1 -:3
A4:1 -:.5 A4:.5 C5:1 B4:1 | A4:1 E5:2 -:1 | F5:1 E5:.5 C5:.5 A4:1 C5:1 | B4:1 G#4:1 E4:1 -:1 | A4:1 C5:1 E5:1 A5:1 | F5:1 E5:.5 D5:.5 C5:1 A4:1 | G#4:1 B4:1 E4:1 G#4:1 | A4:1 -:3''')


# ---- os que chegaram para a festa
def viola(f, r=None):
    """Viola caipira de brinquedo: cada corda tem uma irma uma oitava acima, quase afinada."""
    y = corda(f, 1.7, .36, .15, 1.9, r); y += .40 * corda(2.004 * f, 1.1, .40, .15, 1.9, r); return y / 1.25


def sanfona(f, dur, antes=None, r=None):
    """Tres palhetas por nota, uma tiquinho acima e outra abaixo, e o fole que empurra."""
    r = r or dado('sanfona'); n = quadros(dur + .05); t = np.arange(n) / SR; x = np.zeros(n)
    for d, g in ((1, 1), (1.0045, .7), (.9958, .6)):
        for k in range(1, int(min(4300 / f, 14)) + 1): x += g * k ** -1.15 * np.sin(2 * np.pi * f * d * k * t + r.uniform(0, 6))
    e = np.clip(t / .028, 0, 1) * (1 - .18 * np.clip(t / .25, 0, 1) + .03 * np.sin(2 * np.pi * 5.5 * t)); return pontas(filtra(x * e, pb(2300, 1), pa(150)) * .34, .004, .05)


def flauta(f, dur, antes=None, r=None):
    """Pife de bambu: o assobio com corpo e sopro."""
    r = r or dado('pife'); x = assobio(f, dur, antes, r); n = len(x); p = 2 * np.pi * f * np.arange(n) / SR; e = np.sin(np.clip(np.arange(n) / quadros(.045), 0, 1) * np.pi / 2) ** 2; s = quadros(.10); e[-s:] *= np.cos(np.linspace(0, np.pi / 2, s)) ** 2
    return x + e * (.16 * np.sin(2 * p) + .07 * np.sin(3 * p) + .07 * sopro(r, np.full(n, f), 420))


def triangulo(r, aberto): t = .34 if aberto else .05; return modos(2480, [(1, 1, t), (1.53, .55, t * .7), (1.93, .25, t * .5)], t * 2.2)
def bacalhau(r): n = quadros(.07); return pontas(filtra(r.standard_normal(n), pf(1300, 1.2), pb(2800, 2)) * 3 * np.exp(-np.arange(n) / SR / .012), .001, .02)      # a varinha que bate embaixo da zabumba
def zabumba(r, f=112, longo=.075): return batida(r, f, .32, longo, .35) + .6 * np.pad(batida(r, 2 * f, .16, .035, .3), (0, quadros(.32) - quadros(.16)))


class Arranjo(Musica):
    def __init__(s, nome, p):
        n = len(p['cifra'].split()) * p['tempos']; d = round(n * 60 / p['bpm'], 2); super().__init__(nome, dict(p, bpm=n * 60 / d)); s.nome = nome      # duracao em centesimos certos: a volta cai numa amostra inteira

    def sopra(s, voz, inst, ganho, lado, eco, oitava=1, so=None, liga=.94):
        antes = None
        for c, notas in enumerate(linhas(s.p[voz])):
            t = c * s.T
            for n, d in notas:
                if n != '-' and (so is None or c in so): f = hz(n) * oitava; s.mesa.por(s.quando(t) - .02, inst(f, d * s.b * liga, antes, s.r), ganho * s.r.uniform(.92, 1.05), lado, eco); antes = f
                else: antes = None
                t += d

    def rasga(s, t, acorde, g, sobe=False, lado=-.35, passo=.018, inst=uku):
        for k, n in enumerate(CORDAS[acorde].split()[::-1 if sobe else 1]): s.por(t + passo * k / s.b, inst, hz(n), g, lado, .18, .003)

    def bate(s, t, som, g, lado=0, eco=.06): s.mesa.por(s.quando(t) + s.r.normal(0, .003), som, g * s.r.uniform(.9, 1.08), lado, eco)
    def chao(s, c, lista, inst=baixo):
        """lista: (tempo, 'f' fundamental ou 'q' quinta, forca)"""
        for d, q, g in lista: s.por(c * s.T + d, inst, hz((FUND if q == 'f' else QUINTA)[s.cifra[c]]), g, 0, .05)

    def sai(s, sala, corte): return s.mesa.sai(sala, pb(corte, 1), pa(72))


# ---- o tema nas quatro estacoes
def musica_dia_primavera():
    """Gota, broto e assobio: o arranjo mais parecido com o de sempre, com mais dedos no ukulele."""
    m = Arranjo('primavera', PRIMAVERA); r = m.r; m.canta('kalimba', kalimba, .50, .12, .30, so=range(0, 16)); m.canta('kalimba', kalimba, .46, .15, .30, (marimba, .20), so=range(16, 24)); m.sopra('assobio', assobio, .17, -.12, .5, so=range(8, 16)); m.sopra('assobio', flauta, .075, -.25, .6, so=range(16, 24))
    for c, a in enumerate(m.cifra):
        t = 4 * c; cs = CORDAS[a].split(); fecho = c in (7, 15, 23)
        for k, i in enumerate((0, 2, 1, 3, 2, 1, 3, 1)):
            if (fecho and k > 4) or r.random() < .10: continue
            m.por(t + k / 2, uku, hz(cs[i]), (.40, .24, .30, .27)[k % 4], -.35, .22, .009)
        m.chao(c, [(0, 'f', .34)] + ([(2, 'q', .20)] if not fecho else []))
        if c >= 8 and not fecho: m.bate(t + 1, chocalho(r), .045, .4, .1); m.bate(t + 3, chocalho(r), .060, .4, .1)
        if 8 <= c < 16:
            for d in (.5, 1.5, 2.5): m.por(t + d, marimba, hz(cs[(int(d) + 1) % 4]) , .10, .40, .3, .010)
        for d in (1.75, 3.25) if c % 2 else (2.75,): f = hz(cs[r.integers(4)]) * 2; m.bate(t + d, bolha(f * .72, f, .10, .028), .060, r.uniform(-.7, .7), .5)             # pingo afinado
    return m.sai(.55, 6500)


def musica_dia_verao():
    """Batida de praia, marimba na frente e o assobio preguicoso no meio."""
    m = Arranjo('verao', VERAO); r = m.r; m.canta('marimba', marimba, .46, .10, .20, (marimba, .22), so=range(0, 16)); m.canta('marimba', marimba, .40, .10, .22, (kalimba, .14), so=range(16, 28)); m.canta('marimba', kalimba, .13, .30, .3, so=range(8, 16)); m.sopra('assobio', assobio, .18, -.12, .5)
    for c, a in enumerate(m.cifra):
        t = 4 * c; fecho = c in (7, 15, 23, 27)
        for d, up, g in ((0, 0, .26), (1, 0, .20), (1.5, 1, .15), (2.5, 1, .17), (3, 0, .20), (3.5, 1, .13)):
            if not (fecho and d > 1.5): m.rasga(t + d, a, g, up)
        m.chao(c, [(0, 'f', .36), (1.5, 'q', .24), (2, 'f', .28)] + ([(3.5, 'q', .20)] if not fecho else []))
        for k in range(8): m.bate(t + k / 2, chocalho(r, .05), (.036, .022, .046, .022)[k % 4], .45, .05)
        for d, f in ((0, 740), (1, 620), (1.5, 740), (2.5, 620), (3.5, 740)): m.bate(t + d, madeira(f, r), .085, -.5, .15)
        m.bate(t, batida(r, 165, .18, .045), .30); m.bate(t + 2.5, batida(r, 165, .18, .045), .22)
        if fecho: [m.bate(t + d, palma(r), .10, .2, .25) for d in (2, 2.5, 3)]
    return m.sai(.42, 6500)


def musica_dia_outono():
    """O mesmo tema em la menor, na viola: parece lembranca. De vez em quando cai uma folha."""
    m = Arranjo('outono', OUTONO); r = m.r; m.canta('viola', viola, .54, .10, .32, so=range(0, 8)); m.canta('viola', viola, .50, .12, .32, (viola, .24), so=range(16, 24)); m.canta('viola', kalimba, .14, .30, .45, so=range(16, 24)); m.sopra('flauta', flauta, .150, -.15, .55)
    for c, a in enumerate(m.cifra):
        t = 4 * c; cs = CORDAS[a].split(); fecho = c in (7, 15, 23)
        for d, i, g in ((0, 1, .30), (.5, 2, .22), (1, 3, .26), (2, 0, .24), (2.5, 2, .22), (3, 3, .24)):
            if (fecho and d > 1) or r.random() < .08: continue
            m.por(t + d, uku, hz(cs[i]), g, -.38, .28, .012)
        m.chao(c, [(0, 'f', .25)] + ([(2.5, 'q', .15)] if c % 2 == 0 else []))
        if c >= 8 and not fecho: m.bate(t + 1, chocalho(r, .11), .030, .45, .2); m.bate(t + 3, chocalho(r, .11), .042, .45, .2); m.bate(t, batida(r, 150, .18, .05), .20)
        if c in (3, 7, 11, 15, 19, 23):
            for k, n in enumerate(('E6', 'C6', 'B5', 'G5', 'E5') if a == 'C' else ('E6', 'C6', 'A5', 'E5', 'C5')): m.por(t + 2 + .30 * k + .05 * k * k, kalimba, hz(n), .13 - .015 * k, .55 - .22 * k, .6, .02)                     # a folha desce balancando
    return m.sai(.65, 5800)


def musica_dia_inverno():
    """Caixinha de musica em valsa, com a vila cantando de boca fechada."""
    m = Arranjo('inverno', INVERNO); r = m.r; m.canta('kalimba', kalimba, .20, .15, .55, oitava=2); m.canta('kalimba', kalimba, .34, .10, .40); m.canta('kalimba', marimba, .13, -.2, .4, so=range(8, 16)); m.sopra('assobio', assobio, .15, -.15, .6)
    for c, a in enumerate(m.cifra):
        t = 3 * c; cs = CORDAS[a].split(); m.chao(c, [(0, 'f', .34)])
        for d, i in ((1, (1, 2)), (2, (2, 3))) if c % 8 != 7 else ((1, (1, 2)),):
            for j in i: m.por(t + d + .02 * (j - i[0]), uku, hz(cs[j]), .22, -.35, .4, .010)
        if c >= 16: x = coro(f'{cs[1]} {cs[2]}', 3 * m.b * 1.08, r, ((0, 0), (.25, 1), (.75, .9), (1, 0)), 'mu'); m.bate(t - .08, x, .060, (.35, -.35)[c % 2], .6)
        if c % 4 == 3: m.por(t + 2, kalimba, hz(cs[3]) * 2, .10, .5, .7, .02)
        if 8 <= c: m.bate(t, batida(r, 150, .16, .05), .15); m.bate(t + 2, chocalho(r, .09), .024, .4, .25)
    return m.sai(.85, 5200)


# ---- lugares
def musica_feira():
    """Chorinho de brinquedo: marimba correndo, ukulele de cavaquinho e um freguese de panela."""
    m = Arranjo('feira', FEIRA); r = m.r; m.canta('marimba', marimba, .44, .10, .16, so=range(0, 16)); m.canta('marimba', kalimba, .12, .30, .25, so=range(8, 16)); m.canta('marimba', marimba, .36, .15, .18, so=range(16, 32)); m.sopra('assobio', assobio, .24, -.10, .40)
    for c, a in enumerate(m.cifra):
        t = 4 * c; fecho = c in (15, 31)
        for d, up, g in ((0, 0, .22), (.5, 1, .12), (1.5, 1, .17), (2, 0, .14), (2.5, 1, .17), (3.5, 1, .15)):
            if not (fecho and d > 1.5): m.rasga(t + d, a, g, up, passo=.010)
        m.chao(c, [(0, 'f', .36), (2, 'q', .28)] + ([(3, 'f', .18)] if c % 2 and not fecho else []))
        for k in range(8): m.bate(t + k / 2, chocalho(r, .045), (.040, .018, .024, .040)[k % 4], .45, .04)
        m.bate(t, batida(r, 175, .14, .03), .22); m.bate(t + 1.5, batida(r, 210, .10, .02), .14); m.bate(t + 2, batida(r, 160, .18, .045), .30)
        if c % 8 == 7: [m.bate(t + d, panela(f, r), .13, -.45, .15) for d, f in ((2, 587), (2.5, 587), (3, 784))]
    return m.sai(.32, 6500)


def musica_dentro():
    """Chuva la fora ou nao, aqui dentro e quentinho: kalimba, ukulele de um dedo so e o relogio da parede."""
    m = Arranjo('dentro', DENTRO); r = m.r; m.canta('kalimba', kalimba, .44, .10, .42)
    for c, a in enumerate(m.cifra):
        t = 4 * c; cs = CORDAS[a].split(); fecho = c == 15
        for d, i, g in ((0, 1, .26), (1, 2, .22), (1.5, 3, .18), (2, 0, .24), (3, 2, .22), (3.5, 1, .16)):
            if not (fecho and d > 1) and r.random() > .08: m.por(t + d, uku, hz(cs[i]), g, -.32, .3, .012)
        m.chao(c, [(0, 'f', .34)] + ([(2, 'q', .18)] if c % 2 == 0 else []))
        for k in range(4): m.bate(t + k, madeira((980, 820)[k % 2], r), .035, .55, .25)
        if c >= 8 and not fecho: m.por(t + 2.5, marimba, hz(cs[2]), .11, .35, .4, .012); m.por(t + 3.5, marimba, hz(cs[3]), .09, .35, .4, .012)
    return m.sai(.7, 4600)


# ---- festas
def musica_festa_flores():
    """Ciranda: um passo forte e tres leves, de mao dada, e a roda responde cantando."""
    m = Arranjo('flores', FLORES); r = m.r; m.canta('marimba', marimba, .46, .08, .22, (marimba, .22)); m.canta('marimba', kalimba, .15, .28, .3); m.sopra('flauta', flauta, .16, -.20, .42)
    for c, a in enumerate(m.cifra):
        t = 4 * c; cs = CORDAS[a].split(); fecho = c in (7, 15, 19)
        for d in range(4): m.rasga(t + d, a, (.26, .16, .19, .16)[d]); m.rasga(t + d + .5, a, .10, True)
        m.chao(c, [(0, 'f', .38), (2, 'q', .24)]); m.bate(t, zabumba(r, 110, .09), .46)
        for d in (1, 2, 3): m.bate(t + d, batida(r, 185, .12, .028), .20)
        for k in range(8): m.bate(t + k / 2, chocalho(r, .055), (.050, .026)[k % 2], .45, .05)
        if c >= 8: m.bate(t - .04, coro(f'{cs[0]} {cs[3]}', 4 * m.b * 1.04, r, ((0, 0), (.10, 1), (.7, .7), (1, 0)), 'oa' if c % 2 == 0 else 'ao'), .085, (.3, -.3)[c % 2], .45)
        if fecho: [m.bate(t + d, palma(r), .15, .2, .3) for d in (2, 3)]
    return m.sai(.5, 6300)


def musica_festa_luau():
    """Ukulele na beira da fogueira. O assobio puxa, a marimba pinga."""
    m = Arranjo('luau', LUAU); r = m.r; m.sopra('assobio', assobio, .20, .05, .55, so=range(0, 8)); m.canta('marimba', marimba, .36, .28, .30, so=range(0, 8)); m.canta('marimba', marimba, .44, .10, .28, (kalimba, .20), so=range(8, 16))
    for c, a in enumerate(m.cifra):
        t = 4 * c; cs = CORDAS[a].split(); fecho = c in (7, 15)
        for d, up, g in ((0, 0, .32), (1, 0, .24), (1.5, 1, .20), (2.5, 1, .22), (3, 0, .24), (3.5, 1, .18)):
            if not (fecho and d > 2.5): m.rasga(t + d, a, g, up, -.18, .022)
        m.chao(c, [(0, 'f', .36), (1.5, 'q', .18), (2, 'f', .24)])
        for k in range(8): m.bate(t + k / 2, chocalho(r, .07), (.018, .030)[k % 2], .5, .08)
        m.bate(t, batida(r, 145, .2, .06), .28); m.bate(t + 2.5, batida(r, 145, .2, .05), .18); m.bate(t + 3, madeira(540, r), .10, -.5, .3)
        if c >= 8: m.bate(t - .05, coro(f'{cs[1]} {cs[2]}', 4 * m.b * 1.04, r, ((0, 0), (.2, 1), (.7, .8), (1, 0)), 'uo'), .070, (.35, -.35)[c % 2], .55)
    return m.sai(.6, 5600)


def musica_festa_colheita():
    """Moda de viola em duas vozes, com palma e sapateado de catira nos fechos."""
    m = Arranjo('colheita', COLHEITA); r = m.r; m.canta('viola', viola, .58, .08, .18, (viola, .36)); m.canta('viola', marimba, .13, .30, .2, so=range(8, 20))
    for c, a in enumerate(m.cifra):
        t = 4 * c; catira = c in (3, 7, 11, 15, 19)
        for d, up, g in ((0, 0, .22), (1, 0, .17), (1.5, 1, .14), (2, 0, .17), (3, 0, .17), (3.5, 1, .14)):
            if not (catira and d > 1.5): m.rasga(t + d, a, g, up)
        m.chao(c, [(0, 'f', .36), (2, 'q', .27)])
        if catira:                                                                                       # pa-pa, tum-tum, pa
            for d, mao in ((1.5, 1), (2, 1), (2.5, 0), (3, 0), (3.5, 1)): [m.bate(t + d + e, palma(r) if mao else zabumba(r, 128, .05), .17 if mao else .32, l, .2) for e, l in ((0, .25), (.02, -.3))]
        else: m.bate(t, zabumba(r, 120, .06), .34); m.bate(t + 2, batida(r, 175, .14, .035), .24); m.bate(t + 1, palma(r), .07, .3, .2); m.bate(t + 3, palma(r), .09, .3, .2)
        for k in range(8): m.bate(t + k / 2, chocalho(r, .05), (.034, .020)[k % 2], .45, .05)
    return m.sai(.42, 6300)


def musica_festa_junina():
    """Baiao de brinquedo: sanfona, triangulo e zabumba. Tum, tum-ta."""
    m = Arranjo('junina', JUNINA); r = m.r; m.sopra('sanfona', sanfona, .62, .10, .20, so=[*range(0, 8), *range(16, 32)], liga=.86); m.sopra('flauta', flauta, .30, -.18, .30); m.canta('sanfona', marimba, .20, .30, .15, so=range(24, 32))
    for c, a in enumerate(m.cifra):
        t = 4 * c; cs = CORDAS[a].split(); fecho = c in (7, 15, 23, 31)
        for d in (1, 3):
            if not (fecho and d > 1): [m.bate(t + d, sanfona(hz(n), .30 * m.b, None, r), .085, -.30, .10) for n in cs[1:]]                     # o fole responde no contratempo
        for d, up, g in ((0, 0, .15), (1.5, 1, .13), (2, 0, .11), (3, 1, .13)): m.rasga(t + d, a, g, up, .35, .010)
        m.chao(c, [(0, 'f', .27), (1.5, 'f', .20), (3, 'q', .17)])
        m.bate(t, zabumba(r), .48); m.bate(t + 1.5, zabumba(r, 118, .05), .38)
        for d, g in ((2, .10), (3, .20)): m.bate(t + d, bacalhau(r), g, .15, .08)
        for k in range(8): m.bate(t + k / 2, triangulo(r, k % 4 == 2), (.020, .013, .040, .013)[k % 4], .50, .10)
        if fecho: [m.bate(t + d, palma(r), .13, -.2, .25) for d in (2, 3)]
        if 16 <= c < 24: m.bate(t - .06, coro(f'{cs[0]} {cs[2]}', 4 * m.b, r, ((0, 0), (.15, 1), (.7, .7), (1, 0)), 'oa'), .085, (.3, -.3)[c % 2], .35)
    return m.sai(.36, 6500)


def musica_grandao():
    """Passo de gigante rabugento: metade da pressa, o dobro do peso, e uma sanfona grave que resmunga."""
    m = Arranjo('grandao', GRANDAO); r = m.r; m.canta('marimba', marimba, .42, .08, .18, (marimba, .20)); m.canta('marimba', marimba, .26, -.12, .15, oitava=.5); m.canta('marimba', pizz, .22, -.2, .12, so=range(16, 24))
    for c, a in enumerate(m.cifra):
        t = 4 * c; fecho = c in (15, 23); grave = hz(FUND[a]); grave = grave if grave < 170 else grave / 2
        for d, k, g in ((0, 1, .34), (1.5, 1, .22), (2, 1.5, .28), (3, 1, .24)):
            if not (fecho and d > 1): m.bate(t + d, sanfona(grave * k, .42 * m.b, None, r), g * .8, -.12, .08); m.por(t + d, pizz, grave * k * 2, g * .8, .12, .06)
        for d, g in ((0, .62), (2, .52)): m.bate(t + d, batida(r, 104, .4, .075, .8), g); m.bate(t + d, batida(r, 215, .24, .05, .9), g * .8)
        for d, f in ((1, 494), (3, 440)) if not fecho else ((1.5, 587), (2, 494), (2.5, 440), (3, 392)): m.bate(t + d, panela(f, r), .17, .4, .12)
        if c >= 8:
            for k in range(8): m.bate(t + k / 2, chocalho(r, .05), (.040, .020)[k % 2], .5, .05)
        if c >= 16 and not fecho: m.bate(t + 1, palma(r), .11, .25, .2); m.bate(t + 3, palma(r), .11, .25, .2)
        for k, f in enumerate((0, 660, 0, 880)):
            if f: m.bate(t + k + .5, madeira(f, r), .15, -.4, .1)
    return m.sai(.38, 6000)


# ---- o ar de cada estacao
def _ar(m, r, f, corte, forca, lados=(-.7, .7), quantas=5, fundo=.75):
    for l in lados: m.por(0, filtra(r.standard_normal(m.n), pf(f, .6), pb(corte, 2), volta=True) * ondas(r, m.n, quantas, fundo), forca, l)


def ambiente_dia_verao():
    """Calor: a cigarra-gigante incha e murcha, uma de cada lado. O canto dela e um assobio perto de 2,2 kHz, com o ronco das asas."""
    r = dado('amb_verao'); d = 22.0; m = Mesa(d, True, 2); _ar(m, r, 380, 850, .060)
    for t0, dur, f, g, lado in ((1.0, 7.0, 2180, .70, -.65), (12.4, 5.2, 2300, .42, .60)):
        n = quadros(dur); t = np.arange(n) / SR; sobe = curva(n, (0, 0), (.10, .35), (.45, 1), (.72, .85), (1, 0)); cada = curva(n, (0, 7), (.35, 15), (1, 17)); rema = .5 + .5 * np.sin(varre(cada)) ; f0 = f * curva(n, (0, .955), (.4, 1), (.8, 1.0), (1, .93))
        x = (np.sin(varre(f0)) + .8 * sopro(r, f0, 130)) * (.62 + .38 * np.sin(2 * np.pi * 83 * t)) * (1 - (1 - sobe) * .85 * rema) * sobe ** 1.4; m.por(t0, pontas(filtra(x, pb(3000, 2)), .05, .2), .030 * g, lado, .9)
    for t, tipo, f, g, lado in ((9.3, 1, 2050, .8, .5), (20.3, 0, 2600, .45, -.4)):
        for a, x, v in pio(r, tipo, f): m.por(t + a, filtra(x, pb(3200, 2)), .055 * g * v, lado, 1.3)
    for t, lado in ((10.2, -.2), (19.8, .3)):                                                                     # um besouro passa
        n = quadros(1.3); f0 = curva(n, (0, 165), (.5, 182), (1, 158)); p = varre(f0); m.por(t, pontas(sum(np.sin(k * p + k) / k ** .8 for k in range(1, 9)) * np.sin(np.linspace(0, np.pi, n)) ** 2, .02, .1), .0075, lado, .3)
    return m.sai(.9)


def ambiente_dia_outono():
    """Rajadas de vento com folha seca correndo no chao, e um sabia que canta devagar."""
    r = dado('amb_outono'); d = 21.0; m = Mesa(d, True, 2); _ar(m, r, 400, 850, .080, quantas=4, fundo=.9)
    for t0, dur, de, ate in ((2.0, 3.0, -.8, .4), (8.8, 2.4, .7, -.3), (15.2, 3.4, -.5, .8)):
        n = quadros(dur); x = vento_de_folha(r, n); m.por(t0, x, .030, (de + ate) / 2, .3)
        for k in range(int(20 * dur)): u = r.random(); m.por(t0 + u * dur, modos(r.uniform(900, 2400), [(1, 1, .004), (1.63, .6, .003)], .03, .5, r), .040 * np.sin(np.pi * u) * r.uniform(.3, 1), de + (ate - de) * u, .25)
    for t0, g, lado in ((5.6, .8, .5), (12.4, .55, -.6), (19.2, .4, .2)):
        for a, f, z in ((0, 1.0, .20), (.26, 1.18, .16), (.47, .92, .24), (.80, 1.06, .16), (1.0, .86, .28)): n = quadros(z); c = 1850 * f * curva(n, (0, .97), (.4, 1.03), (1, .96)); m.por(t0 + a, pontas(np.sin(varre(c)) * np.sin(np.linspace(0, np.pi, n)) ** 1.1, .005, .02), .045 * g, lado, 1.4)
    return m.sai(1.1)


def vento_de_folha(r, n): return filtra(r.standard_normal(n), pf(1500, .8), pb(2600, 2)) * np.sin(np.linspace(0, np.pi, n)) ** 1.5 * (.6 + .4 * np.abs(filtra(r.standard_normal(n), pb(9, 2)) * 60).clip(0, 1))


def ambiente_dia_inverno():
    """Vento que assobia baixo na fresta, garoa fina na folha e um galho que estala."""
    r = dado('amb_inverno'); d = 21.0; m = Mesa(d, True, 2); n = m.n; _ar(m, r, 300, 650, .105, quantas=4, fundo=.9)
    for lado, f in ((-.4, 520), (.45, 640)):
        t = np.arange(n) / n; anda = f * (1 + .16 * np.sin(2 * np.pi * (2 * t + r.random())) + .08 * np.sin(2 * np.pi * (5 * t + r.random()))); p = 2 * np.pi * np.round(np.sum(anda) / SR) * np.cumsum(anda) / np.sum(anda); c = filtra(r.standard_normal((n, 2)), pb(75, 2), volta=True); c /= c.std()
        m.por(0, (c[:, 0] * np.cos(p) - c[:, 1] * np.sin(p)) * ondas(r, n, 4, 1.0) ** 3, .0055, lado, .5)
    m.por(0, filtra(r.standard_normal(n), pf(2100, .9), pb(2700, 2), volta=True) * ondas(r, n, 3, .5), .010, 0)                       # garoa
    for k in range(80): m.por((k + r.random()) * d / 80, bolha(f0 := r.uniform(900, 1900), f0 * 1.3, .035, .007, .001), .011 * r.uniform(.3, 1), r.uniform(-.8, .8), .3)
    for t, f, lado in ((4.4, 420, .6), (13.7, 360, -.5), (13.86, 470, -.45)): m.por(t, madeira(f, r), .030, lado, 1.2)
    for a, x, v in pio(r, 1, 1900): m.por(8.6 + a, filtra(x, pb(3000, 2)), .030 * v, -.55, 1.6)
    return m.sai(1.2)


MUSICAS = {f.__name__: f for f in (musica_dia_primavera, musica_dia_verao, musica_dia_outono, musica_dia_inverno, musica_feira, musica_dentro, musica_festa_flores, musica_festa_luau, musica_festa_colheita, musica_festa_junina, musica_grandao,
                                   ambiente_dia_verao, ambiente_dia_outono, ambiente_dia_inverno)}
# LUFS integrado, na mesma escala de musicas.py: a casa e a mais baixa, a festa a mais alta, e nenhuma passa dos efeitos.
ALVO = dict(musica_dia_primavera=-24, musica_dia_verao=-24, musica_dia_outono=-24, musica_dia_inverno=-25, musica_feira=-23, musica_dentro=-27, musica_festa_flores=-22, musica_festa_luau=-22.5, musica_festa_colheita=-22, musica_festa_junina=-22, musica_grandao=-21,
            ambiente_dia_verao=-37, ambiente_dia_outono=-37, ambiente_dia_inverno=-37)
PARTITURAS = dict(musica_dia_primavera=PRIMAVERA, musica_dia_verao=VERAO, musica_dia_outono=OUTONO, musica_dia_inverno=INVERNO, musica_feira=FEIRA, musica_dentro=DENTRO, musica_festa_flores=FLORES, musica_festa_luau=LUAU, musica_festa_colheita=COLHEITA, musica_festa_junina=JUNINA, musica_grandao=GRANDAO)
