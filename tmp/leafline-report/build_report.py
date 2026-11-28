from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_SECTION

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'output' / 'Leafline_Mini_Project_Report.docx'
GREEN = '315B43'
GREEN_DARK = '203D2D'
PALE = 'EAF1E8'
GOLD = 'BD9552'
INK = '28342B'
MUTED = '69756B'
LIGHT = 'F5F7F3'

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.top_margin, sec.bottom_margin = Inches(.78), Inches(.72)
sec.left_margin, sec.right_margin = Inches(.9), Inches(.82)
sec.header_distance, sec.footer_distance = Inches(.35), Inches(.35)
sec.different_first_page_header_footer = True

def set_cell_shading(cell, color):
    pr = cell._tc.get_or_add_tcPr()
    shd = pr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        pr.append(shd)
    shd.set(qn('w:fill'), color)

def set_cell_margins(cell, top=90, start=110, bottom=90, end=110):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    margins = tcPr.first_child_found_in('w:tcMar')
    if margins is None:
        margins = OxmlElement('w:tcMar')
        tcPr.append(margins)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = margins.find(qn('w:' + m))
        if node is None:
            node = OxmlElement('w:' + m)
            margins.append(node)
        node.set(qn('w:w'), str(v))
        node.set(qn('w:type'), 'dxa')

def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)

def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in('w:tcBorders')
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tcPr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        if edge in kwargs:
            tag = 'w:{}'.format(edge)
            element = borders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                borders.append(element)
            for key in ['val', 'sz', 'space', 'color']:
                if key in kwargs[edge]:
                    element.set(qn('w:' + key), str(kwargs[edge][key]))

def set_repeat_table_header(row):
    pr = row._tr.get_or_add_trPr()
    element = OxmlElement('w:tblHeader')
    element.set(qn('w:val'), 'true')
    pr.append(element)

def set_run_font(run, size=None, color=INK, bold=None, italic=None, name='Aptos'):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn('w:ascii'), name)
    run._element.get_or_add_rPr().rFonts.set(qn('w:hAnsi'), name)
    if size is not None: run.font.size = Pt(size)
    if color: run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic
    return run

def add_text(text='', style=None, align=None, before=0, after=6, line=1.12, keep=False):
    p = doc.add_paragraph(style=style)
    if text:
        r = p.add_run(text)
        set_run_font(r)
    if align is not None: p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before); pf.space_after = Pt(after); pf.line_spacing = line
    pf.keep_together = keep
    return p

def rich(text, style=None, align=None, after=6):
    p = doc.add_paragraph(style=style)
    if align is not None: p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.12
    p.paragraph_format.keep_together = True
    # Each entry is (text, bold, italic, color)
    for part in text:
        value, bold, italic, color = part
        set_run_font(p.add_run(value), bold=bold, italic=italic, color=color or INK)
    return p

def heading(text, level=1):
    p = doc.add_paragraph(style=f'Heading {level}')
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(10 if level == 2 else 1)
    p.paragraph_format.space_after = Pt(5 if level == 2 else 8)
    r = p.add_run(text); set_run_font(r, size=14 if level == 1 else 11, bold=True, color=GREEN if level == 1 else GREEN_DARK)
    return p

def new_page():
    doc.add_page_break()

def table(headers, rows, widths=None, font_size=9, first_col_bold=False):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if widths:
        for col, width in zip(t.columns, widths): col.width = Inches(width)
    for i, val in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = str(val); set_cell_shading(c, GREEN)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(c)
        for p in c.paragraphs:
            p.paragraph_format.space_after = Pt(0)
            for r in p.runs: set_run_font(r, size=font_size, color='FFFFFF', bold=True)
        set_cell_border(c, bottom={'val':'single','sz':'4','color':GREEN})
    set_repeat_table_header(t.rows[0])
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        if widths:
            for c, w in zip(cells, widths): c.width = Inches(w)
        for i, value in enumerate(row):
            c = cells[i]; c.text = str(value); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(c, 80, 105, 80, 105)
            if ri % 2 == 1: set_cell_shading(c, LIGHT)
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.05
                for r in p.runs: set_run_font(r, size=font_size, bold=(first_col_bold and i == 0), color=INK)
            set_cell_border(c, bottom={'val':'single','sz':'3','color':'DFE6DD'})
    return t

def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(8)
    set_run_font(p.add_run(text), size=8.5, italic=True, color=MUTED)

def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Inches(.23); p.paragraph_format.first_line_indent = Inches(-.14)
    p.paragraph_format.space_after = Pt(3); p.paragraph_format.line_spacing = 1.08
    set_run_font(p.add_run(text), size=9.5)
    return p

def numbered(text):
    p = doc.add_paragraph(style='List Number')
    p.paragraph_format.left_indent = Inches(.26); p.paragraph_format.first_line_indent = Inches(-.16)
    p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.08
    set_run_font(p.add_run(text), size=9.5)
    return p

def field(run, instruction):
    begin = OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve'); instr.text = instruction
    separate = OxmlElement('w:fldChar'); separate.set(qn('w:fldCharType'), 'separate')
    text = OxmlElement('w:t'); text.text = '1'
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    run._r.append(begin); run._r.append(instr); run._r.append(separate); run._r.append(text); run._r.append(end)

# Base paragraph styles
styles = doc.styles
normal = styles['Normal']; normal.font.name = 'Aptos'; normal.font.size = Pt(9.5); normal.font.color.rgb = RGBColor.from_string(INK)
normal._element.rPr.rFonts.set(qn('w:ascii'), 'Aptos'); normal._element.rPr.rFonts.set(qn('w:hAnsi'), 'Aptos')
normal.paragraph_format.space_after = Pt(6); normal.paragraph_format.line_spacing = 1.12
for style_name in ('List Bullet','List Number'):
    styles[style_name].font.name = 'Aptos'; styles[style_name].font.size = Pt(9.5)

# Header and footer
header = sec.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
set_run_font(header.add_run('LEAFLINE  /  MINI PROJECT REPORT'), size=8, bold=True, color=GREEN)
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(footer.add_run('LEAFLINE  •  '), size=8, color=MUTED)
set_run_font(footer.add_run('Page '), size=8, color=MUTED)
field(footer.add_run(), 'PAGE')

# Cover page
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(45); p.paragraph_format.space_after = Pt(5)
set_run_font(p.add_run('LEAFLINE'), size=15, bold=True, color=GREEN)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(38); p.paragraph_format.space_after = Pt(12)
set_run_font(p.add_run('MINI PROJECT REPORT'), size=13, bold=True, color=GOLD)
p = doc.add_paragraph(style='Title'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(11)
set_run_font(p.add_run('Leafline Plant Health and Farm Advisory System'), size=25, bold=True, color=GREEN_DARK)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.left_indent = Inches(.65); p.paragraph_format.right_indent = Inches(.65); p.paragraph_format.space_after = Pt(26)
set_run_font(p.add_run('A web application combining plant image classification, local weather context, and AI-assisted agricultural guidance'), size=11, color=MUTED)
add_text('Submitted in partial fulfillment of the requirements for the award of the degree of', align=WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4)
p = add_text('BACHELOR OF TECHNOLOGY', align=WD_ALIGN_PARAGRAPH.CENTER, after=2); set_run_font(p.runs[0], size=12, bold=True, color=GREEN)
p = add_text('IN [PROGRAM / DEPARTMENT]', align=WD_ALIGN_PARAGRAPH.CENTER, after=20); set_run_font(p.runs[0], size=10, bold=True, color=GREEN)
add_text('SUBMITTED BY', align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
p = add_text('[Student Name]  |  [Roll Number]', align=WD_ALIGN_PARAGRAPH.CENTER, after=18); set_run_font(p.runs[0], size=11, bold=True, color=INK)
add_text('UNDER THE SUPERVISION OF', align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
p = add_text('[Project Guide Name and Designation]', align=WD_ALIGN_PARAGRAPH.CENTER, after=28); set_run_font(p.runs[0], size=10, bold=True, color=INK)
p = add_text('[Department Name]  |  [Institution Name]', align=WD_ALIGN_PARAGRAPH.CENTER, after=4); set_run_font(p.runs[0], size=10, bold=True, color=GREEN_DARK)
add_text('Academic Session: [20XX-20XX]', align=WD_ALIGN_PARAGRAPH.CENTER, after=0)

# Certificate
new_page(); heading('CERTIFICATE')
add_text('This is to certify that the mini project report entitled “Leafline Plant Health and Farm Advisory System” is an authentic record of project work carried out by [Student Name] (Roll Number: [Roll Number]) in partial fulfillment of the requirements for the award of [Degree and Program] under my supervision and guidance.', after=14)
add_text('To the best of my knowledge, the work presented in this report has not been submitted to another institution for the award of a degree or diploma.', after=38)
table(['Project guide','Head of department'], [['\n\n____________________________\n[Guide Name]\n[Designation]\nDate: ____________', '\n\n____________________________\n[HOD Name]\n[Department]\nDate: ____________']], widths=[3.15,3.15], font_size=9)
add_text('[Institution Name]', align=WD_ALIGN_PARAGRAPH.CENTER, before=38, after=0).runs[0].font.color.rgb = RGBColor.from_string(MUTED)

# Project profile
new_page(); heading('PROJECT PROFILE AND OVERVIEW')
add_text('Leafline is a web-based prototype for a farmer who needs a quick first look at a crop photo and practical field context in one place. It connects a trained image classifier to a responsive dashboard, local weather, saved crop entries, and a bilingual farm adviser. The prediction is presented as an initial clue; the application does not confirm a field diagnosis or prescribe chemical treatment.', after=11)
table(['Profile item','Project details'], [
('Project title','Leafline Plant Health and Farm Advisory System'),
('Domain','Applied machine learning, agricultural decision support, and full-stack web development'),
('Target users','Farmers, students, and agricultural advisers reviewing plant observations'),
('Frontend','React, TypeScript, and Vite'),
('Backend and data','FastAPI, Python, SQLAlchemy, and SQLite for local development'),
('Image model','TensorFlow/Keras MobileNetV2; 15 PlantVillage classes; tomato, potato, and bell pepper'),
('External services','Open-Meteo forecast and geocoding; Google Gemini API when configured'),
('Key deliverables','Responsive dashboard, account and farm profile flows, image scan, forecast view, and farm adviser'),
('Project team','[Student / Team Members]'),
], widths=[1.55,4.85], font_size=8.8, first_col_bold=True)
heading('Problem background', 2)
add_text('A crop symptom can have several possible causes, while a weather reading alone does not show what is happening on a plant. Leafline brings these separate observations together and gives a user a place to record crops, review a model suggestion, consider the local forecast, and ask a follow-up question. Expert confirmation remains necessary for treatment decisions.', after=0)

# Abstract
new_page(); heading('ABSTRACT')
abstract = ('Leafline is a web-based plant health and farm advisory prototype designed to bring image-based crop screening, local weather context, and practical agricultural guidance into one interface. The system combines a React and TypeScript frontend with a FastAPI backend and a SQLite database for local use. A farmer can create an account, maintain a basic farm profile and crop list, select a location for weather information, and submit a plant image using an upload control or a live camera capture. The backend resizes the image and runs a TensorFlow/Keras MobileNetV2 classifier trained on 15 PlantVillage categories covering tomato, potato, and bell pepper. The returned result includes a suggested class, confidence score, alternative predictions, and precautionary observations. The model was trained using ImageNet transfer learning, image augmentation, class weighting, and fine-tuning. On a held-out test split of 3,096 PlantVillage images, the saved run achieved 89.18% accuracy and a macro-F1 score of 88.26%. These metrics describe performance on the dataset split and do not establish accuracy on field photographs. Weather information is retrieved from Open-Meteo and is used as planning context; Leafline does not claim to forecast disease. A bilingual farm adviser can use the farm profile, forecast, recent chat turns, and structured scan summary to provide general next steps through the Gemini API when configured. The uploaded photograph is not sent to the adviser, and chat history is not saved in the application database. Where the language model is unavailable or no key is configured, the backend can return limited rules-based guidance. Leafline is intended as an educational decision-support prototype. Its output must be checked against field observations and local agricultural expertise, especially before applying any product or treatment.')
add_text(abstract, after=12)
rich([('Keywords: ',True,False,GREEN),('Leafline, plant disease classification, MobileNetV2, PlantVillage, weather context, agricultural advisory',False,False,INK)], after=0)

# Acknowledgement
new_page(); heading('ACKNOWLEDGEMENT')
add_text('I would like to express my sincere gratitude to [Project Guide Name] for guidance and feedback during the development of this mini project. I also thank [Head of Department Name], the faculty members of [Department Name], and [Institution Name] for the learning environment and resources that supported this work.', after=10)
add_text('I am grateful to the developers and maintainers of the open-source tools and research resources used in the project, including TensorFlow, React, FastAPI, and the PlantVillage dataset contributors. I also thank my peers and family for their encouragement.', after=26)
add_text('The implementation, evaluation figures, and limitations described in this report are based on the project files and the saved model results available at the time of writing.', after=30)
p = add_text('[Student Name]\nRoll Number: [Roll Number]', align=WD_ALIGN_PARAGRAPH.RIGHT, after=0)
for r in p.runs: set_run_font(r, size=10, bold=True, color=GREEN_DARK)

# Contents and lists
new_page(); heading('TABLE OF CONTENTS')
toc_rows = [
('Certificate',''),('Project Profile and Overview',''),('Abstract',''),('Acknowledgement',''),('Project Objectives',''),
('Chapter 1: Introduction',''),('Chapter 2: Literature Review and Problem Formulation',''),('Chapter 3: System Requirement Analysis',''),('Chapter 4: System Design and Architecture',''),('Chapter 5: Implementation and Evaluation',''),('Chapter 6: Conclusion and Future Scope',''),('References',''),('Appendix A: Model Classes',''),('Appendix B: API and Local Setup','')]
toc = table(['Section','Page'], toc_rows, widths=[5.7,.7], font_size=8.6)
heading('LIST OF FIGURES', 2)
table(['Figure','Caption','Page'], [
('4.1','Leafline system architecture',''),('4.2','Plant scan and advisory data flow',''),('5.1','Held-out model evaluation summary','')], widths=[.65,5.1,.65], font_size=8.5)
heading('LIST OF TABLES', 2)
table(['Table','Caption','Page'], [
('3.1','Functional requirements',''),('3.2','Non-functional requirements',''),('3.3','Development environment',''),('4.1','Local database entities',''),('5.1','Model evaluation summary',''),('5.2','Functional validation cases','')], widths=[.65,5.1,.65], font_size=8.5)
heading('LIST OF ABBREVIATIONS', 2)
table(['Term','Expansion'], [('AI','Artificial Intelligence'),('API','Application Programming Interface'),('CNN','Convolutional Neural Network'),('DFD','Data Flow Diagram'),('F1','Harmonic mean of precision and recall'),('HTTP','Hypertext Transfer Protocol'),('ML','Machine Learning'),('SRS','Software Requirements Specification'),('UI','User Interface'),('UX','User Experience')], widths=[1.05,5.35], font_size=8.4)

# Objectives
new_page(); heading('PROJECT OBJECTIVES')
add_text('The project objectives translate the farmer-facing problem into a working software prototype and a measurable image-classification experiment.', after=8)
for item in [
'Design a responsive web interface for plant photo upload and live camera capture.',
'Train and integrate an image classifier for 15 tomato, potato, and bell pepper PlantVillage categories.',
'Return the leading class, model score, alternative predictions, and cautious field observations.',
'Bring location-based weather data and farm profile context into the field-advice workflow.',
'Provide an English and Hindi chat interface backed by Gemini when configured, with a limited rules-based fallback.',
'Implement local account, profile, and saved crop flows using a FastAPI service and SQLite.',
'Measure the classifier on a held-out dataset split and state its limitations clearly.'
]: numbered(item)
heading('Skills developed', 2)
add_text('The project applies transfer learning, image preprocessing, stratified dataset splitting, evaluation with accuracy and macro-F1, REST API design, browser media capture, database-backed account flows, external API integration, and technical communication about model uncertainty.', after=0)

# Chapter 1
new_page(); heading('CHAPTER 1: INTRODUCTION')
heading('1.1 Background and motivation', 2)
add_text('Farmers routinely make decisions using observations of plants, soil, recent weather, crop stage, and local knowledge. These clues are often spread across different tools. A photo classifier can provide a fast first comparison against known image classes, while a weather forecast can help plan field work. Neither one alone establishes the cause of a symptom or the right treatment. Leafline was developed as a prototype that keeps these tools together and explains their limits.')
add_text('The application focuses on tomato, potato, and bell pepper because the available PlantVillage extraction used for this project contains 15 classes across those crops. Its interface adds local weather and a text adviser so a user can ask follow-up questions after reviewing a scan.')
heading('1.2 Problem statement', 2)
add_text('The engineering problem is to connect a constrained image classifier with a usable web workflow that accepts a farmer’s photo, reports a ranked model suggestion, and makes weather and safe next-step guidance accessible without presenting an uncertain prediction as a confirmed diagnosis.')
heading('1.3 Project scope and constraints', 2)
for x in [
'Included: local account and profile flows, saved crop entries, photo upload/capture, 15-class inference, weather lookup and forecast, and English/Hindi farm-adviser chat.',
'The classifier recognizes only the classes encoded in the saved model. It is not a general plant identifier and has no field-photo validation result.',
'The app uses a forecast as context for field planning. It does not calculate pathogen pressure or issue a disease forecast.',
'The adviser is general information. Product selection and application rates require local, crop-specific confirmation and label instructions.',
'The current project setup is local development. Public hosting and production operations are outside this report’s verified scope.'
]: bullet(x)
heading('1.4 Report organization', 2)
add_text('Chapter 2 reviews the project’s dataset and related image-classification approach. Chapter 3 records system requirements. Chapter 4 describes architecture and data flow. Chapter 5 documents implementation and measured model results. Chapter 6 summarizes outcomes and future work.')

# Chapter 2
new_page(); heading('CHAPTER 2: LITERATURE REVIEW AND PROBLEM FORMULATION')
heading('2.1 Plant image classification', 2)
add_text('PlantVillage was introduced as an open repository of healthy and diseased plant-leaf images intended to support mobile disease-diagnostic research [1]. Later work demonstrated deep-learning classification on a larger PlantVillage image collection and also noted the need for more diverse data for broader generalization [2]. The project extraction is a 15-class subset, rather than the full set of crop and disease categories in the original research.')
add_text('Transfer learning starts from a network whose visual features were learned from a large image collection and adapts it to the target labels. This reduces the amount of model structure that must be learned from scratch. Leafline uses MobileNetV2 as the image backbone and adds a 15-unit softmax output layer. The chosen architecture is small enough to make local inference practical, while its actual deployment speed depends on the machine and runtime.')
heading('2.2 Existing approaches and limitations', 2)
add_text('A standalone image classifier can return a label but does not know a farmer’s field conditions, recent weather, crop stage, or management history. Conversely, a weather app reports environmental variables but does not inspect plant symptoms. A generative chat interface can explain concepts in ordinary language, but can also produce unsupported details if it is not constrained and checked. Leafline combines these components while separating their roles: the image model ranks a predefined class, weather is contextual, and the adviser gives general text guidance with a confirmation reminder.')
heading('2.3 Dataset and evaluation gap', 2)
add_text('The local training run uses 20,638 usable images in 15 class folders. The training script uses a stratified 70/15/15 train, validation, and test split with a fixed random seed. Held-out images measure performance on the same dataset domain. They do not show how the model behaves on leaves photographed in a farm, where lighting, background, viewing angle, damage stage, and mixed symptoms may differ. An independent field-photo set with expert-verified labels is a key next evaluation step.')
heading('2.4 Proposed system contribution', 2)
add_text('The project contribution is an integrated prototype rather than a new plant pathology method: it packages image classification, camera capture, weather context, farm profile, saved crops, and a bilingual conversational interface in one application. The interface labels model outputs as suggestions and passes structured scan information to the adviser without sending the original photo.')

# Chapter 3
new_page(); heading('CHAPTER 3: SYSTEM REQUIREMENT ANALYSIS')
heading('3.1 Functional requirements', 2)
table(['ID','Requirement','Expected behavior'], [
('FR-01','Account access','Register, sign in, restore current session, update profile name, and sign out.'),
('FR-02','Farm profile','Save state, district, crops, soil, irrigation, and adviser language.'),
('FR-03','Growing space','Add and remove named crop entries for the signed-in account.'),
('FR-04','Photo input','Accept JPG/PNG upload or capture from a live camera; enforce a 10 MB limit.'),
('FR-05','Plant scan','Return crop, leading class, score, top alternatives, precautions, and disclaimer.'),
('FR-06','Weather','Search a location or request device location and display current conditions and a five-day forecast.'),
('FR-07','Field briefing','Show weather-based practical reminders without claiming disease prediction.'),
('FR-08','Farm adviser','Answer text questions in English or Hindi and carry structured scan context when requested.'),
('FR-09','Privacy behavior','Do not persist uploaded scan photos or chat turns in the application database.'),
], widths=[.65,1.35,4.4], font_size=8.2, first_col_bold=True)
heading('3.2 Non-functional requirements', 2)
table(['Quality','Requirement'], [
('Usability','Responsive interface with clear status, errors, and accessible form labels.'),
('Security','HTTP-only session cookie; password hashing; account-owned plant and profile records.'),
('Privacy','Keep API credentials in backend environment configuration; do not send scan photos to chat.'),
('Reliability','Handle unsupported files, oversized images, unavailable model files, and provider errors with a readable response.'),
('Maintainability','Separate frontend, backend API, inference code, and model artifacts.'),
('Portability','Use local SQLite for development; the database URL can be configured for another SQLAlchemy-supported database.')
], widths=[1.25,5.15], font_size=8.4, first_col_bold=True)
heading('3.3 Development environment', 2)
table(['Layer','Technology / role'], [
('Frontend','React, TypeScript, Vite, CSS; browser camera and location permissions.'),
('Backend','Python, FastAPI, Pydantic, SQLAlchemy, JWT-based cookie session.'),
('Database','SQLite local file; user, plant, and farm profile records.'),
('Machine learning','TensorFlow/Keras, MobileNetV2, scikit-learn evaluation.'),
('External services','Open-Meteo geocoding/forecast; Gemini API for optional generated chat.'),
('Development tools','Visual Studio Code or another editor, browser, Python environment, Node.js/npm.')
], widths=[1.4,5], font_size=8.5, first_col_bold=True)

# Chapter 4
new_page(); heading('CHAPTER 4: SYSTEM DESIGN AND ARCHITECTURE')
heading('4.1 System architecture', 2)
add_text('The browser owns the interaction and weather lookup. The FastAPI service handles authenticated account operations, receives the image for local inference, and prepares text context for the adviser. The model artifact is loaded by the backend on first diagnosis. SQLite stores account, saved crop, and farm-profile records. The adviser receives text and structured scan metadata; the image is not included in its request.')
table(['Layer','Responsibilities'], [
('React + TypeScript UI','Sign-in and dashboard; camera/upload; scan results; location and forecast; chat and farm-profile screens.'),
('FastAPI service','Session authentication; profile and crop CRUD; image validation; inference call; adviser request.'),
('MobileNetV2 model','Resize and classify an RGB image into one of the 15 supported classes.'),
('SQLite database','Persist user credentials (hashed), profile, and saved crop metadata.'),
('External APIs','Open-Meteo supplies weather and geocoding; Gemini supplies text generation when configured.')
], widths=[1.55,4.85], font_size=8.7, first_col_bold=True)
caption('Table 4.1. Main application layers and their responsibilities.')
heading('4.2 Plant scan and advisory data flow', 2)
for item in [
'The user selects a JPG/PNG photo or captures one with the browser camera.',
'The frontend sends the image to the authenticated POST /api/diagnose endpoint.',
'The backend validates type and size, resizes the image to 160 by 160 pixels, and runs the saved classifier.',
'The API returns the best class, score, alternatives, precaution list, and a cautionary disclaimer.',
'If the user opens the adviser from a scan, the browser sends structured result fields and a text question. It does not send the image.',
'The adviser combines that scan summary with the user question and available profile/weather context, then returns general guidance.'
]: numbered(item)
heading('4.3 Database design', 2)
table(['Entity','Main fields','Purpose'], [
('User','id, full_name, email, password_hash, created_at','Account identity and hashed sign-in credential.'),
('Plant','id, owner_id, name, crop, created_at','Named crop or plot entries associated with an account.'),
('FarmProfile','id, user_id, state, district, crops, language, soil_type, irrigation','Saved adviser context for the signed-in user.')
], widths=[1.15,2.7,2.55], font_size=8.1, first_col_bold=True)
add_text('User-owned records are linked by foreign keys. Scan results and chat turns are held by the interaction flow and are not stored as records in the application database. SQLite is the default for local use; deployment requires a configured persistent database and operational safeguards.', before=6, after=0)

# Chapter 5
new_page(); heading('CHAPTER 5: IMPLEMENTATION AND EVALUATION')
heading('5.1 Frontend and backend implementation', 2)
add_text('The frontend is a single-page React application written in TypeScript and served in development by Vite. Its dashboard routes users among overview, scan, plant list, settings, help, and the farm adviser. The scan flow creates a local preview, validates the file type and size, and posts the image only when the user starts analysis. Live capture uses the browser media-device API and requires a secure browser context such as localhost or HTTPS.')
add_text('The FastAPI backend exposes authenticated routes for registration, sign-in, current account, profile updates, sign-out, plants, adviser profile, field briefing, chat, and diagnosis. Passwords are stored as Argon2 hashes; the browser session uses an HTTP-only cookie. Uploaded scan bytes are read for inference and are not written as a photo file by the diagnosis route.')
heading('5.2 Image model and training procedure', 2)
add_text('The model uses MobileNetV2 initialized with ImageNet weights. Images are decoded as RGB, resized to 160 × 160, and passed to a global-average-pooling, dropout, and dense softmax classification head. Training applies random horizontal/vertical flips, rotation, and zoom. The backbone is first frozen while the new classification layers learn, then its final layers are fine-tuned with batch-normalization layers frozen. Class weights reduce the influence of uneven class counts. The saved model and ordered labels are loaded by the backend inference module.')
table(['Training item','Configured value'], [
('Dataset','20,638 usable images; 15 class folders.'),
('Input','RGB 160 × 160 pixels.'),
('Split','Stratified train/validation/test split of 70% / 15% / 15%; fixed seed 42.'),
('Optimizer','Adam; 0.001 for classifier head, 0.00001 for fine-tuning.'),
('Training schedule','Up to 5 head epochs and 3 fine-tuning epochs; early stopping on validation loss.'),
('Evaluation','Held-out test split with accuracy, macro-F1, and per-class precision/recall/F1.')
], widths=[1.55,4.85], font_size=8.4, first_col_bold=True)
heading('5.3 Model evaluation', 2)
add_text('The saved MobileNetV2 run was evaluated on 3,096 held-out PlantVillage images. The test accuracy was 89.18% and macro-F1 was 88.26%. Accuracy summarizes the share of correct test predictions. Macro-F1 gives each class equal weight when averaging F1, so it is useful where class support differs. Both measures are calculated on the same held-out dataset split and should not be interpreted as an estimate of performance in a farm setting.')
table(['Metric','Result','Interpretation'], [
('Test images','3,096','Held-out PlantVillage examples.'),
('Accuracy','89.18%','Share of held-out examples classified correctly.'),
('Macro-F1','88.26%','Unweighted average of per-class F1 scores.'),
('Class coverage','15 categories','Tomato, potato, and bell pepper labels.')
], widths=[1.4,1.15,3.85], font_size=8.5, first_col_bold=True)
caption('Table 5.1. Metrics from training/results/metrics.json.')
add_text('Performance varies by class. In this split, tomato early blight had an F1 score of 72.73%, potato healthy had 80.00% on 23 test examples, and tomato target spot had 75.10%. Per-class variation and small support in some categories make the overall score insufficient as a stand-alone field reliability claim.', after=8)
heading('5.4 Weather and adviser integration', 2)
add_text('Open-Meteo geocoding and forecast endpoints provide the location search and weather variables shown in the dashboard. The user can search a town or choose to share device location. A short field briefing can use the available forecast for practical reminders such as checking drainage before wetter days. Weather is not used to diagnose a plant or calculate disease risk.')
add_text('When a Gemini key is configured on the backend, the adviser sends a text prompt containing the farmer’s question and relevant profile, weather, conversation, and scan-summary fields. The system instruction asks the model to answer the actual question, describe uncertainty, avoid guessing chemical products or rates, and recommend local expert confirmation. The uploaded plant image is not part of this chat request. Without a key, the backend can use its limited rules-based fallback.')
heading('5.5 Validation cases', 2)
add_text('The following cases define repeatable checks for the application. They describe expected behavior; the report does not claim an independent test run for each row.', after=5)
table(['Case','Input / action','Expected result'], [
('V-01','Register with valid details; then sign in.','Account is created, session cookie is issued, and dashboard loads.'),
('V-02','Submit unsupported format or photo over 10 MB.','Request is rejected with a clear explanation.'),
('V-03','Submit JPG/PNG with the model files available.','A ranked 15-class result and precautions are returned.'),
('V-04','Capture using camera with permission granted.','Captured frame appears in scan preview and can be analyzed.'),
('V-05','Search and select a location.','Current conditions and forecast reflect the selected coordinates.'),
('V-06','Open adviser from a scan.','Text reply receives diagnosis metadata; photo is not included.'),
('V-07','Use adviser without configured Gemini key.','Limited rules-based response is returned.'),
('V-08','Add/remove a saved crop.','Only the signed-in account’s crop list is changed.')
], widths=[.55,2.5,3.35], font_size=7.8, first_col_bold=True)

# Chapter 6
new_page(); heading('CHAPTER 6: CONCLUSION AND FUTURE SCOPE')
heading('6.1 Conclusion', 2)
add_text('Leafline brings a local plant-image classifier, weather lookup, account-based farm profile, saved crop entries, and conversational guidance into one web application. The application connects a React/TypeScript interface to a FastAPI backend, uses SQLite for local profile data, and runs an ImageNet transfer-learned MobileNetV2 model over 15 PlantVillage classes. The saved run achieved 89.18% accuracy and 88.26% macro-F1 on a held-out test set of 3,096 dataset images. The result demonstrates a working classification experiment on this split, while the source data and evaluation do not establish how the classifier performs on real field photographs.')
add_text('The project also separates useful context from stronger claims: weather supports planning but is not a disease forecast, the scan is a suggestion rather than a diagnosis, and the adviser does not receive the uploaded photo or prescribe chemical rates. These limits are central to responsible use of the prototype.')
heading('6.2 Key learning outcomes', 2)
for x in [
'Applied transfer learning and class-aware evaluation to a multi-class image task.',
'Connected model inference to an authenticated REST API and a camera-capable browser interface.',
'Integrated weather, location, account, crop-list, and text-adviser workflows.',
'Documented uncertainty, privacy boundaries, and the gap between dataset evaluation and field performance.'
]: bullet(x)
heading('6.3 Future scope', 2)
for x in [
'Collect a diverse, expert-labeled field-photo dataset and evaluate across farms, devices, lighting, growth stages, and regions.',
'Add an out-of-distribution or low-confidence pathway that can request another image or recommend expert review.',
'Validate crop-season advice against current state- and district-specific agricultural recommendations.',
'Add database migrations, rate limits, account recovery, backups, monitoring, and secure production deployment settings.',
'Improve multilingual access, low-bandwidth use, accessibility, and offline capture workflows.',
'Measure inference time and model size on target devices, then optimize only after defining deployment hardware and quality targets.'
]: bullet(x)

# References
new_page(); heading('REFERENCES')
refs = [
'[1] D. P. Hughes and M. Salathé, “An open access repository of images on plant health to enable the development of mobile disease diagnostics,” arXiv:1511.08060, 2015. [Online]. Available: https://arxiv.org/abs/1511.08060. [Accessed: 28-Nov-2026].',
'[2] S. P. Mohanty, D. P. Hughes, and M. Salathé, “Using deep learning for image-based plant disease detection,” Frontiers in Plant Science, vol. 7, art. 1419, 2016, doi: 10.3389/fpls.2016.01419.',
'[3] TensorFlow, “MobileNetV2.” [Online]. Available: https://www.tensorflow.org/api_docs/python/tf/keras/applications/MobileNetV2. [Accessed: 28-Nov-2026].',
'[4] FastAPI, “Tutorial - User Guide.” [Online]. Available: https://fastapi.tiangolo.com/tutorial/. [Accessed: 28-Nov-2026].',
'[5] React, “React documentation.” [Online]. Available: https://react.dev/learn. [Accessed: 28-Nov-2026].',
'[6] Open-Meteo, “Weather Forecast API” and “Geocoding API.” [Online]. Available: https://open-meteo.com/en/docs and https://open-meteo.com/en/docs/geocoding-api. [Accessed: 28-Nov-2026].',
'[7] Google, “Gemini API.” [Online]. Available: https://ai.google.dev/gemini-api/docs. [Accessed: 28-Nov-2026].',
'[8] Leafline project source code and training artifacts, including backend/main.py, backend/inference.py, training/train_local.py, training/results/labels.json, and training/results/metrics.json. Local project repository, accessed 28-Nov-2026.'
]
for ref in refs:
    p = add_text(ref, after=8)
    p.paragraph_format.left_indent = Inches(.25); p.paragraph_format.first_line_indent = Inches(-.25)
    for r in p.runs: set_run_font(r, size=8.8)

# Appendices
new_page(); heading('APPENDIX A: MODEL CLASSES')
add_text('The saved model maps each image to one of the following 15 PlantVillage categories. Display names are normalized by the backend for readability.')
classes = [
('Bell pepper','Bacterial spot'),('Bell pepper','Healthy'),('Potato','Early blight'),('Potato','Late blight'),('Potato','Healthy'),
('Tomato','Bacterial spot'),('Tomato','Early blight'),('Tomato','Late blight'),('Tomato','Leaf mold'),('Tomato','Septoria leaf spot'),
('Tomato','Two-spotted spider mites'),('Tomato','Target spot'),('Tomato','Tomato yellow leaf curl virus'),('Tomato','Tomato mosaic virus'),('Tomato','Healthy')]
table(['Crop','Class'], classes, widths=[2,4.4], font_size=8.8)
add_text('The predicted category is constrained to this list. If a submitted plant belongs to another crop or shows a condition absent from these labels, a top-ranked category may still be returned; users should check the crop label and model limitations before interpreting the result.', before=7, after=0)

new_page(); heading('APPENDIX B: API AND LOCAL SETUP')
heading('B.1 Main API routes', 2)
table(['Method and path','Purpose'], [
('POST /api/auth/register','Create a user account.'),('POST /api/auth/login','Start a browser session.'),('GET /api/auth/me','Read the signed-in account.'),('POST /api/auth/logout','End the browser session.'),('PATCH /api/auth/profile','Update the display name.'),('GET/POST /api/plants','List or add saved crop entries.'),('DELETE /api/plants/{plant_id}','Remove a crop entry.'),('POST /api/diagnose','Run authenticated JPG/PNG inference (maximum 10 MB).'),('GET/PUT /api/advisor/profile','Read or save farm context.'),('GET /api/advisor/briefing','Prepare a forecast-based field checklist.'),('POST /api/advisor/chat','Send a question and structured text context.')
], widths=[2.55,3.85], font_size=8.1, first_col_bold=True)
heading('B.2 Local startup outline', 2)
for x in [
'Create a Python environment and install backend/requirements.txt.',
'Configure backend/.env from backend/.env.example. Keep the secret key and Gemini key on the backend and out of source control.',
'Run the FastAPI service from the backend directory with Uvicorn on port 8000.',
'Install frontend dependencies and run the Vite development server from frontend; the configured Vite proxy forwards /api requests.',
'Keep best_plant_disease_model.keras and labels.json together in training/results, or configure PLANT_MODEL_DIR to the folder containing both.'
]: numbered(x)
add_text('Local setup commands and environment values can change. Follow the current README files and do not place API keys in frontend configuration.', before=5, after=0)

# Document metadata and table behavior
doc.core_properties.title = 'Leafline Plant Health and Farm Advisory System - Mini Project Report'
doc.core_properties.subject = 'Academic mini project report'
doc.core_properties.author = '[Student Name]'
doc.core_properties.keywords = 'Leafline, PlantVillage, MobileNetV2, FastAPI, React, agricultural advisory'
settings = doc.settings._element
update = OxmlElement('w:updateFields'); update.set(qn('w:val'), 'true'); settings.append(update)
for t in doc.tables:
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement('w:cantSplit'); trPr.append(cant)
OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
