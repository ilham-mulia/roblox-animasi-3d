import json, os
P = "projects/naga-menara"
C = {
  # narator: anak cegukan, "Si Jam Rusak" -> jaket biru langit, satu-satunya yang pakai biru ini
  "aku":     {"skin": "#d9a27a", "hair": {"style": "curly", "color": "#2a1c14"},
              "outfit": {"torso": {"kind": "varsity", "color": "#2f7fe0", "strip": "#f4f2ee", "trim": "#173c78"},
                         "sleeves": {"color": "#2f7fe0", "cuff": "#f4f2ee"}, "legs": {"color": "#3a3a46", "shoes": "#141826"}}},
  # Ibu: mantel hijau, kancing merah (syal merah = prop di adegan)
  "ibu":     {"skin": "#c98e68", "hair": {"style": "long", "color": "#1c1412"},
              "outfit": {"torso": {"kind": "coat", "color": "#3f8a6a", "trim": "#d03a2e"},
                         "legs": {"color": "#2e3a34", "shoes": "#1a1a1a"}}},
  # Bang Ojan: konten kreator, rambut pink, kaos hitam
  "ojan":    {"skin": "#e0b08a", "hair": {"style": "spikyTop", "color": "#ff5fa8"},
              "outfit": {"torso": {"kind": "plain", "color": "#1c1c22"},
                         "sleeves": {"color": "#1c1c22", "length": 0.4}, "legs": {"color": "#5a7ab0", "shoes": "#f4f4f4"}}},
  # orang di sebelah Ojan yang pegang es krim
  "eskrim":  {"skin": "#f0d0b0", "hair": {"style": "bob", "color": "#d89a3a"},
              "outfit": {"torso": {"kind": "stripes", "color": "#f4f2ee", "color2": "#7ac8e8", "bands": 5},
                         "sleeves": {"color": "#f4f2ee", "length": 0.4}, "legs": {"color": "#e8d8b0", "length": 0.55, "shoes": "#ffffff"}}},
  # Kakek Darmo, penjaga jam
  "darmo":   {"skin": "#b98562", "hair": {"style": "tufts", "color": "#ece8e0"},
              "outfit": {"torso": {"kind": "coat", "color": "#7a5236", "trim": "#e0b040"},
                         "legs": {"color": "#4a3a2c", "shoes": "#1a1410"}}},
  # Pak Wali kota
  "pakwali": {"skin": "#c98e68", "hair": {"style": "sidePart", "color": "#8a8a90"},
              "outfit": {"torso": {"kind": "coat", "color": "#22305e", "trim": "#e8c050"},
                         "legs": {"color": "#22305e", "shoes": "#111111"}}},
  # pemadam kebakaran (dua orang, seragam sama)
  "pemadam": {"skin": "#8a5a3a", "hair": {"style": "beanie", "color": "#f2c230"},
              "outfit": {"torso": {"kind": "plain", "color": "#b8322a"},
                         "sleeves": {"color": "#b8322a", "cuff": "#f2e040"}, "legs": {"color": "#2a2a2e", "shoes": "#111111"}}},
  # pedagang pasar
  "pedagang": {"skin": "#d6a676", "hair": {"style": "rainHat", "color": "#d8c088"},
              "outfit": {"torso": {"kind": "plaid", "color": "#e07a2a", "color2": "#8a3e14"},
                         "sleeves": {"color": "#e07a2a", "length": 0.4}, "legs": {"color": "#3e4a3a", "shoes": "#2a2018"}}},
  # anak-anak yang ngejek
  "anak1":   {"skin": "#e0b08a", "hair": {"style": "ponytail", "color": "#3a2418"},
              "outfit": {"torso": {"kind": "plain", "color": "#8cc43c"},
                         "sleeves": {"color": "#8cc43c", "length": 0.4}, "legs": {"color": "#f4f2ee", "length": 0.55, "shoes": "#ffffff"}}},
  "anak2":   {"skin": "#c98e68", "hair": {"style": "spikyTop", "color": "#1c1a1a"},
              "outfit": {"torso": {"kind": "stripes", "color": "#7a4ac0", "color2": "#f2c230", "bands": 4},
                         "sleeves": {"color": "#7a4ac0", "length": 0.4}, "legs": {"color": "#2b3a67", "length": 0.55, "shoes": "#141826"}}},
}
full = dict(C); full["pemadam2"] = C["pemadam"]
G = "#76726e"
full["ojanAbu"] = {"skin": G, "hair": {"style": "spikyTop", "color": "#5a5652"}, "outfit": {"torso": {"kind": "plain", "color": "#5e5a56"}, "sleeves": {"color": "#5e5a56", "length": 0.4}, "legs": {"color": "#6a6662", "shoes": "#f4f4f4"}}}
json.dump(full, open(f"{P}/cast.json", "w"), indent=1)
for sub, keys in [("sheet_a", ["aku", "ibu", "ojan", "eskrim", "darmo"]), ("sheet_b", ["pakwali", "pemadam", "pedagang", "anak1", "anak2"])]:
    os.makedirs(f"{P}/{sub}", exist_ok=True)
    json.dump({k: C[k] for k in keys}, open(f"{P}/{sub}/cast.json", "w"), indent=1)
print("ok")

