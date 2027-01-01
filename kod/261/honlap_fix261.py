# 261 – a menüpont neve: „Életképek” → „Életképek (Fortepan)” (en: „Street life (Fortepan)”); a nézet címe és a belső fül neve marad
import sys
be, ki = sys.argv[1], sys.argv[2]
h = open(be, encoding='utf-8').read()
def egy(a, b):
    global h
    assert h.count(a) == 1, (a, h.count(a)); h = h.replace(a, b)
egy("menu:'Életképek',menuk:", "menu:'Életképek',menuf:'Életképek (Fortepan)',menuk:")
egy("menu:'Street life',menuk:", "menu:'Street life',menuf:'Street life (Fortepan)',menuk:")
egy("<span>${T.menu}<small>${T.menuk}</small></span>", "<span>${T.menuf||T.menu}<small>${T.menuk}</small></span>")
open(ki, 'w', encoding='utf-8').write(h); print('ok', len(h))
