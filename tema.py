"""Paletas temáticas e estilos Qt."""
TEMAS={
"Midnight Cyan":dict(bg="#0B1020",panel="#151D31",panel2="#1C2740",text="#EDF3FF",muted="#9AA8C2",accent="#00D5E8",good="#35D39A",bad="#FF647C",border="#293650"),
"Ocean Blue":dict(bg="#0B1724",panel="#13283B",panel2="#1B354C",text="#ECF7FF",muted="#9BB9CC",accent="#48B9FF",good="#52D6A4",bad="#FF748C",border="#29465F"),
"Purple Night":dict(bg="#151020",panel="#211A35",panel2="#2D2445",text="#F5EEFF",muted="#B5A6CC",accent="#B68CFF",good="#6FE0B5",bad="#FF789C",border="#40345B"),
"Forest":dict(bg="#0D1914",panel="#172820",panel2="#20372B",text="#ECF8F0",muted="#A2BBAA",accent="#62D69A",good="#62D69A",bad="#FF7B85",border="#2C4837"),
"Rose":dict(bg="#1C1119",panel="#2B1B29",panel2="#3A2536",text="#FFF0F7",muted="#C2A7B8",accent="#FF7DB7",good="#72DDB0",bad="#FF7187",border="#52364B"),
"Light":dict(bg="#F3F6FB",panel="#FFFFFF",panel2="#E8EEF7",text="#172238",muted="#65748B",accent="#087EBA",good="#138A62",bad="#D83955",border="#D7E0EC"),
"Sand":dict(bg="#F6F1E8",panel="#FFFCF6",panel2="#EDE4D5",text="#322A20",muted="#827564",accent="#B56C28",good="#397A54",bad="#C84949",border="#DED2BE")}
def stylesheet(nome):
    """Produz stylesheet global a partir das cores escolhidas."""
    c=TEMAS[nome]
    return f'QWidget{{background:{c["bg"]};color:{c["text"]};font-family:"Segoe UI";font-size:13px}} QFrame#panel{{background:{c["panel"]};border:1px solid {c["border"]};border-radius:13px}} QLabel#heading{{font-size:25px;font-weight:800}} QLabel#title{{font-size:16px;font-weight:700}} QLabel#muted{{color:{c["muted"]}}} QPushButton{{background:{c["panel2"]};border:1px solid {c["border"]};border-radius:8px;padding:7px 10px;min-height:30px;max-height:38px;font-weight:600}} QPushButton:hover{{border-color:{c["accent"]}}} QPushButton#primary{{background:{c["accent"]};color:{c["bg"]};border:0}} QPushButton#danger{{color:{c["bad"]}}} QLineEdit,QComboBox,QDateEdit{{background:{c["panel2"]};border:1px solid {c["border"]};border-radius:8px;padding:8px;min-height:20px}} QTableWidget{{background:{c["panel"]};alternate-background-color:{c["panel2"]};gridline-color:{c["border"]};border:1px solid {c["border"]};border-radius:10px}} QHeaderView::section{{background:{c["panel2"]};color:{c["muted"]};border:0;padding:9px;font-weight:600}} QProgressBar{{background:{c["panel2"]};border:0;border-radius:5px;text-align:center;height:13px}} QProgressBar::chunk{{background:{c["accent"]};border-radius:5px}}'
