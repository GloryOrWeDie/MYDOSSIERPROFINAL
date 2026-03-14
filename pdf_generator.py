from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime


# ── Palette de couleurs ─────────────────────────────────────────────────────
BLEU_PRIMAIRE  = colors.HexColor("#1a3a5c")
BLEU_SECONDAIRE = colors.HexColor("#2563eb")
BLEU_CLAIR     = colors.HexColor("#dbeafe")
GRIS_FOND      = colors.HexColor("#f8fafc")
GRIS_LIGNE     = colors.HexColor("#e2e8f0")
VERT_ACCENT    = colors.HexColor("#059669")
BLANC          = colors.white
TEXTE_FONCE    = colors.HexColor("#1e293b")
TEXTE_GRIS     = colors.HexColor("#64748b")


def _styles():
    base = getSampleStyleSheet()
    return {
        "titre_principal": ParagraphStyle(
            "titre_principal", parent=base["Normal"],
            fontSize=22, textColor=BLANC, alignment=TA_CENTER,
            fontName="Helvetica-Bold", spaceAfter=4,
        ),
        "sous_titre": ParagraphStyle(
            "sous_titre", parent=base["Normal"],
            fontSize=11, textColor=BLEU_CLAIR, alignment=TA_CENTER,
            fontName="Helvetica", spaceAfter=2,
        ),
        "section": ParagraphStyle(
            "section", parent=base["Normal"],
            fontSize=11, textColor=BLANC, fontName="Helvetica-Bold",
            leftIndent=6, spaceAfter=2,
        ),
        "label": ParagraphStyle(
            "label", parent=base["Normal"],
            fontSize=9, textColor=TEXTE_GRIS, fontName="Helvetica-Bold",
            spaceAfter=1,
        ),
        "valeur": ParagraphStyle(
            "valeur", parent=base["Normal"],
            fontSize=10, textColor=TEXTE_FONCE, fontName="Helvetica",
            spaceAfter=2,
        ),
        "note": ParagraphStyle(
            "note", parent=base["Normal"],
            fontSize=8, textColor=TEXTE_GRIS, fontName="Helvetica-Oblique",
        ),
        "footer": ParagraphStyle(
            "footer", parent=base["Normal"],
            fontSize=7.5, textColor=TEXTE_GRIS, alignment=TA_CENTER,
        ),
        "tag_doc": ParagraphStyle(
            "tag_doc", parent=base["Normal"],
            fontSize=8.5, textColor=VERT_ACCENT, fontName="Helvetica-Bold",
        ),
    }


def _header_footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    # Footer
    canvas.setFillColor(GRIS_FOND)
    canvas.rect(0, 0, w, 1.1 * cm, fill=1, stroke=0)
    canvas.setFillColor(TEXTE_GRIS)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawCentredString(w / 2, 0.4 * cm,
        f"Dossier de location — Généré le {datetime.now().strftime('%d/%m/%Y')} — Page {doc.page}")
    canvas.restoreState()


def _section_header(story, title, styles):
    story.append(Spacer(1, 0.4 * cm))
    t = Table([[Paragraph(f"  {title}", styles["section"])]],
              colWidths=[17.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLEU_PRIMAIRE),
        ("ROWPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("BOX", (0, 0), (-1, -1), 0, BLANC),
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.2 * cm))


def _field(label, value, styles):
    if not value:
        value = "—"
    return [
        Paragraph(label, styles["label"]),
        Paragraph(str(value), styles["valeur"]),
    ]


def _two_cols(items, styles, col_width=8.5 * cm):
    rows = []
    pairs = list(items)
    for i in range(0, len(pairs), 2):
        left = pairs[i]
        right = pairs[i + 1] if i + 1 < len(pairs) else ("", "")
        cell_l = [Paragraph(left[0], styles["label"]),
                  Paragraph(left[1] or "—", styles["valeur"])]
        cell_r = [Paragraph(right[0], styles["label"]),
                  Paragraph(right[1] or "—", styles["valeur"])]
        row_data = [[cell_l, cell_r]]
        t = Table(row_data, colWidths=[col_width, col_width])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("BACKGROUND", (0, 0), (-1, -1), GRIS_FOND),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [GRIS_FOND]),
            ("GRID", (0, 0), (-1, -1), 0.5, GRIS_LIGNE),
            ("ROUNDEDCORNERS", [3, 3, 3, 3]),
        ]))
        rows.append(t)
        rows.append(Spacer(1, 2 * mm))
    return rows


def _docs_table(docs_dict, styles):
    all_items = []
    for categorie, docs in docs_dict.items():
        if docs:
            all_items.append((categorie, docs))
    if not all_items:
        return []

    rows_data = []
    for cat, docs in all_items:
        for doc in docs:
            rows_data.append([
                Paragraph(f"✓  {doc}", styles["tag_doc"]),
                Paragraph(cat, styles["note"]),
            ])

    t = Table(rows_data, colWidths=[11 * cm, 6.5 * cm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [BLANC, GRIS_FOND]),
        ("GRID", (0, 0), (-1, -1), 0.5, GRIS_LIGNE),
        ("BOX", (0, 0), (-1, -1), 1, GRIS_LIGNE),
    ]))
    return [t, Spacer(1, 3 * mm)]


def generate_dossier_pdf(data: dict, output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.8 * cm,
        title=f"Dossier de location — {data.get('prenom', '')} {data.get('nom', '')}",
        author="MonDossierPro",
    )

    styles = _styles()
    story = []

    # ── Page de garde ────────────────────────────────────────────────────────
    nom_complet = f"{data.get('civilite', '')} {data.get('prenom', '')} {data.get('nom', '')}".strip()
    now_str = datetime.now().strftime("%d/%m/%Y")

    cover_data = [[
        Paragraph("DOSSIER DE LOCATION", styles["titre_principal"]),
        Spacer(1, 0.25 * cm),
        Paragraph(nom_complet, ParagraphStyle(
            "nom_cover", fontSize=16, textColor=BLANC,
            alignment=TA_CENTER, fontName="Helvetica-Bold")),
        Spacer(1, 0.15 * cm),
        Paragraph(f"Constitué le {now_str}", styles["sous_titre"]),
    ]]

    cover_table = Table(cover_data, colWidths=[17.5 * cm])
    cover_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLEU_PRIMAIRE),
        ("TOPPADDING", (0, 0), (-1, -1), 20),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 20),
        ("BOX", (0, 0), (-1, -1), 2, BLEU_SECONDAIRE),
        ("ROUNDEDCORNERS", [6, 6, 6, 6]),
    ]))
    story.append(cover_table)
    story.append(Spacer(1, 0.5 * cm))

    # Résumé rapide
    loyer = data.get("loyer_demande", "")
    salaire = data.get("revenu_total", "") or data.get("salaire_net", "")
    adresse = data.get("adresse_logement", "")
    summary_rows = []
    if adresse:
        summary_rows.append(["Bien demandé", adresse])
    if loyer:
        summary_rows.append(["Loyer mensuel (CC)", f"{loyer} €"])
    if salaire:
        summary_rows.append(["Revenus nets mensuels", f"{salaire} €"])
    if data.get("date_entree"):
        summary_rows.append(["Entrée souhaitée", data["date_entree"]])

    if summary_rows:
        t = Table(summary_rows, colWidths=[5.5 * cm, 12 * cm])
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("TEXTCOLOR", (0, 0), (0, -1), BLEU_PRIMAIRE),
            ("TEXTCOLOR", (1, 0), (1, -1), TEXTE_FONCE),
            ("BACKGROUND", (0, 0), (-1, -1), BLEU_CLAIR),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [BLEU_CLAIR, BLANC]),
            ("GRID", (0, 0), (-1, -1), 0.5, GRIS_LIGNE),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(t)

    story.append(Spacer(1, 0.4 * cm))
    story.append(HRFlowable(width="100%", thickness=1, color=GRIS_LIGNE))

    # ── 1. Identité ──────────────────────────────────────────────────────────
    _section_header(story, "1. IDENTITÉ DU CANDIDAT", styles)
    story.extend(_two_cols([
        ("Civilité", data.get("civilite")),
        ("Nom", data.get("nom")),
        ("Prénom", data.get("prenom")),
        ("Date de naissance", data.get("date_naissance")),
        ("Lieu de naissance", data.get("lieu_naissance")),
        ("Nationalité", data.get("nationalite")),
        ("Téléphone", data.get("telephone")),
        ("E-mail", data.get("email")),
    ], styles))

    # ── 2. Logement actuel ───────────────────────────────────────────────────
    _section_header(story, "2. LOGEMENT ACTUEL", styles)
    adresse_complete = " ".join(filter(None, [
        data.get("adresse_actuelle"),
        data.get("code_postal_actuel"),
        data.get("ville_actuelle"),
    ]))
    story.extend(_two_cols([
        ("Adresse actuelle", adresse_complete or None),
        ("Situation actuelle", data.get("situation_actuelle")),
        ("Loyer / charge actuelle", f"{data.get('loyer_actuel', '')} €" if data.get("loyer_actuel") else None),
        ("", ""),
    ], styles))

    # ── 3. Situation professionnelle ─────────────────────────────────────────
    _section_header(story, "3. SITUATION PROFESSIONNELLE", styles)
    story.extend(_two_cols([
        ("Situation", data.get("situation_pro")),
        ("Profession", data.get("profession")),
        ("Employeur", data.get("employeur")),
        ("Adresse employeur", data.get("adresse_employeur")),
        ("Type de contrat", data.get("type_contrat")),
        ("Date de début", data.get("date_debut_contrat")),
        ("Salaire net mensuel", f"{data.get('salaire_net', '')} €" if data.get("salaire_net") else None),
        ("Autres revenus", f"{data.get('autres_revenus', '')} €" if data.get("autres_revenus") else None),
        ("Revenu total mensuel net", f"{data.get('revenu_total', '')} €" if data.get("revenu_total") else None),
        ("", ""),
    ], styles))

    # ── 4. Logement demandé ──────────────────────────────────────────────────
    _section_header(story, "4. LOGEMENT DEMANDÉ", styles)
    story.extend(_two_cols([
        ("Adresse du bien", data.get("adresse_logement")),
        ("Type de logement", data.get("type_logement")),
        ("Surface", f"{data.get('surface', '')} m²" if data.get("surface") else None),
        ("Loyer mensuel CC", f"{data.get('loyer_demande', '')} €" if data.get("loyer_demande") else None),
        ("Date d'entrée souhaitée", data.get("date_entree")),
        ("", ""),
    ], styles))

    # ── 5. Garant ────────────────────────────────────────────────────────────
    if data.get("has_garant") == "oui":
        _section_header(story, "5. GARANT", styles)
        garant_nom_complet = " ".join(filter(None, [
            data.get("garant_civilite"),
            data.get("garant_prenom"),
            data.get("garant_nom"),
        ]))
        story.extend(_two_cols([
            ("Identité du garant", garant_nom_complet or None),
            ("Lien avec le candidat", data.get("garant_lien")),
            ("Téléphone", data.get("garant_telephone")),
            ("E-mail", data.get("garant_email")),
            ("Adresse", data.get("garant_adresse")),
            ("Profession", data.get("garant_profession")),
            ("Employeur", data.get("garant_employeur")),
            ("Revenus nets mensuels", f"{data.get('garant_salaire', '')} €" if data.get("garant_salaire") else None),
        ], styles))

    # ── 6. Documents fournis ─────────────────────────────────────────────────
    num_section = "6" if data.get("has_garant") == "oui" else "5"
    _section_header(story, f"{num_section}. DOCUMENTS FOURNIS", styles)

    docs_dict = {}
    if data.get("docs_identite"):
        docs_dict["Pièce d'identité"] = data["docs_identite"]
    if data.get("docs_revenus"):
        docs_dict["Justificatifs de revenus"] = data["docs_revenus"]
    if data.get("docs_domicile"):
        docs_dict["Justificatifs de domicile"] = data["docs_domicile"]
    if data.get("docs_emploi"):
        docs_dict["Justificatifs d'emploi"] = data["docs_emploi"]

    if docs_dict:
        story.extend(_docs_table(docs_dict, styles))
    else:
        story.append(Paragraph("Aucun document spécifié.", styles["note"]))
        story.append(Spacer(1, 0.3 * cm))

    # ── Signature / Attestation ──────────────────────────────────────────────
    story.append(Spacer(1, 0.6 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=GRIS_LIGNE))
    story.append(Spacer(1, 0.3 * cm))

    attest_text = (
        f"Je soussigné(e), <b>{nom_complet}</b>, certifie sur l'honneur l'exactitude "
        f"des informations communiquées dans ce dossier et m'engage à fournir les "
        f"justificatifs correspondants à la demande du bailleur."
    )
    story.append(Paragraph(attest_text, ParagraphStyle(
        "attest", fontSize=9, textColor=TEXTE_GRIS,
        fontName="Helvetica-Oblique", leading=14, alignment=TA_LEFT
    )))
    story.append(Spacer(1, 1.2 * cm))

    sig_data = [[
        Paragraph("Fait à : ______________________", styles["note"]),
        Paragraph(f"Le : {now_str}", styles["note"]),
        Paragraph("Signature : ______________________", styles["note"]),
    ]]
    sig_table = Table(sig_data, colWidths=[5.8 * cm, 4 * cm, 7.7 * cm])
    sig_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(sig_table)

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
