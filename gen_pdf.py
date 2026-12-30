#!/usr/bin/env python3
"""Rigenera i PDF dei manuali Versilia Watt con la nuova tipografia.
Font: Bodoni Moda (titoli), Source Serif 4 (corpo), Archivo (etichette/UI).
Palette del sito: carta #faf5e8, inchiostro #241c16, secondario #44392f,
verde foglia #4a5f34, terracotta #9a5b2e, desk #ece4d0.
"""
import json, os
from fpdf import FPDF

FONTS = {
    "bodoni": "/home/user/accessori/fonts/bodoni.ttf",
    "ssf": "/home/user/accessori/fonts/ssf4.ttf",
    "archivo": "/home/user/accessori/fonts/archivo.ttf",
}
INK = (36, 28, 22)        # 241c16
SECONDARY = (68, 57, 47)  # 44392f
GREEN = (74, 95, 52)      # 4a5f34
TERRA = (154, 91, 46)     # 9a5b2e
PAPER = (250, 245, 232)   # faf5e8
DESK = (236, 228, 208)    # ece4d0

CONTENT = json.load(open("/tmp/manuali_content.json"))


class ManualePDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_y(10)
        self.set_font("archivo", "B", 7)
        self.set_text_color(*SECONDARY)
        self.cell(0, 5, "VERSILIA WATT · CER CAMAIORE", align="L")
        self.cell(0, 5, f"{self.page_no()}", align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(236, 228, 208)
        self.set_line_width(0.3)
        self.line(10, 16, self.w - 10, 16)
        self.ln(4)

    def footer(self):
        pass


def is_label(p):
    # etichette piccole in Archivo (UI): 7-9pt
    return p["font"] == "Arial" or (p["size"] and p["size"] <= 9 and p["font"] != "Bodoni Moda")


def is_title(p):
    return p["font"] == "Bodoni Moda" and (p["size"] and p["size"] >= 14)


def is_section_label(p):
    return p["font"] == "Arial" and p["bold"] and (p["size"] and p["size"] == 8)


def render(pdf, paras):
    for p in paras:
        txt = p["text"].replace("✎ ", "").replace("□", "[ ]")
        size = p["size"] or 10
        # scelta font
        if is_title(p):
            font, style = "bodoni", "B"
        elif is_label(p) or is_section_label(p):
            font, style = "archivo", ("B" if p["bold"] else "")
        else:
            font, style = "ssf", ("B" if p["bold"] else "")
        # colore
        if p["color"]:
            c = p["color"].upper()
            if c == "2B211A" or c == "241C16":
                col = INK
            elif c == "574A3F" or c == "44392F":
                col = SECONDARY
            elif c == "566B3F" or c == "4A5F34":
                col = GREEN
            elif c == "8F2F3B" or c == "9A5B2E":
                col = TERRA
            else:
                col = INK
        else:
            col = INK
        # font support: bodoni ha solo versione variable; fpdf2 usa il file come stile base.
        pdf.set_font(font, style, size)
        pdf.set_text_color(*col)
        # gestione wrapped multi-line
        # petit heading (label verde) -> spacing avanti
        if is_section_label(p) and p["color"] and p["color"].upper() in ("566B3F", "4A5F34"):
            pdf.ln(2)
        # body copy -> justify-ish left
        if font == "ssf" and size <= 11:
            pdf.multi_cell(0, size * 1.55, txt, align="L")
        else:
            pdf.multi_cell(0, size * 1.5, txt, align="L")
        pdf.ln(size * 0.35)


def build(name, paras, out):
    pdf = ManualePDF(orientation="P", unit="mm", format="A4")
    pdf.add_font("bodoni", "", FONTS["bodoni"])
    pdf.add_font("bodoni", "B", FONTS["bodoni"])
    pdf.add_font("ssf", "", FONTS["ssf"])
    pdf.add_font("ssf", "B", FONTS["ssf"])
    pdf.add_font("archivo", "", FONTS["archivo"])
    pdf.add_font("archivo", "B", FONTS["archivo"])
    pdf.set_auto_page_break(True, margin=16)
    pdf.set_margins(16, 16, 16)
    pdf.add_page()
    pdf.set_fill_color(*PAPER)
    pdf.rect(0, 0, pdf.w, pdf.h, style="F")
    render(pdf, paras)
    pdf.output(out)
    print("generato", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    build("Manuale_Capo_Redattore", CONTENT["Manuale_Capo_Redattore.docx"],
          "Manuale_Capo_Redattore.pdf")
    build("Manuale_Contabile", CONTENT["Manuale_Contabile.docx"],
          "Manuale_Contabile.pdf")
