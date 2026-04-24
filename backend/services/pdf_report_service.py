from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak)
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics.charts.barcharts import HorizontalBarChart, VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.legends import Legend
from reportlab.graphics import renderPDF
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

def generate_resume_pdf(analysis_data: dict, user_name: str) -> BytesIO:
    buffer = BytesIO()
    
    # Setup document
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
        title="AI Resume Analysis Report",
        author="AI Resume Analyzer"
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=10
    )
    
    h2_style = ParagraphStyle(
        'H2Style',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#3B82F6'),
        spaceBefore=15,
        spaceAfter=10
    )
    
    normal_style = styles['Normal']
    normal_style.textColor = colors.HexColor('#475569')
    
    elements = []
    
    # 1. HEADER
    header_data = [[
        Paragraph(f"<b>AI Resume Analyzer</b>", styles['Normal']), 
        Paragraph(f"<font color='#64748B'>Report ID: {analysis_data.get('_id', 'N/A')}</font>", ParagraphStyle('R', alignment=TA_RIGHT))
    ]]
    header_table = Table(header_data, colWidths=[10*cm, 7*cm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8F9FA')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('LINEBELOW', (0,0), (-1,-1), 2, colors.HexColor('#3B82F6')),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # 2. CANDIDATE BOX
    job_level = analysis_data.get('job_level', 'Professional')
    dt_str = analysis_data.get('created_at', 'Recently')
    if hasattr(dt_str, 'strftime'):
        dt_str = dt_str.strftime('%Y-%m-%d %H:%M')
        
    candidate_data = [[
        Paragraph(f"<font size=14><b>{user_name}</b></font><br/>Target Level: {job_level}<br/>Generated: {dt_str}", normal_style)
    ]]
    candidate_table = Table(candidate_data, colWidths=[17*cm])
    candidate_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#EFF6FF')),
        ('PADDING', (0,0), (-1,-1), 15),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#BFDBFE')),
    ]))
    elements.append(candidate_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # 3. THREE SCORE BOXES
    match_score = analysis_data.get('match_score', 0)
    ats_score = analysis_data.get('ats_score', 0)
    semantic_score = analysis_data.get('semantic_score', 0)
    
    scores_data = [[
        Paragraph(f"<font size=28 color='white'><b>{match_score}%</b></font><br/><font color='white'>Match Score</font>", ParagraphStyle('C', alignment=TA_CENTER)),
        Paragraph(f"<font size=28 color='white'><b>{ats_score}%</b></font><br/><font color='white'>ATS Score</font>", ParagraphStyle('C', alignment=TA_CENTER)),
        Paragraph(f"<font size=28 color='white'><b>{semantic_score}%</b></font><br/><font color='white'>Semantic</font>", ParagraphStyle('C', alignment=TA_CENTER))
    ]]
    scores_table = Table(scores_data, colWidths=[5.5*cm, 5.5*cm, 5.5*cm], spaceBefore=10)
    scores_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), colors.HexColor('#3B82F6')), # Blue
        ('BACKGROUND', (1,0), (1,0), colors.HexColor('#10B981')), # Green
        ('BACKGROUND', (2,0), (2,0), colors.HexColor('#8B5CF6')), # Purple
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('PADDING', (0,0), (-1,-1), 15),
        ('BOX', (0,0), (0,0), 1, colors.white),
        ('BOX', (1,0), (1,0), 1, colors.white),
        ('BOX', (2,0), (2,0), 1, colors.white),
    ]))
    elements.append(scores_table)
    elements.append(Spacer(1, 1*cm))
    
    # 4. HORIZONTAL BAR CHART
    elements.append(Paragraph("Score Breakdown by Category", h2_style))
    
    s_scores = analysis_data.get('section_scores', {})
    bc_data = [
        s_scores.get('skills', 0),
        s_scores.get('experience', 0),
        s_scores.get('education', 0),
        ats_score
    ]
    
    drawing = Drawing(420, 160)
    bc = HorizontalBarChart()
    bc.x = 80
    bc.y = 20
    bc.height = 120
    bc.width = 300
    bc.data = [bc_data]
    bc.categoryAxis.categoryNames = ['Skills', 'Experience', 'Education', 'ATS']
    bc.valueAxis.valueMin = 0
    bc.valueAxis.valueMax = 100
    bc.valueAxis.valueStep = 20
    
    # Color logic
    for i, val in enumerate(bc_data):
        if val > 70:
            c = colors.HexColor('#10B981')
        elif val >= 50:
            c = colors.HexColor('#F59E0B')
        else:
            c = colors.HexColor('#EF4444')
        bc.bars[(0, i)].fillColor = c
        
    drawing.add(bc)
    elements.append(drawing)
    elements.append(Spacer(1, 0.5*cm))
    
    # 5. PIE CHART + SECTION SCORES 
    elements.append(Paragraph("Skills & Section Performance", h2_style))
    
    found_len = len(analysis_data.get('extracted_skills', []))
    missing_len = len(analysis_data.get('missing_skills', []))
    total_skills = max(found_len + missing_len, 1)
    
    d2 = Drawing(450, 160)
    
    # Left Pie
    pie = Pie()
    pie.x = 20
    pie.y = 30
    pie.width = 100
    pie.height = 100
    pie.data = [found_len, missing_len]
    pie.labels = [f"Found\n{int(found_len/total_skills*100)}%", f"Missing\n{int(missing_len/total_skills*100)}%"]
    pie.slices[0].fillColor = colors.HexColor('#10B981')
    pie.slices[1].fillColor = colors.HexColor('#EF4444')
    d2.add(pie)
    
    # Right Vertical Bars
    vbc = VerticalBarChart()
    vbc.x = 200
    vbc.y = 30
    vbc.width = 200
    vbc.height = 100
    v_data = [
        s_scores.get('skills', 0),
        s_scores.get('experience', 0),
        s_scores.get('projects', 0),
        s_scores.get('education', 0)
    ]
    vbc.data = [v_data]
    vbc.categoryAxis.categoryNames = ['Skills', 'Exp', 'Proj', 'Edu']
    vbc.valueAxis.valueMin = 0
    vbc.valueAxis.valueMax = 100
    vbc.valueAxis.valueStep = 25
    
    for i, val in enumerate(v_data):
        if val > 70: c = colors.HexColor('#10B981')
        elif val >= 50: c = colors.HexColor('#F59E0B')
        else: c = colors.HexColor('#EF4444')
        vbc.bars[(0, i)].fillColor = c
        
    d2.add(vbc)
    elements.append(d2)
    elements.append(Spacer(1, 0.5*cm))
    
    elements.append(PageBreak())
    
    # 6. SKILLS TABLE
    elements.append(Paragraph("Skills Analysis", h2_style))
    found = analysis_data.get('extracted_skills', [])[:12]
    missing = analysis_data.get('missing_skills', [])[:10]
    
    st_data = [["✓ Skills Found", "✗ Missing Skills"]]
    
    max_rows = max(len(found), len(missing))
    for i in range(max_rows):
        f_skill = found[i] if i < len(found) else ""
        m_skill = missing[i] if i < len(missing) else ""
        st_data.append([
            Paragraph(f"<font color='#047857'>{f_skill}</font>", normal_style) if f_skill else "",
            Paragraph(f"<font color='#B91C1C'>{m_skill}</font>", normal_style) if m_skill else ""
        ])
        
    st_table = Table(st_data, colWidths=[8.5*cm, 8.5*cm])
    t_style = [
        ('BACKGROUND', (0,0), (0,0), colors.HexColor('#D1FAE5')), # Light green
        ('BACKGROUND', (1,0), (1,0), colors.HexColor('#FEE2E2')), # Light red
        ('TEXTCOLOR', (0,0), (0,0), colors.HexColor('#065F46')),
        ('TEXTCOLOR', (1,0), (1,0), colors.HexColor('#991B1B')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
    ]
    
    for i in range(1, max_rows + 1):
        bg = colors.HexColor('#F8FAFC') if i % 2 == 0 else colors.white
        t_style.append(('BACKGROUND', (0,i), (-1,i), bg))
        
    st_table.setStyle(TableStyle(t_style))
    elements.append(st_table)
    elements.append(Spacer(1, 1*cm))
    
    # 7. SUGGESTIONS LIST
    elements.append(Paragraph("Top Improvement Suggestions", h2_style))
    suggestions = analysis_data.get('suggestions', [])[:8]
    sug_data = []
    
    for i, sug in enumerate(suggestions):
        sug_data.append([
            Paragraph(f"<b>{i+1}.</b>", normal_style),
            Paragraph(sug, normal_style)
        ])
        
    if sug_data:
        sug_table = Table(sug_data, colWidths=[1*cm, 16*cm])
        s_style = [
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 8),
        ]
        for i in range(len(sug_data)):
            bg = colors.HexColor('#F8FAFC') if i % 2 == 0 else colors.white
            s_style.append(('BACKGROUND', (0,i), (-1,i), bg))
        sug_table.setStyle(TableStyle(s_style))
        elements.append(sug_table)
    else:
        elements.append(Paragraph("No suggestions generated.", normal_style))
        
    elements.append(Spacer(1, 1*cm))
    
    # 8. ATS ANALYSIS TABLE
    elements.append(Paragraph("ATS Processing Metrics", h2_style))
    metrics = analysis_data.get('ats_metrics', {})
    
    ats_data = [["Metric", "Value"]]
    ats_rows = [
        ("ATS Accessibility", f"{ats_score}%"),
        ("Keyword Match Density", metrics.get('keyword_density', 'N/A')),
        ("Action Verbs Used", metrics.get('action_verbs', 'N/A')),
        ("Weak Words Found", metrics.get('weak_words_count', 'N/A')),
        ("Semantic Relevance", f"{semantic_score}%"),
        ("Selection Probability", f"{analysis_data.get('selection_probability', 'N/A')}")
    ]
    
    for row in ats_rows:
        ats_data.append([Paragraph(row[0], normal_style), Paragraph(str(row[1]), normal_style)])
        
    ats_table = Table(ats_data, colWidths=[8.5*cm, 8.5*cm])
    ats_style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#3B82F6')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
    ])
    
    for i in range(1, len(ats_data)):
        bg = colors.HexColor('#F8FAFC') if i % 2 == 0 else colors.white
        ats_style.add('BACKGROUND', (0,i), (-1,i), bg)
        
    ats_table.setStyle(ats_style)
    elements.append(ats_table)
    
    # FOOTER FUNCTION
    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.HexColor('#94A3B8'))
        
        # Left
        canvas.drawString(2*cm, 1*cm, "AI Resume Analyzer — Confidential")
        
        # Center
        import datetime
        dt = datetime.datetime.now().strftime("%Y-%m-%d")
        canvas.drawCentredString(A4[0]/2, 1*cm, f"Generated on {dt}")
        
        # Right
        canvas.drawRightString(A4[0] - 2*cm, 1*cm, f"Page {doc.page}")
        canvas.restoreState()
        
    # Build Document
    doc.build(elements, onFirstPage=add_page_number, onLaterPages=add_page_number)
    
    buffer.seek(0)
    return buffer
