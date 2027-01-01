# Az Eltérés-átnézés adatbázisának (dontesek) döntései, 2026-12-08 09:47 (db_list, 385 dokumentum; e0373-hoz nincs döntés)
OK = """0001 0002 0003 0005 0010 0012 0014 0018 0020 0021 0024 0028 0029 0030 0032 0033 0034 0035 0037 0040 0041 0046 0049 0051 0052 0053
0063 0067 0068 0069 0070 0075 0076 0078 0082 0085 0086 0087 0090 0091 0093 0094 0107 0108 0109 0110 0111 0112 0115 0117 0118 0123 0125 0126
0127 0128 0129 0132 0134 0135 0140 0143 0148 0150 0156 0157 0159 0160 0161 0162 0163 0164 0166 0168 0169 0174 0176 0177 0178 0179 0180 0181
0182 0184 0185 0186 0190 0191 0192 0193 0194 0195 0197 0198 0199 0201 0202 0203 0204 0210 0211 0212 0215 0217 0218 0219 0223 0235 0236 0238
0240 0241 0243 0246 0247 0248 0249 0250 0252 0254 0255 0256 0257 0259 0262 0263 0264 0265 0266 0267 0268 0269 0270 0272 0273 0276 0280 0281
0282 0283 0284 0285 0287 0290 0291 0293 0297 0299 0300 0301 0302 0304 0306 0308 0309 0312 0313 0314 0315 0316 0318 0319 0321 0322 0323 0324
0326 0328 0329 0330 0332 0333 0337 0342 0350 0355 0356 0357 0358 0359 0360 0361 0362 0363 0364 0365 0366 0368 0369 0370 0371 0372 0374 0375
0376 0377 0378 0379 0380 0381 0382 0383 0384 0385 0386""".split()
ALT = "0006 0013 0016 0031 0036 0047 0050 0079 0080 0089 0092 0145 0151 0170 0173 0183 0189 0245 0345 0351 0353".split()
OLV = "0007 0088".split()
NEMTUD = "0017 0022 0025 0027 0039 0043 0062".split()
ALT_ALAK = {'0006': 'Ménesi út', '0013': 'Attila utca', '0016': 'Petőfi utca', '0050': 'Sándor utca', '0080': 'Ilona utca', '0089': 'Batthyány Ilona utca',
            '0145': 'Bocskai utca', '0151': 'Madách Imre út', '0170': 'Ilona utca', '0173': 'Liget utca', '0183': 'Ipar utca', '0189': 'Rákóczi út',
            '0245': 'Bajcsy-Zsilinszky utca', '0345': 'Kálmán utca', '0351': 'Bátori László utca', '0353': 'Bátori László utca'}
MAS = """0004 Koháry utca|0008 Csáky utca|0009 Wurm utca|0011 Csáky utca|0015 Géza utca|0019 István út|0023 Máglya utca|0026 Korall utca|0038 Vigyázó Ferenc utca
0042 Déry utca|0044 Alkotás ut|0045 Szentlélek utca|0048 Ilona utca|0054 Szamos utca|0055 Liliom utca|0056 Hajó utca|0057 Csaba utca|0058 Ilona utca|0059 Kálmán utca
0060 Loránt utca|0061 Fillér utca|0064 Jurányi utca|0065 Hajó utca|0066 Rózsa utca|0071 Tükör utca|0072 Taranya utca|0073 Hollán utca|0074 Lepke utca|0077 Ilona utca
0081 Ilona utca|0083 Hollán utca|0084 Kinizsy utca|0095 Ecseri utca|0096 Klauzál utca|0097 Varázs utca|0098 István út|0099 Olasz fasor|0100 Serleg utca|0101 Eszter utca
0102 Múzeum körút|0103 Ilona utca|0104 Ilona utca|0105 Olasz fasor|0106 Barsi utca|0113 Tükör utca|0114 Falk Miksa utca|0116 Veres Pálné utca|0119 Olasz fasor
0120 Kaplony utca|0121 Lehel utca|0122 Arany János utca|0124 Koháry utca|0130 Tükör utca|0131 Falk Miksa utca|0133 veres Pálné|0136 Olasz fasor|0137 Kaplony utca
0138 Lehel utca|0139 Arany János utca|0141 Koháry utca|0142 Zápolya utca|0144 Szalonka utca|0146 Laudon utca|0147 Örmény utca|0149 Sándor utca|0152 István út
0153 Béla utca|0154 Csendőr utca|0155 Szondy utca|0158 Sirály utca|0165 Déry utca|0167 Géza utca|0171 Tükör utca|0172 Déry utca|0175 Géza utca|0187 Lehel utca
0188 Miksa utca|0196 Miksa utca|0200 Örmény utca|0205 Sallai Imre utca|0206 Károly utca|0207 Géza utca|0208 Géza utca|0209 István út|0213 Tücsök utca
0214 Falk Miksa utca 5|0216 Ráday utca|0220 Koháry utca|0221 Csalma utca|0222 Csalma utca|0224 Apaffy utca|0225 Kressz utca|0226 Ráday utca|0227 Szalay utca
0228 István út|0229 Bajza utca|0230 Kazár utca|0231 Liliom utca|0232 Kazár utca|0233 Markó utca|0234 Szondi utca|0237 Kazár utca|0239 Géza utca|0242 Koháry utca
0244 Bereck utca|0251 István út|0253 Ráday utca|0258 Vigyázó Ferenc utca|0260 Csáky utca|0261 Mária Terézia tér|0271 Pentelei Molnár utca|0274 Nagymező utca
0275 Tégla utca|0277 Bocskay út|0278 Bakáts utca|0279 Örmény utca|0286 Stollár Béla utca|0288 Tégla utca|0289 Géza utca|0292 Mária terézia tér|0294 Falk Miksa utca
0295 Fürst Sándor utca|0296 Révay utca|0298 Kút utca|0303 Stollár Béla utca|0305 Kazár utca|0307 Csáky utca|0310 Szalay utca|0311 Géza utca|0317 Székely Bertalan utca
0320 Falk Miksa utca|0325 Mária Terézia tér|0327 Koháry utca|0331 Kaszás utca|0334 Petőfi Sándor utca|0335 Szepes utca|0336 Stollár Béla utca|0338 Markovits Iván utca
0339 Csáky utca|0340 Battai lépcső|0341 Szondi utca|0343 Váci utca|0344 Stollár Béla utca|0346 Zsitvay Leó utca|0347 Rigó utca|0348 Spáhi utca|0349 Szirtes utca
0352 Lenin krt|0354 Lenin krt|0367 Jókai tér"""
MAS = dict(x.strip().split(' ', 1) for x in MAS.replace('\n', '|').split('|'))
MEGJ = {'0017': 'ITT SEMMI UTCANEVET NEM LÁTOK AMIT BEKERETEZTEL', '0188': 'Az ő helyes száma: 222-536', '0195': 'de az Ő SZÁMA 124-909',
        '0198': '223-876 A SZÁMA', '0214': '123-344 a száma', '0259': 'Jó lenne, de [név] kárpitos műhelyének itt látható címe: Podmaniczky utca 2'}
TEL_JAV = {'0188': '222-536', '0195': '124-909', '0198': '223-876', '0214': '123-344'}
D = {}
for i in OK: D['e' + i] = ('OK', None)
for i in ALT: D['e' + i] = ('ALT', ALT_ALAK.get(i))
for i in OLV: D['e' + i] = ('OLV', None)
for i in NEMTUD: D['e' + i] = ('?', None)
for i, a in MAS.items(): D['e' + i] = ('MAS', a)
