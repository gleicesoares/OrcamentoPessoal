"""Geração de relatórios financeiros em PDF usando ReportLab."""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import mm
from telas.principal import MESES, moeda

def gerar_pdf(repo, ano, mes, caminho, nome_usuario="Usuário"):
    """Gera PDF mensal com resumo, despesas por categoria e transações."""
    receitas, despesas, saldo = repo.resumo_mes(ano, mes)
    itens = repo.lancamentos_mes(ano, mes)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Brand", parent=styles["Title"], textColor=colors.HexColor("#087EBA"), fontSize=21, leading=26))
    story=[Paragraph("Orçamento Pessoal Pro",styles["Brand"]),
           Paragraph(f"Relatório financeiro • {MESES[mes-1]} de {ano}",styles["Heading2"]),
           Paragraph(f"Perfil: {nome_usuario}",styles["Normal"]),Spacer(1,8)]
    summary=[["Indicador","Total"],["Receitas",moeda(receitas)],["Despesas",moeda(despesas)],["Saldo",moeda(saldo)]]
    t=Table(summary,colWidths=[90*mm,70*mm])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#14243A")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
      ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#D8E0EA")),
      ("BACKGROUND",(0,1),(-1,-1),colors.HexColor("#F5F8FC")),("ALIGN",(1,1),(1,-1),"RIGHT"),("PADDING",(0,0),(-1,-1),8)]))
    story += [t,Spacer(1,10),Paragraph("Despesas por categoria",styles["Heading2"])]
    cats=[["Categoria","Total"]] + [[n,moeda(v)] for n,v in repo.despesas_categoria(ano,mes)]
    ct=Table(cats,colWidths=[90*mm,70*mm],repeatRows=1)
    ct.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#087EBA")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
      ("GRID",(0,0),(-1,-1),.4,colors.HexColor("#D8E0EA")),("ALIGN",(1,1),(1,-1),"RIGHT"),("PADDING",(0,0),(-1,-1),6)]))
    story += [ct,Spacer(1,10),Paragraph("Movimentações",styles["Heading2"])]
    rows=[["Data","Descrição","Categoria","Tipo","Valor"]]
    for x in itens:
        rows.append([x.data.strftime("%d/%m/%Y"),x.descricao[:32],x.categoria_nome,x.tipo.title(),moeda(x.valor_centavos if x.tipo=="receita" else -x.valor_centavos)])
    tr=Table(rows,colWidths=[23*mm,49*mm,37*mm,23*mm,33*mm],repeatRows=1)
    tr.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#14243A")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
      ("GRID",(0,0),(-1,-1),.35,colors.HexColor("#D8E0EA")),("ALIGN",(4,1),(4,-1),"RIGHT"),("FONTSIZE",(0,0),(-1,-1),8),
      ("PADDING",(0,0),(-1,-1),5),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F5F8FC")])]))
    story += [tr,Spacer(1,10),Paragraph("Gerado localmente pelo Orçamento Pessoal Pro.",styles["Italic"])]
    doc=SimpleDocTemplate(caminho,pagesize=A4,rightMargin=15*mm,leftMargin=15*mm,topMargin=15*mm,bottomMargin=15*mm)
    doc.build(story)
