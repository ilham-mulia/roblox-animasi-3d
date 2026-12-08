"""Cast of 'Kucing Adalah Wali Kota Di Sini'. usage: .venv/Scripts/python projects/kucing-walikota/make_cast.py"""
import json, os
P = "projects/kucing-walikota"
C = {
  # narator "Si Hatchi": alergi kucing; jaket kuning mustard, satu-satunya kuning terang di kota
  "aku":      {"skin": "#d9a27a", "hair": {"style": "spikyTop", "color": "#2a1c14"},
               "outfit": {"torso": {"kind": "varsity", "color": "#e8b020", "strip": "#f4f2ee", "trim": "#7a5410"},
                          "sleeves": {"color": "#e8b020", "cuff": "#f4f2ee"}, "legs": {"color": "#2e4a7a", "shoes": "#f4f4f4"}}},
  # Ibu: daster batik ungu-merah (plaid), rambut sanggul
  "ibu":      {"skin": "#c98e68", "hair": {"style": "bun", "color": "#1c1412"},
               "outfit": {"torso": {"kind": "plaid", "color": "#8a3a7a", "color2": "#e07a9a"},
                          "sleeves": {"color": "#8a3a7a", "length": 0.5}, "legs": {"color": "#5a2a52", "shoes": "#2a1a1a"}}},
  # Nenek: rambut putih sanggul, kebaya hijau tua
  "nenek":    {"skin": "#b98562", "hair": {"style": "bun", "color": "#eceae4"},
               "outfit": {"torso": {"kind": "coat", "color": "#2e6a4a", "trim": "#e0b040"},
                          "legs": {"color": "#6a4a2a", "shoes": "#1a1410"}}},
  # Pak Broto: kurir paket, helm oranye (beanie), jaket oranye
  "broto":    {"skin": "#a8744e", "hair": {"style": "beanie", "color": "#f07a1a"},
               "outfit": {"torso": {"kind": "plain", "color": "#e8641a"},
                          "sleeves": {"color": "#e8641a", "cuff": "#2a2a2e"}, "legs": {"color": "#3a3a40", "shoes": "#111111"}}},
  # Bu Broto: istri yang naruh keju
  "buBroto":  {"skin": "#d6a676", "hair": {"style": "long", "color": "#3a2418"},
               "outfit": {"torso": {"kind": "stripes", "color": "#f2e8d8", "color2": "#3a8ad0", "bands": 5},
                          "sleeves": {"color": "#f2e8d8", "length": 0.5}, "legs": {"color": "#2b3a67", "shoes": "#1a1a1a"}}},
  # Pak polisi
  "polisi":   {"skin": "#b98562", "hair": {"style": "sidePart", "color": "#1c1a1a"},
               "outfit": {"torso": {"kind": "coat", "color": "#6a5a3a", "trim": "#f2d040"},
                          "legs": {"color": "#3a3226", "shoes": "#111111"}}},
  # pemadam kebakaran
  "pemadam":  {"skin": "#8a5a3a", "hair": {"style": "beanie", "color": "#d8d8dc"},
               "outfit": {"torso": {"kind": "plain", "color": "#2a3e6a"},
                          "sleeves": {"color": "#2a3e6a", "cuff": "#f2e040"}, "legs": {"color": "#2a3e6a", "shoes": "#111111"}}},
  # Bu Imah, penjual ikan di pasar
  "penjual":  {"skin": "#c98e68", "hair": {"style": "rainHat", "color": "#d8c088"},
               "outfit": {"torso": {"kind": "plain", "color": "#3a9a8a"},
                          "sleeves": {"color": "#3a9a8a", "length": 0.5}, "legs": {"color": "#e8e0d0", "length": 0.6, "shoes": "#3a3a3a"}}},
  # pengantin
  "pengantinP": {"skin": "#d9a27a", "hair": {"style": "sidePart", "color": "#1c1412"},
               "outfit": {"torso": {"kind": "coat", "color": "#f4f0e6", "trim": "#d8b040"},
                          "legs": {"color": "#f4f0e6", "shoes": "#2a2a2a"}}},
  "pengantinW": {"skin": "#e0b08a", "hair": {"style": "bun", "color": "#1c1412"},
               "outfit": {"torso": {"kind": "coat", "color": "#c8243a", "trim": "#f2d040"},
                          "legs": {"color": "#c8243a", "shoes": "#f2d040"}}},
  # anak-anak yang ngejek "Si Hatchi"
  "anak1":    {"skin": "#e0b08a", "hair": {"style": "ponytail", "color": "#3a2418"},
               "outfit": {"torso": {"kind": "plain", "color": "#e8508a"},
                          "sleeves": {"color": "#e8508a", "length": 0.4}, "legs": {"color": "#f4f2ee", "length": 0.55, "shoes": "#ffffff"}}},
  "anak2":    {"skin": "#8a5a3a", "hair": {"style": "curly", "color": "#1c1a1a"},
               "outfit": {"torso": {"kind": "stripes", "color": "#4ab04a", "color2": "#f4f2ee", "bands": 4},
                          "sleeves": {"color": "#4ab04a", "length": 0.4}, "legs": {"color": "#3a3a46", "length": 0.55, "shoes": "#141826"}}},
}
full = dict(C); full["pemadam2"] = C["pemadam"]
# extra townspeople for the market crowd that bows together (not on the sheets)
WARGA = [("sidePart", "#2a1c14", "plain", "#c84a3a", "#3a3a46"), ("long", "#3a2418", "stripes", "#f2e8d8", "#2b3a67"), ("tufts", "#8a8a90", "coat", "#5a6a7a", "#3a3a40"),
         ("bob", "#1c1412", "plaid", "#3a8a5a", "#2e3a34"), ("bald", "#1c1412", "plain", "#7a4ac0", "#2a2a2e"), ("rainHat", "#d8c088", "plain", "#d8a030", "#4a3a2c")]
for i, (st, hc, kind, col, legs) in enumerate(WARGA):
    torso = {"kind": kind, "color": col}
    if kind in ("stripes", "plaid"): torso["color2"] = "#3a8ad0" if kind == "stripes" else "#1e4a2e"
    if kind == "stripes": torso["bands"] = 5
    if kind == "coat": torso["trim"] = "#e0b040"
    full[f"warga{i + 1}"] = {"skin": ["#c98e68", "#e0b08a", "#a8744e", "#d6a676", "#8a5a3a", "#d9a27a"][i], "hair": {"style": st, "color": hc},
                             "outfit": {"torso": torso, "legs": {"color": legs, "shoes": "#1a1a1a"}}}
json.dump(full, open(f"{P}/cast.json", "w"), indent=1)
for sub, keys in [("sheet_a", ["aku", "ibu", "nenek", "broto", "buBroto"]), ("sheet_b", ["polisi", "pemadam", "penjual", "pengantinP", "pengantinW"]),
                  ("sheet_c", ["anak1", "anak2"])]:
    os.makedirs(f"{P}/{sub}", exist_ok=True)
    json.dump({k: C[k] for k in keys}, open(f"{P}/{sub}/cast.json", "w"), indent=1)
print("ok", len(full))
