"""Update the published resume pair while retaining their existing formatting."""
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parents[1]
RESUMES = ROOT / 'public' / 'assets' / 'resumes'


def link(p, label, url):
    h = OxmlElement('w:hyperlink')
    h.set(qn('r:id'), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    r = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '1F4E79')
    props.append(color)
    underline = OxmlElement('w:u')
    underline.set(qn('w:val'), 'single')
    props.append(underline)
    r.append(props)
    t = OxmlElement('w:t')
    t.text = label
    r.append(t)
    h.append(r)
    p._p.append(h)


def project_before(anchor, title_template, bullet_template, title, url, bullets):
    title_xml = deepcopy(title_template._p)
    anchor._p.addprevious(title_xml)
    p = Paragraph(title_xml, anchor._parent)
    p.clear()
    p.add_run(title + '  |  ').bold = True
    link(p, 'Live site', url)
    for text in bullets:
        xml = deepcopy(bullet_template._p)
        anchor._p.addprevious(xml)
        p = Paragraph(xml, anchor._parent)
        p.clear()
        p.add_run('\u2022  ' + text)


def remove_project(doc, prefix):
    active = False
    for p in list(doc.paragraphs):
        if p.text.startswith(prefix):
            active = True
        elif active and not p.text.startswith('\u2022'):
            break
        if active:
            p._element.getparent().remove(p._element)


for track in ['data-science', 'web-developer']:
    path = RESUMES / f'abdullah-{track}-resume.docx'
    doc = Document(path)
    for p in doc.paragraphs:
        for run in p.runs:
            # Older exports contained replacement glyphs for bullet/apostrophe.
            run.text = run.text.replace('\ufffd  ', '\u2022  ').replace('\ufffd', "'")
        if 'Portfolio: [add URL]' in p.text:
            for run in p.runs:
                run.text = run.text.replace('Portfolio: [add URL]', '')
            link(p, 'Portfolio', 'https://www.theabdullahdevs.com/')

    first = next(i for i, p in enumerate(doc.paragraphs) if p.text == 'Selected Projects') + 1
    anchor, bullet = doc.paragraphs[first:first + 2]
    if track == 'data-science':
        if not any(p.text.startswith('Last Mile Lab  |') for p in doc.paragraphs):
            project_before(anchor, anchor, bullet,
                'Last Mile Lab  |  Delivery Risk and Operations Analytics',
                'https://last-mile-lab.vercel.app/', [
                    'Built a reproducible DuckDB and pandas pipeline over 99,441 Olist orders; engineered approval-time features and used chronological train, tuning, calibration, and test splits.',
                    'Compared logistic regression and CatBoost. At up to 50 investigations/day, the selected model captured 364 late orders versus 222 for the prevalence baseline on held-out dates (1.64x observed lift).',
                    'Shipped a historical replay and model-evidence dashboard; documented probability drift and the assumptions behind intervention scenarios.',
                ])
        remove_project(doc, 'AI YouTube Video Summarizer  |')
        remove_project(doc, 'Pawfect Pet Sitting  |')
        remove_project(doc, 'FuturePath AI  |')
        for p in doc.paragraphs:
            if p.text.startswith('Computer science student focused on data science'):
                p.text = 'Computer science student focused on data science and machine learning. Builds reproducible analytics and prediction pipelines, evaluates models against baselines, and develops interactive demos for delivery risk, customer analytics, and computer vision.'
            if p.text.startswith('Data science and ML:'):
                p.clear()
                p.add_run('Data science and ML: ').bold = True
                p.add_run('Python, pandas, NumPy, DuckDB, SQL, scikit-learn, CatBoost, feature engineering, chronological evaluation, calibration, Jupyter, Streamlit')
    else:
        if not any(p.text.startswith('RevSentry  |') for p in doc.paragraphs):
            project_before(anchor, anchor, bullet,
                'RevSentry  |  Shopify Revenue Intelligence Platform',
                'https://revsentry.org/', [
                    'Built a Next.js and TypeScript product with a responsive analytics dashboard, interactive preview, and Three.js landing experience.',
                    'Implemented Shopify OAuth, order/refund reconciliation, and Supabase persistence, with optional GA4 conversion and Meta Ads spending integrations.',
                    'Integrated Paddle subscriptions and signed webhooks, account sessions, and completed-day analysis with optional AI investigation suggestions.',
                ])
        for p in doc.paragraphs:
            if p.text.startswith('Frontend:'):
                p.clear()
                p.add_run('Frontend: ').bold = True
                p.add_run('Next.js, React, TypeScript, JavaScript, HTML, CSS, responsive design, Vite, Three.js')
            if p.text.startswith('Computer vision and data science:'):
                p.clear()
                p.add_run('Data science: ').bold = True
                link(p, 'Last Mile Lab', 'https://last-mile-lab.vercel.app/')
                p.add_run(', VisionGuard, and E-Commerce Analysis')

    for p in doc.paragraphs:
        if p.text.startswith('Current coursework:'):
            p.text = 'Relevant coursework: Data Science Technologies, Analysis of Algorithms, Operating Systems, Information Security, and Blockchain Technology.'
    doc.save(path)
    print(path)
