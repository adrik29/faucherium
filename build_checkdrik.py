#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_checkdrik.py
------------------
Le a checklist do WCO (zlist.html) e gera checkdrik.json com MODULOS:
  - Paises detalhados por provincia  (Brasil, Indonesia) -> codigo alpha2 com traco (BR-RJ)
  - Continentes, com os paises como cards -> codigo alpha3 (AGO, ARG)

Os 4 grandes detalhados (Brazil, Indonesia, USA, Venezuela) ficam FORA das
abas de continente. USA e Venezuela ainda nao tem aba propria, entao por ora
suas especies nao aparecem (entrarao quando forem detalhados por estado).

O CODIGO da area vira o nome do arquivo de escudo:
  provincia:  small-shields/BR-RJ.png ,  ID-JB.png
  pais:       small-shields/AGO.png   ,  ARG.png
  macaronesia: PT-20 (Acores), PT-30 (Madeira), ES-CN (Canarias)
  Kosovo: XKX (codigo de usuario, sem alpha3 oficial)

Uso:
  python build_checkdrik.py zlist.html checkdrik.json


CADEIA COMPLETA (facil de esquecer — cada seta e um passo manual):

    WCO (docx)  --pipeline-->  zlist.html  --ESTE SCRIPT-->  checkdrik.json  -->  Faucherium

  O Faucherium NAO tem dados proprios: e uma VISTA do zlist. Numero errado na
  pagina => o erro veio do zlist, e antes dele do WCO. Editar o WCO sem rodar
  este script deixa a pagina com dados velhos.

COMANDO REAL (rodar de dentro da pasta do faucherium, para achar small-shields/):

    cd "D:\\Dropbox\\Vida real\\mndi\\Aracnologia\\faucherium"
    python build_checkdrik.py "D:\\Dropbox\\WCOLITE\\WcoPipeline\\z\\zlist.html" checkdrik.json

  Depois, subir ao servidor: checkdrik.json (e o PNG novo, se houver).

CICLO DE UM ESCUDO NOVO:
  1. faz o escudo -> poe na RAIZ de small-shields/
  2. roda este script  (grava o mtime dele em escudo_v -> vira ?v= na URL)
  3. sobe checkdrik.json + o PNG
  4. arrasta o PNG para small-shields/feitos/  (arrastar preserva o mtime; nao
     gera versao nova a toa. Copiar, sim — cuidado.)
"""

import re, sys, json, datetime, os

# pasta/extensao dos escudos — espelham as constantes do index.html
PASTA_SMALL     = "small-shields"
SUBPASTA_FEITOS = "feitos"      # arquivo local dos escudos ja subidos ao servidor
EXT             = "png"

# Total de taxons terminais na nomenclatura do TW (painel do Opilionomicon).
# Atualize quando o Opilionomicon mudar.
TW_TOTAL = 7033

# ===========================================================================
# 1) PAISES DETALHADOS POR PROVINCIA (abas proprias)
# ===========================================================================
PROVINCIAS = [
    {
        "id": "br", "nome": "Brasil", "pais": "Brazil", "unidade": "estados",
        "cod_pais": "BRA",
        # <h2> que trazem taxons do pais sem estado atribuido
        "resto_h2": ["Brazil, without further locality data"],
        "obs": {"BR-GO": "inclui o Distrito Federal"},
        "mapa": {
            "Acre": "BR-AC", "Alagoas": "BR-AL", "Amapá": "BR-AP",
            "Amazonas": "BR-AM", "Bahia": "BR-BA", "Ceará": "BR-CE",
            "Espírito Santo": "BR-ES", "Goiás": "BR-GO", "Maranhão": "BR-MA",
            "Mato Grosso": "BR-MT", "Mato Grosso do Sul": "BR-MS",
            "Minas Gerais": "BR-MG", "Pará": "BR-PA", "Paraíba": "BR-PB",
            "Paraná": "BR-PR", "Pernambuco": "BR-PE", "Piauí": "BR-PI",
            "Rio de Janeiro": "BR-RJ", "Rio Grande do Norte": "BR-RN",
            "Rio Grande do Sul": "BR-RS", "Rondônia": "BR-RO",
            "Roraima": "BR-RR", "Santa Catarina": "BR-SC",
            "São Paulo": "BR-SP", "Sergipe": "BR-SE", "Tocantins": "BR-TO",
        },
    },
    {
        "id": "id", "nome": "Indonésia", "pais": "Indonesia", "unidade": "províncias",
        "cod_pais": "IDN",
        "resto_h2": ["Indonesia",
                     "Indonesia:Java, without further locality data",
                     "Indonesia:Sulawesi (Celebes), without further locality data",
                     "Indonesia:Sumatra, without further locality data"],
        "obs": {},
        "mapa": {
            "Aceh": "ID-AC", "Bali": "ID-BA", "Bengkulu": "ID-BE",
            "Gorontalo": "ID-GO", "Jambi": "ID-JA",
            "Jawa Barat": "ID-JB", "Jawa Tengah": "ID-JT", "Jawa Timur": "ID-JI",
            "Kalimantan Barat": "ID-KB", "Kalimantan Selatan": "ID-KS",
            "Kalimantan Tengah": "ID-KT", "Kalimantan Timur": "ID-KI",
            "Kalimantan Utara": "ID-KU", "Kepulauan Riau": "ID-KR",
            "Lampung": "ID-LA", "Maluku": "ID-MA", "Maluku Utara": "ID-MU",
            "Nusa Tenggara Barat": "ID-NB", "Nusa Tenggara Timur": "ID-NT",
            "Papua": "ID-PA", "Papua Barat": "ID-PB", "Papua Selatan": "ID-PS",
            "Sulawesi Barat": "ID-SR", "Sulawesi Selatan": "ID-SN",
            "Sulawesi Tengah": "ID-ST", "Sulawesi Utara": "ID-SA",
            "Sumatera Barat": "ID-SB", "Sumatera Selatan": "ID-SS",
            "Sumatera Utara": "ID-SU",
        },
    },
    {
        "id": "us", "nome": "USA", "pais": "USA", "unidade": "estados",
        "cod_pais": "USA",
        "resto_h2": ["United States of America"],
        "obs": {},
        "mapa": {
            "Alabama": "US-AL", "Alaska": "US-AK", "Arizona": "US-AZ",
            "Arkansas": "US-AR", "California": "US-CA", "Colorado": "US-CO",
            "Connecticut": "US-CT", "District of Columbia": "US-DC",
            "Florida": "US-FL", "Georgia": "US-GA", "Idaho": "US-ID",
            "Illinois": "US-IL", "Indiana": "US-IN", "Iowa": "US-IA",
            "Kansas": "US-KS", "Kentucky": "US-KY", "Louisiana": "US-LA",
            "Maine": "US-ME", "Maryland": "US-MD", "Massachusetts": "US-MA",
            "Michigan": "US-MI", "Minnesota": "US-MN", "Mississippi": "US-MS",
            "Missouri": "US-MO", "Montana": "US-MT", "Nebraska": "US-NE",
            "Nevada": "US-NV", "New Hampshire": "US-NH", "New Jersey": "US-NJ",
            "New Mexico": "US-NM", "New York": "US-NY", "North Carolina": "US-NC",
            "North Dakota": "US-ND", "Ohio": "US-OH", "Oklahoma": "US-OK",
            "Oregon": "US-OR", "Pennsylvania": "US-PA", "Rhode Island": "US-RI",
            "South Carolina": "US-SC", "South Dakota": "US-SD",
            "Tennessee": "US-TN", "Texas": "US-TX", "Utah": "US-UT",
            "Vermont": "US-VT", "Virginia": "US-VA", "Washington": "US-WA",
            "West Virginia": "US-WV", "Wisconsin": "US-WI", "Wyoming": "US-WY",
        },
    },
    {
        "id": "ve", "nome": "Venezuela", "pais": "Venezuela", "unidade": "estados",
        "cod_pais": "VEN",
        "resto_h2": ["Venezuela, Bolivarian Republic of"],
        "obs": {},
        "mapa": {
            "Amazonas": "VE-Z", "Anzoátegui": "VE-B", "Apure": "VE-C",
            "Aragua": "VE-D", "Barinas": "VE-E", "Bolívar": "VE-F",
            "Carabobo": "VE-G", "Cojedes": "VE-H", "Delta Amacuro": "VE-Y",
            "Distrito Capital": "VE-A", "Falcón": "VE-I", "Guárico": "VE-J",
            "La Guaira": "VE-X", "Lara": "VE-K", "Mérida": "VE-L",
            "Miranda": "VE-M", "Monagas": "VE-N", "Nueva Esparta": "VE-O",
            "Portuguesa": "VE-P", "Sucre": "VE-R", "Táchira": "VE-S",
            "Trujillo": "VE-T", "Yaracuy": "VE-U", "Zulia": "VE-V",
            "Dependencias Federales": "VE-W",
        },
    },
]

# ===========================================================================
# 2) CONTINENTES (abas com paises como cards), na ordem de exibicao
#    O ultimo, "Fantasma", nao e um continente real: guarda as nomina dubia.
# ===========================================================================
CONTINENTES = [
    {"h1": "Africa", "id": "af", "nome": "África", "unidade": "países"},
    {"h1": "Asia", "id": "as", "nome": "Ásia", "unidade": "países"},
    {"h1": "Europe", "id": "eu", "nome": "Europa", "unidade": "países"},
    {"h1": "Eurasia", "id": "ea", "nome": "Eurásia", "unidade": "países"},
    {"h1": "North America", "id": "na", "nome": "América do Norte", "unidade": "países"},
    {"h1": "Central America & West Indies", "id": "ca", "nome": "América Central e Caribe", "unidade": "países"},
    {"h1": "South America", "id": "sa", "nome": "América do Sul", "unidade": "países"},
    {"h1": "Oceania", "id": "oc", "nome": "Oceania", "unidade": "países"},
    {"h1": "Antarctica", "id": "an", "nome": "Antártida", "unidade": "países"},
    {"h1": "Phantom", "id": "gh", "nome": "Fantasma", "unidade": "limbo",
     "fantasma": True},
]

# O "pais" fantasma: as nomina dubia nao pertencem a lugar nenhum.
GHOST_H2 = "Nomina dubia"
GHOST_COD = "GHO"

# ===========================================================================
# 3) PAIS (texto exato do <h2>) -> codigo alpha3 (nome do escudo)
#    Os 4 detalhados e os "without further locality" nao entram aqui.
# ===========================================================================
PAIS_COD = {
    # --- Africa ---
    "Algeria": "DZA",
    "Angola": "AGO",
    "Botswana": "BWA",
    "Burundi": "BDI",
    "Cameroon": "CMR",
    "Central African Republic": "CAF",
    "Chad": "TCD",
    "Comoros": "COM",
    "Congo": "COG",
    "Congo, the Democratic Republic of the (ren. Zaire 1997)": "COD",
    "Côte d'Ivoire": "CIV",
    "Egypt": "EGY",
    "Equatorial Guinea": "GNQ",
    "Eritrea (sep. Ethiopia 1991)": "ERI",
    "Eswatini (ren. Swaziland 2018)": "SWZ",
    "Ethiopia": "ETH",
    "Gabon": "GAB",
    "Ghana": "GHA",
    "Guinea": "GIN",
    "Guinea-Bissau": "GNB",
    "Kenya": "KEN",
    "Lesotho": "LSO",
    "Liberia": "LBR",
    "Libya": "LBY",
    "Madagascar": "MDG",
    "Malawi": "MWI",
    "Mauritius": "MUS",
    "Morocco": "MAR",
    "Mozambique": "MOZ",
    "Namibia": "NAM",
    "Nigeria": "NGA",
    "Réunion": "REU",
    "Rwanda": "RWA",
    "Sao Tome and Principe": "STP",
    "Senegal": "SEN",
    "Seychelles": "SYC",
    "Sierra Leone": "SLE",
    "Somalia": "SOM",
    "South Africa": "ZAF",
    "Sudan": "SDN",
    "Tanzania, United Republic of": "TZA",
    "Togo": "TGO",
    "Tunisia": "TUN",
    "Uganda": "UGA",
    "Zambia": "ZMB",
    "Zimbabwe": "ZWE",
    # --- Asia ---
    "Afghanistan": "AFG",
    "Armenia": "ARM",
    "Azerbaijan": "AZE",
    "Bangladesh": "BGD",
    "Bhutan": "BTN",
    "Brunei Darussalam": "BRN",
    "Cambodia": "KHM",
    "China": "CHN",
    "Georgia": "GEO",
    "India": "IND",
    "Iran": "IRN",
    "Iraq": "IRQ",
    "Israel": "ISR",
    "Japan": "JPN",
    "Jordan": "JOR",
    "Kazakhstan": "KAZ",
    "Korea, Democratic People's Republic of [North]": "PRK",
    "Korea, Republic of [South]": "KOR",
    "Kyrgyzstan": "KGZ",
    "Lao People's Democratic Republic": "LAO",
    "Lebanon": "LBN",
    "Malaysia": "MYS",
    "Mongolia": "MNG",
    "Myanmar (ren. Burma 1989)": "MMR",
    "Nepal": "NPL",
    "Pakistan": "PAK",
    "Palestine, State of (sep. Israel 1988, recogn. 2012)": "PSE",
    "Philippines": "PHL",
    "Saudi Arabia": "SAU",
    "Singapore": "SGP",
    "Sri Lanka": "LKA",
    "Syrian Arab Republic": "SYR",
    "Taiwan": "TWN",
    "Tajikistan": "TJK",
    "Thailand": "THA",
    "Turkmenistan": "TKM",
    "Uzbekistan": "UZB",
    "Vietnam": "VNM",
    "Yemen": "YEM",
    # --- Europe ---
    "Albania": "ALB",
    "Andorra": "AND",
    "Austria": "AUT",
    "Azores (Portugal)": "PT-20",
    "Belarus": "BLR",
    "Belgium": "BEL",
    "Bosnia and Herzegovina (sep. Yugoslavia 1992)": "BIH",
    "Bulgaria": "BGR",
    "Canary Islands (Spain)": "ES-CN",
    "Croatia (sep. Yugoslavia 1991)": "HRV",
    "Cyprus": "CYP",
    "Czechia (sep. Czechoslovakia 1993)": "CZE",
    "Denmark": "DNK",
    "Estonia": "EST",
    "Faroe Islands": "FRO",
    "Finland": "FIN",
    "France": "FRA",
    "Germany": "DEU",
    "Gibraltar": "GIB",
    "Greece": "GRC",
    "Hungary": "HUN",
    "Iceland": "ISL",
    "Ireland": "IRL",
    "Italy": "ITA",
    "Kosovo (sep. Serbia 2008)": "XKX",
    "Latvia": "LVA",
    "Lithuania": "LTU",
    "Luxembourg": "LUX",
    "Madeira and Savage Islands (Portugal)": "PT-30",
    "Malta": "MLT",
    "Montenegro": "MNE",
    "Netherlands": "NLD",
    "North Macedonia (ren. Macedonia 2019)": "MKD",
    "Norway": "NOR",
    "Poland": "POL",
    "Portugal": "PRT",
    "Romania": "ROU",
    "Serbia": "SRB",
    "Slovakia (sep. Czechoslovakia 1993)": "SVK",
    "Slovenia (sep. Yugoslavia 1991)": "SVN",
    "Spain": "ESP",
    "Sweden": "SWE",
    "Switzerland": "CHE",
    "Ukraine (incl. Crimea)": "UKR",
    "United Kingdom": "GBR",
    # --- Eurasia ---
    "Russian Federation": "RUS",
    "Turkey": "TUR",
    # --- North America ---
    "Canada": "CAN",
    "Greenland (Kalaallit Nunaat)": "GRL",
    "Mexico": "MEX",
    "United States of America": "USA",
    # --- Central America & West Indies ---
    "Antigua and Barbuda": "ATG",
    "Bahamas": "BHS",
    "Belize": "BLZ",
    "Costa Rica": "CRI",
    "Cuba": "CUB",
    "Curaçao": "CUW",
    "Dominica": "DMA",
    "Dominican Republic": "DOM",
    "El Salvador": "SLV",
    "Grenada": "GRD",
    "Guadeloupe": "GLP",
    "Guatemala": "GTM",
    "Haiti": "HTI",
    "Honduras": "HND",
    "Jamaica": "JAM",
    "Martinique": "MTQ",
    "Montserrat": "MSR",
    "Nicaragua": "NIC",
    "Panama": "PAN",
    "Puerto Rico": "PRI",
    "Saint Kitts and Nevis": "KNA",
    "Saint Vincent and the Grenadines": "VCT",
    "Virgin Islands, U.S.": "VIR",
    # --- South America ---
    "Argentina": "ARG",
    "Bolivia, Plurinational State of": "BOL",
    "Chile": "CHL",
    "Colombia": "COL",
    "Ecuador": "ECU",
    "French Guiana": "GUF",
    "Guyana": "GUY",
    "Paraguay": "PRY",
    "Peru": "PER",
    "Suriname": "SUR",
    "Trinidad and Tobago": "TTO",
    "Uruguay": "URY",
    # --- Oceania ---
    "Australia": "AUS",
    "Fiji": "FJI",
    "Micronesia, Federated States of": "FSM",
    "New Caledonia": "NCL",
    "New Zealand": "NZL",
    "Palau": "PLW",
    "Papua New Guinea": "PNG",
    "Samoa (ren. Western Samoa 1997)": "WSM",
    "Solomon Islands": "SLB",
    "Vanuatu": "VUT",
    # --- Antarctica ---
    "French Southern Territories": "ATF",
}

# ---------------------------------------------------------------------------
RE_H = re.compile(r"<h([12])>(.*?)</h\1>", re.I)
RE_SP = re.compile(r"<p>\s*<i>(.*?)</p>", re.I | re.S)
RE_I = re.compile(r"<i>(.*?)</i>", re.I)
RE_PAREN = re.compile(r"\(([^)]*)\)")


def nome_base(txt):
    return txt.split(" (")[0].split(",")[0].strip()


def nome_en(txt):
    m = RE_PAREN.search(txt)
    if not m:
        return ""
    cand = m.group(1).split(";")[0].strip()
    low = cand.lower()
    if low == "province" or low.startswith("incl") or low.startswith("sep"):
        return ""
    return cand


def nome_pais(h2):
    # remove um parentese final (ex.: "Azores (Portugal)" -> "Azores")
    return re.sub(r"\s*\([^)]*\)\s*$", "", h2).strip()


def nome_de_linha(corpo):
    """Monta o nome (com subgenero) a partir do corpo de <p>...</p>."""
    partes = RE_I.findall("<i>" + corpo)
    if len(partes) >= 3:
        return f"{partes[0]} ({partes[1]}) {partes[2]}"
    if len(partes) == 2:
        return f"{partes[0]} {partes[1]}"
    return " ".join(partes[0].split()) if partes else ""


def parse(caminho_html):
    with open(caminho_html, encoding="utf-8", errors="replace") as f:
        texto = f.read()

    modulos = {}
    ordem_ids = []
    for p in PROVINCIAS:
        modulos[p["id"]] = {"id": p["id"], "nome": p["nome"],
                            "unidade": p["unidade"], "areas": []}
        ordem_ids.append(p["id"])
    for c in CONTINENTES:
        modulos[c["id"]] = {"id": c["id"], "nome": c["nome"],
                            "unidade": c["unidade"], "areas": []}
        ordem_ids.append(c["id"])

    prov_por_pais = {p["pais"]: p for p in PROVINCIAS}
    # <h2> de "resto" -> modulo do pais detalhado a que pertencem
    resto_por_h2 = {h2: p for p in PROVINCIAS for h2 in p.get("resto_h2", [])}
    cont_por_h1 = {c["h1"]: c["id"] for c in CONTINENTES}

    atual = None
    cont_id = None
    cont_nome = None
    nome_h2 = None
    # baldes de descarte, para a conciliacao
    descartes = {"dubia": set(), "sem_loc": {}}
    todos = set()

    for linha in texto.splitlines():
        mh = RE_H.search(linha)
        if mh:
            nivel, titulo = mh.group(1), mh.group(2).strip()
            atual = None
            if nivel == "1":
                nome_cont = titulo.replace("=== Opiliones of ", "").replace(" ===", "").strip()
                cont_id = cont_por_h1.get(nome_cont)      # None se Phantom/desconhecido
                cont_nome = nome_cont
                nome_h2 = None
            elif nivel == "2":
                nome_h2 = titulo
                cfg_resto = resto_por_h2.get(titulo)
                if cfg_resto:                              # taxons sem estado/provincia
                    mod = modulos[cfg_resto["id"]]
                    cod = cfg_resto["cod_pais"]
                    atual = next((a for a in mod["areas"] if a["cod"] == cod), None)
                    if atual is None:
                        # concordancia: estado -> definido / provincia -> definida
                        sing = cfg_resto["unidade"][:-1]          # estados->estado
                        art = "definida" if sing.endswith("a") else "definido"
                        atual = {"cod": cod,
                                 "nome": f"{cfg_resto['nome']} — sem {sing} {art}",
                                 "en": "", "obs": "",
                                 "resto": True, "escudo": True, "especies": []}
                        mod["areas"].append(atual)
                elif titulo == GHOST_H2 and cont_id == "gh":
                    mod = modulos["gh"]
                    atual = next((a for a in mod["areas"] if a["cod"] == GHOST_COD), None)
                    if atual is None:
                        atual = {"cod": GHOST_COD, "nome": "Nomina dubia",
                                 "en": "", "obs": "", "fantasma": True,
                                 "escudo": True, "especies": []}
                        mod["areas"].append(atual)
                elif ":" in titulo:                          # provincia de pais detalhado
                    pais_txt, sub = titulo.split(":", 1)
                    cfg = prov_por_pais.get(pais_txt.strip())
                    if cfg:
                        base = nome_base(sub)
                        cod = cfg["mapa"].get(base)
                        if cod:
                            atual = {"cod": cod, "nome": base, "en": nome_en(sub),
                                     "obs": cfg["obs"].get(cod, ""), "especies": []}
                            modulos[cfg["id"]]["areas"].append(atual)
                    # USA/Venezuela (sem aba) caem aqui e sao ignorados
                else:                                       # pais inteiro (card de continente)
                    cod = PAIS_COD.get(titulo)
                    if cod and cont_id:
                        atual = {"cod": cod, "nome": nome_pais(titulo), "en": "",
                                 "obs": "", "especies": []}
                        modulos[cont_id]["areas"].append(atual)
            continue

        ms0 = RE_SP.search(linha)
        if ms0 and cont_id is None and cont_nome == "Phantom":
            descartes["dubia"].add(nome_de_linha(ms0.group(1)))
        elif ms0 and atual is None and nome_h2 and "without further locality" in nome_h2:
            # so entra aqui o que NAO foi capturado por nenhum modulo (ex.: Borneo)
            descartes["sem_loc"].setdefault(nome_h2, set()).add(nome_de_linha(ms0.group(1)))
        if ms0:
            todos.add(nome_de_linha(ms0.group(1)))

        if atual is None:
            continue

        ms = RE_SP.search(linha)
        if ms:
            corpo = "<i>" + ms.group(1)          # tudo entre <p> e </p>
            # Nome = os blocos em italico, na ordem; subgenero vem entre parenteses
            # ex.: <i>Leptobunus</i> (<i>Slimlepto</i>) <i>parvulus</i> (Banks, 1894)
            #      -> "Leptobunus (Slimlepto) parvulus"
            partes = RE_I.findall(corpo)
            if len(partes) >= 3:
                nome = f"{partes[0]} ({partes[1]}) {partes[2]}"
            elif len(partes) == 2:
                nome = f"{partes[0]} {partes[1]}"
            else:
                nome = partes[0] if partes else ""
            binomial = " ".join(nome.split())

            # Autoria = o que vem depois do ultimo </i>
            fim = corpo.rfind("</i>")
            resto = corpo[fim + 4:] if fim >= 0 else ""
            resto = re.sub(r"<[^>]+>", "", resto).strip()
            endemica = resto.endswith("**")
            autoria = resto[:-2].strip() if endemica else resto
            if binomial:
                atual["especies"].append({"n": binomial, "a": autoria, "e": endemica})

    return [modulos[i] for i in ordem_ids], descartes, todos


def partes_nome(n):
    """Remove o subgenero e devolve (genero, epiteto, subespecie|None).
    'Nuncia (Nuncia) arcuata arcuata' -> ('Nuncia','arcuata','arcuata')"""
    sem = re.sub(r"\s*\([^)]*\)\s*", " ", n)
    w = sem.split()
    return (w[0], w[1] if len(w) > 1 else "", w[2] if len(w) > 2 else None)


def especie_de(n):
    """Nome da especie a que o terminal pertence (sem a subespecie)."""
    g, e, ss = partes_nome(n)
    return f"{g} {e}"


def calcular_endemismo(mods):
    """Acrescenta a cada modulo:
       spp        = numero de especies distintas
       end_local  = endemicas de UMA SO area (a marca ** da lista)
       end_global = endemicas do MODULO INTEIRO (nao ocorrem em nenhum outro
                    continente / pais detalhado)
    Os 4 paises detalhados pertencem a um continente: suas especies contam
    para o continente na hora de decidir o endemismo continental.
    """
    PROV_CONT = {"br": "sa", "ve": "sa", "id": "as", "us": "na"}
    # o modulo fantasma nao e um continente: fica fora de toda comparacao
    CONT = {c["id"] for c in CONTINENTES if not c.get("fantasma")}
    GHOST = {c["id"] for c in CONTINENTES if c.get("fantasma")}

    # especies por "regiao do mundo" (continente), somando os detalhados
    spp_regiao = {c: set() for c in CONT}
    for m in mods:
        reg = m["id"] if m["id"] in CONT else PROV_CONT.get(m["id"])
        if not reg:
            continue
        for a in m["areas"]:
            for s in a["especies"]:
                spp_regiao[reg].add(s["n"])

    # especies por modulo (para os paises detalhados)
    spp_modulo = {m["id"]: {s["n"] for a in m["areas"] for s in a["especies"]}
                  for m in mods}

    for m in mods:
        mid = m["id"]
        spp = spp_modulo[mid]

        if mid in GHOST:
            # Nomina dubia: sem procedencia, logo sem endemismo possivel.
            m["spp"] = len(spp)
            m["end_global"] = None
            m["end_local"] = None
            m["nivel_local"] = "limbo"
            subsp = {n for n in spp if partes_nome(n)[2]}
            m["monotipicas"] = len(spp) - len(subsp)
            m["subespecies"] = len(subsp)
            m["politipicas"] = len({especie_de(n) for n in subsp})
            continue

        if mid in CONT:
            # Universo do continente = seus paises + os paises detalhados
            # que ficam nele (Brasil/Venezuela na America do Sul, etc.).
            spp = spp_regiao[mid]
            fora = set()
            for c in CONT:
                if c != mid:
                    fora |= spp_regiao[c]
            rotulo = "país"
        else:
            fora = set()
            for outro in mods:
                if outro["id"] != mid and outro["id"] != "gh":
                    fora |= spp_modulo[outro["id"]]
            rotulo = "estado" if m["unidade"] == "estados" else "província"

        m["spp"] = len(spp)
        m["end_global"] = len(spp - fora)

        # endemicos de UMA area real; a area "resto" (sem estado) nao conta.
        m["end_local"] = sum(1 for a in m["areas"] if not a.get("resto")
                             for s in a["especies"] if s["e"])
        if mid in CONT:
            # um taxon endemico de um pais detalhado deste continente e,
            # tambem, endemico de um so pais -> soma ao end_local do continente.
            for o in mods:
                if PROV_CONT.get(o["id"]) == mid:
                    m["end_local"] += len(spp_modulo[o["id"]] - fora)
        m["nivel_local"] = rotulo

        # Decomposicao dos terminais: monotipicas + subespecies.
        subsp = {n for n in spp if partes_nome(n)[2]}
        m["monotipicas"] = len(spp) - len(subsp)
        m["subespecies"] = len(subsp)
        m["politipicas"] = len({especie_de(n) for n in subsp})

        if mid in CONT:
            # paises detalhados deste continente, listados em aba propria
            m["detalhados"] = [
                {"id": o["id"], "nome": o["nome"],
                 "cod": next((p2["cod_pais"] for p2 in PROVINCIAS if p2["id"] == o["id"]), ""),
                 "spp": len(spp_modulo[o["id"]]), "areas": len(o["areas"])}
                for o in mods if PROV_CONT.get(o["id"]) == mid
            ]
            # quanto os cards visiveis somam (paises nao-detalhados)
            m["spp_cards"] = len({s["n"] for a in m["areas"] for s in a["especies"]})


# ---------------------------------------------------------------------------
# CACHE-BUSTING POR ARQUIVO.
# O navegador cacheia por URL. Trocar o PNG no disco nao muda a URL, entao ele
# serve a versao velha — e esta certo, nao tem como saber que mudou. Uma versao
# GLOBAL (?v=2 em tudo) resolveria, mas invalidaria TODOS os escudos por causa
# de um. Aqui gravamos o mtime de CADA escudo: quem nao mudou mantem a mesma
# URL (fica em cache), so o que mudou ganha URL nova.
def versoes_escudos(pasta=None):
    """{'BR-RJ': 1737052800, 'AGO': 1737052801, ...} — mtime de cada .png.

    FLUXO LOCAL x SERVIDOR: no servidor os escudos ficam todos juntos em
    small-shields/. Localmente, depois de subir cada um, ele e arquivado em
    small-shields/feitos/ — de modo que a raiz guarda so o que ainda nao subiu
    (ou foi refeito). Varrer so a raiz deixaria de fora tudo que ja foi subido,
    e a pagina pediria a URL sem ?v= justamente para esses — que e a URL velha
    em cache. Por isso varremos as DUAS pastas: juntas, espelham o servidor.
    Se um codigo estiver nas duas (refeito), vale o mtime MAIOR: o da raiz.
    """
    pasta = pasta or PASTA_SMALL
    v = {}
    achou_alguma = False
    for dirpath in (os.path.join(pasta, SUBPASTA_FEITOS), pasta):   # raiz por ultimo: prevalece
        if not os.path.isdir(dirpath):
            continue
        achou_alguma = True
        for nome in os.listdir(dirpath):
            if not nome.lower().endswith("." + EXT):
                continue
            cod = nome[: -(len(EXT) + 1)]
            try:
                m = int(os.path.getmtime(os.path.join(dirpath, nome)))
            except OSError:
                continue
            if m >= v.get(cod, 0):
                v[cod] = m
    if not achou_alguma:
        print(f"[aviso] pasta '{pasta}' nao encontrada; escudos sem cache-busting.",
              file=sys.stderr)
    return v


def main():
    entrada = sys.argv[1] if len(sys.argv) > 1 else "zlist.html"
    saida = sys.argv[2] if len(sys.argv) > 2 else "checkdrik.json"

    mods, descartes, todos_zlist = parse(entrada)
    for m in mods:
        for a in m["areas"]:
            a["especies"].sort(key=lambda s: s["n"])
    calcular_endemismo(mods)

    # taxons mapeados em area real (exclui o limbo fantasma)
    contados = {s["n"] for m in mods if m["id"] != "gh"
                for a in m["areas"] for s in a["especies"]}

    # --- Esquemas alternativos para Rússia e Turquia (paises transcontinentais) ---
    # A pagina recalcula Europa/Asia/Eurasia conforme o esquema escolhido, entao
    # precisa saber quais taxons pertencem a cada um desses paises.
    def _spp(mid):
        m = next(x for x in mods if x["id"] == mid)
        return sorted({s["n"] for a in m["areas"] for s in a["especies"]})

    ea_mod = next((m for m in mods if m["id"] == "ea"), None)
    if ea_mod:
        rus = {s["n"] for a in ea_mod["areas"] if a["cod"] == "RUS"
               for s in a["especies"]}
        tur = {s["n"] for a in ea_mod["areas"] if a["cod"] == "TUR"
               for s in a["especies"]}

        # Compartilhamento com cada vizinho, para o painel de afinidade.
        def vizinhos(alvo):
            out = []
            for cid in ("eu", "as"):
                mod = next(m for m in mods if m["id"] == cid)
                for a in mod["areas"]:
                    n = len(alvo & {s["n"] for s in a["especies"]})
                    if n:
                        out.append({"nome": a["nome"], "cod": a["cod"],
                                    "lado": cid, "n": n})
            out.sort(key=lambda x: -x["n"])
            return out[:10]

        set_eu, set_as = set(_spp("eu")), set(_spp("as")) | set(_spp("id"))
        def perfil(alvo):
            e, a = len(alvo & set_eu), len(alvo & set_as)
            return {"total": len(alvo), "europa": e, "asia": a,
                    "exclusivos": len(alvo - set_eu - set_as),
                    "indice_eu": round(100 * e / (e + a)) if (e + a) else 0,
                    "vizinhos": vizinhos(alvo)}

        esquemas = {
            "rus": sorted(rus), "tur": sorted(tur),
            "uni_eu": sorted(set_eu), "uni_as": sorted(set_as),
            "perfil": {"rus": perfil(rus), "tur": perfil(tur)},
        }
    else:
        esquemas = {}
    gh = next((m for m in mods if m["id"] == "gh"), None)
    dubia = {s["n"] for a in gh["areas"] for s in a["especies"]} if gh else set()
    # so conta como "sem localidade" quem NAO aparece em nenhuma area mapeada
    sem_loc = {k: sorted(set(v) - contados) for k, v in descartes["sem_loc"].items()}
    sem_loc = {k: v for k, v in sem_loc.items() if v}
    n_sem_loc = len({n for v in sem_loc.values() for n in v})

    dados = {
        "fonte": "",
        "atualizado": datetime.date.today().isoformat(),
        "esquemas": esquemas,
        "conciliacao": {
            "tw_total": TW_TOTAL,                 # nomenclatura no TaxonWorks
            "zlist": len(todos_zlist),            # viventes com algum registro
            "fora_do_zlist": TW_TOTAL - len(todos_zlist),
            "nomina_dubia": len(dubia),
            "sem_localidade": n_sem_loc,
            "sem_localidade_detalhe": {k: len(v) for k, v in sem_loc.items()},
            "checkdrik": len(contados),
        },
        "modulos": mods,
        # mtime de cada escudo -> a pagina usa como ?v= por arquivo, de modo que
        # trocar um PNG so invalide o cache DAQUELE, e nao de todos.
        "escudo_v": versoes_escudos(),
    }
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)

    for m in mods:
        eg = "   —" if m["end_global"] is None else f"{m['end_global']:4}"
        el = "   —" if m["end_local"] is None else f"{m['end_local']:4}"
        print(f"{m['nome']:26} {len(m['areas']):3} {m['unidade']:11} "
              f"{m['spp']:5} term ({m['monotipicas']:4} mono + {m['subespecies']:3} subsp "
              f"de {m['politipicas']:3} politip)  "
              f"{eg} end.mod  {el} end.{m['nivel_local']}")
    print(f"-> {saida}")


if __name__ == "__main__":
    main()
