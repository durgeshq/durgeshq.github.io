#!/usr/bin/env python3
"""Build the two-page academic CV from shared website data.

From the repository root: python scripts/build-cv.py
Options: --data content/academic-profile.json --output output/pdf/durgesh-kumar-cv.pdf
Requires reportlab. Uses installed Georgia/Times New Roman, with built-in Times
fallback; CV_FONT_DIR may point to a directory containing Georgia TTF files.
"""
from __future__ import annotations
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
from urllib.parse import urljoin
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle

# Match the website palette; descriptive prose stays dark and metadata grey.
INK = colors.HexColor('#171717')
MUTED = colors.HexColor('#686868')
LINK_COLOR = '#8a2d3b'
BURGUNDY = colors.HexColor(LINK_COLOR)
RULE = colors.HexColor('#e6e6e6')
PAGE_W, PAGE_H = A4
MARGIN_X, MARGIN_TOP, MARGIN_BOTTOM = 40, 34, 40
CONTENT_W = PAGE_W - 2 * MARGIN_X

def register_fonts():
    candidates = [
        (Path('/System/Library/Fonts/Supplemental'), 'Georgia', ['Georgia.ttf', 'Georgia Bold.ttf', 'Georgia Italic.ttf', 'Georgia Bold Italic.ttf']),
        (Path('/System/Library/Fonts/Supplemental'), 'TNR', ['Times New Roman.ttf', 'Times New Roman Bold.ttf', 'Times New Roman Italic.ttf', 'Times New Roman Bold Italic.ttf']),
        (Path('/usr/share/fonts/truetype/msttcorefonts'), 'Georgia', ['Georgia.ttf', 'Georgia_Bold.ttf', 'Georgia_Italic.ttf', 'Georgia_Bold_Italic.ttf']),
    ]
    if os.environ.get('CV_FONT_DIR'):
        candidates.insert(0, (Path(os.environ['CV_FONT_DIR']), 'Georgia', ['Georgia.ttf', 'Georgia Bold.ttf', 'Georgia Italic.ttf', 'Georgia Bold Italic.ttf']))
    for directory, family, files in candidates:
        if all((directory / f).is_file() for f in files):
            names = [family, family + '-Bold', family + '-Italic', family + '-BoldItalic']
            for name, filename in zip(names, files):
                pdfmetrics.registerFont(TTFont(name, str(directory / filename)))
            pdfmetrics.registerFontFamily(family, normal=names[0], bold=names[1], italic=names[2], boldItalic=names[3])
            return names
    return ['Times-Roman', 'Times-Bold', 'Times-Italic', 'Times-BoldItalic']

FONT, BOLD, ITALIC, BOLD_ITALIC = register_fonts()
BODY = ParagraphStyle('Body', fontName=FONT, fontSize=10.5, leading=13.3, textColor=INK,
                      spaceAfter=0, allowWidows=0, allowOrphans=0)
NAME = ParagraphStyle('Name', parent=BODY, fontName=BOLD, fontSize=25, leading=30, spaceAfter=4)
SECTION = ParagraphStyle('Section', parent=BODY, fontName=BOLD, fontSize=12, leading=14.5,
                         textColor=BURGUNDY, spaceBefore=9, spaceAfter=4, keepWithNext=True)
DATE = ParagraphStyle('Date', parent=BODY, fontSize=9.75, textColor=MUTED, alignment=TA_RIGHT)
CONTACT = ParagraphStyle('Contact', parent=BODY, fontSize=9.75, leading=13)
RIGHT = ParagraphStyle('Right', parent=BODY, fontSize=9.75, alignment=TA_RIGHT)


def esc(value):
    return escape(str(value))


def link(label, url):
    safe_url = escape(url, {'"': '&quot;'})
    return f'<a href="{safe_url}" color="{LINK_COLOR}">{esc(label)}</a>'


def p(text, style=BODY):
    return Paragraph(text, style)


def rich(parts):
    return ''.join(link(part['text'], part['href']) if part.get('href') else esc(part['text'])
                   for part in parts)


class SectionHeading(Paragraph):
    """A light rule separates the sections without using an extra line."""
    def __init__(self, label):
        super().__init__(esc(label), SECTION)
        self.rule_start = pdfmetrics.stringWidth(label, BOLD, SECTION.fontSize) + 9

    def draw(self):
        super().draw()
        self.canv.saveState()
        self.canv.setStrokeColor(RULE)
        self.canv.setLineWidth(0.5)
        self.canv.line(self.rule_start, 6, self.width, 6)
        self.canv.restoreState()


def row(title, right, width, style=DATE):
    return Table([[p(title), p(right, style)]], colWidths=[CONTENT_W - width, width], hAlign='LEFT',
                 style=TableStyle([
                     ('LEFTPADDING', (0, 0), (-1, -1), 0),
                     ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                     ('RIGHTPADDING', (0, 0), (0, 0), 7),
                     ('TOPPADDING', (0, 0), (-1, -1), 0),
                     ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
                     ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                 ]))


def dated(title, date):
    if not date:
        return p(title)
    width = pdfmetrics.stringWidth(date, FONT, DATE.fontSize) + 2
    return row(title, esc(date), width)


def entry(title, date, lines, gap=4):
    items = [dated(title, date)] + [p(line) for line in lines]
    if gap:
        items.append(Spacer(1, gap))
    return KeepTogether(items)


class CVDocument(BaseDocTemplate):
    def __init__(self, stream, profile):
        super().__init__(stream, pagesize=A4, leftMargin=MARGIN_X, rightMargin=MARGIN_X,
                         topMargin=MARGIN_TOP, bottomMargin=MARGIN_BOTTOM,
                         title=f'{profile["name"]} - Academic CV', author=profile['name'],
                         subject='Academic curriculum vitae')
        self.profile = profile
        frame = Frame(MARGIN_X, MARGIN_BOTTOM, CONTENT_W, PAGE_H - MARGIN_TOP - MARGIN_BOTTOM,
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates(PageTemplate(id='cv', frames=frame, onPage=self.decorate))

    def decorate(self, canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN_X, 29, PAGE_W - MARGIN_X, 29)
        canvas.setFont(FONT, 8.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(MARGIN_X, 16, self.profile['name'])
        canvas.drawRightString(PAGE_W - MARGIN_X, 16, str(doc.page))
        canvas.restoreState()


def build(data, output):
    profile = data['profile']
    contacts = [link(profile['email'], 'mailto:' + profile['email'])]
    for label, key in [('Website', 'siteUrl'), ('GitHub', 'github'), ('Google Scholar', 'scholar')]:
        if profile.get(key):
            contacts.append(link(label, profile[key]))
    story = [p(esc(profile['name']), NAME), p(' &nbsp; | &nbsp; '.join(contacts), CONTACT)]
    story.extend([Spacer(1, 5), p('<b>Research interests</b> &nbsp; ' + esc(data['cv']['focus']))])

    story.append(SectionHeading('Education'))
    for item in data['education']:
        title = f"<b>{esc(item['institution'])}</b> · {esc(item['degree'])}, {esc(item['location'])}"
        story.append(entry(title, item['dates'], [' '.join(map(esc, item['details']))], gap=6))

    story.append(SectionHeading('Research experience'))
    for item in data['research']:
        title = f"<b>{esc(item['role'])}</b> · {esc(item['institution'])}, {esc(item['location'])}"
        lines = [esc(line) for line in item['details']]
        if item.get('groups'):
            lines.append(' and '.join(link(group['name'], group['url']) for group in item['groups']) + ' groups.')
        story.append(entry(title, item['dates'], lines, gap=5))

    story.append(SectionHeading('Publications'))
    for item in data['publications']:
        title = link(item['title'], item['url']) if item.get('url') else esc(item['title'])
        status = esc(item.get('cvStatus', item['status']))
        if item.get('venueUrl') and item.get('venue'):
            status = status.replace(esc(item['venue']), link(item['venue'], item['venueUrl']))
        lines = [esc(item['authors']) + '.', status]
        story.append(entry('<b>' + title + '</b>', str(item.get('year', '')), lines, gap=6))

    thesis = data['thesis']
    story.append(entry('<b>' + link(thesis['title'], thesis['url']) + '</b>', thesis['year'], [
        f"{esc(thesis['author'])}. {esc(thesis['degree'])}, {esc(thesis['institution'])}. Supervisor: {link(thesis['supervisor'], thesis['supervisorUrl'])}.",
        esc(data['cv']['thesisSummary']),
        '<i>' + esc(thesis['nomination']) + '</i>',
    ], gap=0))

    story.extend([Spacer(1, 3), SectionHeading('Teaching and outreach')])
    story.append(p(f"<b>{esc(data['teachingRole'])}</b>, {esc(data['teachingInstitution'])}"))
    for item in data['teaching']:
        story.append(dated(esc(item['courses']), item['term']))
        story.append(Spacer(1, 1.5))
    story.append(Spacer(1, 6))
    for item in data['outreach']:
        title = '<b>' + link(item['title'], item['url']) + '</b>'
        if item.get('authors'):
            title += ' · ' + esc(item['authors']) + '.'
        description = esc(item['context']) + '. ' + esc(item['description'])
        if item.get('linkLabel'):
            description += ' ' + link(item['linkLabel'], item['url'])
        story.append(entry(title, item['date'], [description], gap=7))
    story.append(PageBreak())

    story.append(SectionHeading('Talks, seminars, and posters'))
    for item in data['talks']:
        details = f"{esc(item['kind'])}. {esc(item['event'])}, {esc(item['location'])}."
        for resource in item.get('links', []):
            details += ' &nbsp; | &nbsp; ' + link(resource['label'], urljoin(profile['siteUrl'], resource['url']))
        story.append(entry('<b>' + esc(item['title']) + '</b>', item['date'], [details], gap=5))

    story.append(SectionHeading('Honors and awards'))
    for item in data['awards']:
        if item['description'] == thesis['nomination']:
            continue
        text = f"<b>{esc(item['title'])}</b> · {esc(item['description'])}"
        story.append(entry(text, item['date'], [], gap=4))

    story.append(SectionHeading('Mathematics and software'))
    for item in data['mathAi']:
        title = '<b>' + link(item['title'], item['url']) + '</b>'
        resources = [v for v in item['links'] if not v.get('websiteOnly')]
        links = ' &nbsp; | &nbsp; '.join(link(x['label'], x['url']) for x in resources)
        title_row = row(title, links, 128, RIGHT) if links else p(title)
        story.append(KeepTogether([title_row, p(esc(item.get('cvDescription', item['description']))), Spacer(1, 5)]))

    patent = data['patent']
    story.append(SectionHeading('Patent'))
    story.append(dated('<b>' + esc(patent['title']) + '</b>', patent['number']))
    story.append(SectionHeading('Relevant coursework'))
    story.append(p(' · '.join(esc(course) for course in data['courses']) + '.'))

    story.append(SectionHeading('AI safety and open problems'))
    for item in data['upcomingProgrammes']:
        title = link(item['title'], item['url']) + ', ' + esc(item['location'])
        story.append(dated(title, item['dates'] + ' (upcoming)'))
    blogs = [data['mathAiFeaturedPost'], *data.get('mathAiAdditionalPosts', [])]
    writing = ' &nbsp; · &nbsp; '.join(link(item['title'], item['url']) for item in blogs)
    story.extend([Spacer(1, 4), p('<b>Writing</b> &nbsp; ' + writing),
                  Spacer(1, 4), p(rich(data['openContexts']))])

    stream = BytesIO()
    doc = CVDocument(stream, profile)
    doc.build(story)
    if doc.page > 2:
        raise ValueError(f'CV spans {doc.page} pages. Shorten the content before replacing the two-page PDF.')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(stream.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('content/academic-profile.json'))
    parser.add_argument('--output', type=Path, default=Path('output/pdf/durgesh-kumar-cv.pdf'))
    args = parser.parse_args()
    build(json.loads(args.data.read_text(encoding='utf-8')), args.output)
    print(args.output.resolve())


if __name__ == '__main__':
    main()
