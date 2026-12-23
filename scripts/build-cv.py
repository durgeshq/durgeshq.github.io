#!/usr/bin/env python3
"""Build the website CV from the shared academic profile using pdfLaTeX."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.parse import urljoin, urlsplit

TEMPLATE = Path(__file__).with_name('cv-template.tex')
ESCAPES = str.maketrans({
    '\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '#': r'\#',
    '$': r'\$', '%': r'\%', '&': r'\&', '_': r'\_', '~': r'\textasciitilde{}',
    '^': r'\textasciicircum{}',
})


def tex(text):
    return str(text).translate(ESCAPES)


def link(text, url, *, mono=False):
    if urlsplit(url).scheme not in ('https', 'mailto') or any(c in url for c in '{}\\\r\n'):
        raise ValueError('Expected an HTTPS or email link')
    target = url.replace('%', r'\%').replace('#', r'\#').replace('&', r'\&')
    label = tex(text)
    if mono:
        label = r'\texttt{' + label + '}'
    return r'\href{' + target + '}{' + label + '}'


def rich(parts):
    return ''.join(link(p['text'], p['href']) if p.get('href') else tex(p['text'])
                   for p in parts)


def date(text):
    return tex(text.replace(' - ', '–').replace(' – ', '–'))


def entries(data):
    lines = []

    def add(command, *values):
        lines.append('\\' + command + ''.join('{' + str(v) + '}' for v in values))

    def section(title):
        add('cvsection', tex(title))

    def item(title, when, *details):
        add('entry', title, date(when))
        for detail in details:
            add('detail', detail)

    p = data['profile']
    thesis = data['thesis']
    name = tex(p['name'])
    lines.append(r'\hypersetup{pdftitle={Curriculum Vitae -- ' + name + '},pdfauthor={' + name + '}}')
    add('cvtitle', name)
    section('Personal Information')
    add('field', 'Full Name', name)
    add('field', 'Email', link(p['email'], 'mailto:' + p['email'], mono=True))
    add('field', 'Website', link(p['siteUrl'], p['siteUrl'], mono=True))
    add('field', 'Profiles', link('Google Scholar', p['scholar']) + r'\quad ' + link('GitHub', p['github']))

    section('Research Interests')
    add('textrow', tex(data['cvResearchInterests']))

    section('Education')
    for e in data['education']:
        details = [tex(e['institution'] + ', ' + e['location'] + '.')]
        for detail in e['details']:
            escaped = tex(detail)
            if thesis['supervisor'] in detail:
                escaped = escaped.replace(tex(thesis['supervisor']), link(thesis['supervisor'], thesis['supervisorUrl']))
            details.append(escaped)
        item(tex(e['degree']), e['dates'], *details)

    section('Research Experience and Employment')
    for prog in data['upcomingProgrammes']:
        title = r'\programmetitle{' + link(prog['title'], prog['url']) + '}'
        item(title, prog['dates'] + ' (upcoming)',
             tex(prog['location'] + '. ' + prog.get('cvDescription', prog['description'])))
    job = data['consultancy']
    item(tex(job['role']), job['dates'],
         tex(job['institution'] + ', ' + job['location'] + '. ' + job['description']),
         tex(job['competitionResult']),
         tex(job['indusProject']) + r'\enspace ' + tex(job['linkPrefix']) + ' ' + link(job['linkLabel'], p['github']))
    for role in data['research']:
        details = [tex(role['institution'] + ', ' + role['location'] + '.')]
        details.extend(tex(d) for d in role['details'])
        if role.get('groups'):
            details.append(' and '.join(link(g['name'], g['url']) for g in role['groups']) + ' groups.')
        item(tex(role['role']), role['dates'], *details)

    section('Publications')
    papers = [p for p in data['publications'] if not p.get('websiteOnly')]
    for i, paper in enumerate(papers, 1):
        title = link(paper['title'], urljoin(p['siteUrl'], paper['url']))
        status = tex(paper['status'])
        if paper.get('venue') and paper.get('venueUrl'):
            venue = link(paper['venue'], paper['venueUrl'])
            status = status.replace(tex(paper['venue']), r'\textit{' + venue + '}', 1)
        if i > 1:
            lines.append(r'\vspace{3.5bp}')
        label = paper.get('statusLabel')
        prefix = r'\textit{(' + tex(label) + ')} ' if label else ''
        add('paper', i, prefix + tex(paper['authors']) + ', “' + title + '.” ' + status)

    section('Master’s Thesis')
    item(link(thesis['title'], thesis['url']), thesis['year'],
         tex(thesis['degree'] + ', ' + thesis['institution'] + '. Supervised by ' + thesis['supervisor'] + '.'),
         r'\textit{' + tex(thesis['nomination']) + '}')

    section('Teaching Experience')
    add('entry', tex(data['teachingRole'] + ', ' + data['teachingInstitution']), '')
    for t in data['teaching']:
        add('course', tex(t['courses']), date(t['term']))

    lines.append(r'\cvpagebreak')
    section('Outreach and Exposition')
    for outreach in data['outreach']:
        details = []
        if outreach.get('authors'):
            details.append(tex(outreach['authors']) + '.')
        details.append(tex(outreach['context'] + '. ' + outreach.get('cvDescription', outreach['description'])))
        if outreach.get('linkLabel'):
            details[-1] += r'\enspace ' + link(outreach['linkLabel'], outreach['url'])
        item(link(outreach['title'], outreach['url']), outreach['date'], *details)

    posts = [data['mathAiFeaturedPost'], *data['mathAiAdditionalPosts']]
    lines.append(r'\vspace{3.4bp}')
    add('textrow', r'\textbf{Blog posts}\enspace ' +
        ' and '.join(link(post['cvLabel'], post['url']) for post in posts))

    section('Talks, Seminars, and Posters')
    for t in data['talks']:
        line = tex(t['kind'] + '. ' + t['event'] + ', ' + t['location'] + '.')
        for resource in t.get('links', []):
            line += r'\enspace ' + link(resource['label'], urljoin(p['siteUrl'], resource['url']))
        item(tex(t['title']), t['date'], line)

    section('Honours and Awards')
    for award in data['awards']:
        if award['description'] != thesis['nomination']:
            item(tex(award['title'].replace(' - ', ' – ')), award['date'], tex(award.get('cvDescription', award['description'])))

    section('Patent')
    patent = data['patent']
    item(tex(patent['title']), patent['number'])

    section('Relevant Coursework')
    add('textrow', tex(', '.join(data['courses']) + '.'))

    section('Math–AI')
    ai = data['mathAi']
    programme_links = {p['id']: link(p['title'], p['url']) for p in data['upcomingProgrammes']}
    attendance = ''.join(programme_links[part['programme']] if 'programme' in part else tex(part['text'])
                         for part in ai['attendance'])
    add('textrow', ' '.join([tex(ai['introduction']), attendance, rich(ai['blog'])]))
    for paragraph in [tex(ai['perspective']), rich(ai['projects'])]:
        lines.append(r'\vspace{4bp}')
        add('textrow', paragraph)

    return '\n'.join(lines) + '\n'


def build(data, output):
    compiler = shutil.which('pdflatex') or '/Library/TeX/texbin/pdflatex'
    if not Path(compiler).is_file():
        raise SystemExit('Install pdfLaTeX (TeX Live or MacTeX) to build the CV.')
    with tempfile.TemporaryDirectory(prefix='academic-cv-') as directory:
        work = Path(directory)
        shutil.copyfile(TEMPLATE, work / 'cv.tex')
        (work / 'entries.tex').write_text(entries(data), encoding='utf-8')
        cmd = [compiler, '-no-shell-escape', '-interaction=nonstopmode', '-halt-on-error', 'cv.tex']
        for _ in range(2):
            run = subprocess.run(cmd, cwd=work, capture_output=True, text=True, errors='replace',
                                 env=dict(os.environ, TZ='UTC'))
            if run.returncode:
                raise SystemExit(run.stdout[-1600:])
        if 'Overfull' in run.stdout:
            print('\n'.join(s for s in run.stdout.splitlines() if 'Overfull' in s))
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes((work / 'cv.pdf').read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('content/academic-profile.json'))
    parser.add_argument('--output', type=Path, default=Path('output/pdf/durgesh-kumar-cv.pdf'))
    args = parser.parse_args()
    build(json.loads(args.data.read_text(encoding='utf-8')), args.output)
    print(args.output.resolve())


if __name__ == '__main__':
    main()
