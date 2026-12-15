"""Build the paper and scientific figure directly from the archived result."""
import argparse
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent
REPORT = 'ALP_ttbar_Toy_MC_v4.0c_Exploratory_Pilot.pdf'
TITLE = 'ALP–tt̄ Toy MC v4.0c — Material Categories in a 17 MeV Displaced ALP Dielectron Search (Exploratory Pilot)'
FIGURE = 'material_category_templates.png'
NAVY = colors.HexColor('#152c44')
TEAL = colors.HexColor('#166b73')
MUTED = colors.HexColor('#486070')
RULE = colors.HexColor('#c6d5dc')


def prepare_styles():
    fonts = Path(os.environ.get('ALP_REPORT_FONT_DIR', '/usr/share/fonts/truetype/dejavu'))
    for name, filename in (('DejaVu', 'DejaVuSans.ttf'), ('DejaVuB', 'DejaVuSans-Bold.ttf')):
        pdfmetrics.registerFont(TTFont(name, str(fonts / filename)))
    pdfmetrics.registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVuB')
    body = ParagraphStyle('body', fontName='DejaVu', fontSize=9.4, leading=14.2,
                          textColor=NAVY, spaceAfter=8)
    return {
        'body': body,
        'small': ParagraphStyle('small', parent=body, fontSize=8, leading=11, textColor=MUTED),
        'header': ParagraphStyle('head', parent=body, fontName='DejaVuB', fontSize=13,
                                 leading=17, spaceBefore=8, spaceAfter=6, keepWithNext=True),
        'title': ParagraphStyle('title', parent=body, fontName='DejaVuB', fontSize=23,
                                leading=29, spaceAfter=12),
        'status': ParagraphStyle('status', parent=body, fontName='DejaVuB', fontSize=9, textColor=TEAL),
        'table': ParagraphStyle('table', parent=body, fontSize=8.2, leading=11, spaceAfter=0),
        'table_head': ParagraphStyle('table_head', parent=body, fontName='DejaVuB',
                                      fontSize=8.2, leading=11, textColor=colors.white),
        'formula': ParagraphStyle('formula', parent=body, alignment=TA_CENTER, spaceAfter=10),
    }


def draw_page(canvas, document):
    canvas.setStrokeColor(RULE)
    canvas.line(21*mm, 17*mm, 189*mm, 17*mm)
    canvas.setFont('DejaVu', 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(21*mm, 12*mm, 'Won Shik Paik  /  ALP–tt̄ Toy MC v4.0c')
    canvas.drawRightString(189*mm, 12*mm, str(document.page))


def draw_templates(result, path):
    edges = result['mass_bin_edges_mev']
    selected = result['comparisons']['two_full_cut']
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 2.8), constrained_layout=True)
    for ax, key, title in (
        (axes[0], 'signal', 'ALP signal template'),
        (axes[1], 'background_raw', 'Conversion background template'),
    ):
        values = np.asarray(selected[key])
        ax.stairs(values[0], edges, label='Near material', color='#ae5928', linewidth=2)
        ax.stairs(values[1], edges, label='Far from material', color='#166b73', linewidth=2)
        ax.set_title(title, loc='left', fontsize=10, weight='bold')
        ax.set_xlabel(r'$m_{ee}$ (MeV/$c^2$)')
        ax.set_ylabel('Weighted yield per bin')
        ax.grid(axis='y', color='.88', linewidth=.7)
        ax.spines[['top', 'right']].set_visible(False)
        ax.legend(loc='best', frameon=False, fontsize=8)
        ax.set_ylim(bottom=0)
    fig.savefig(path, dpi=210, facecolor='white')
    plt.close(fig)


def make_report(result, target):
    styles = prepare_styles()
    story = []

    def paragraph(text, style='body'):
        story.append(Paragraph(text, styles[style]))

    def section(name):
        paragraph(name, 'header')

    methods = result['comparisons']
    baseline = methods['one_full_cut']['expected_ul']
    grouped = methods['two_full_cut']['expected_ul']
    released = methods['two_no_full_cut']['expected_ul']
    gain = 100 * (1 - grouped / baseline)
    ratio = grouped / baseline

    paragraph('EXPLORATORY PILOT', 'status')
    paragraph('ALP–tt̄ Toy MC v4.0c<br/>Material Categories in a 17 MeV Displaced ALP Dielectron Search', 'title')
    paragraph('A joint mass-fit pilot in simplified LHCb VELO geometry')
    paragraph('<b>Won Shik Paik</b> · Independent Researcher, Auckland, New Zealand<br/>16 December 2026', 'small')
    section('Abstract')
    paragraph(
        'This exploratory toy Monte Carlo pilot tests whether vertex proximity to detector material '
        'adds information to the invariant-mass analysis of a displaced 17 MeV ALP decaying to '
        'e⁺e⁻ in associated top-pair production. In the simplified v4.0b VELO geometry, one '
        'independent calibration seed fixes the full-tag cut. Eight evaluation seeds form matched '
        'templates for a single mass spectrum and a simultaneous near/far material fit. '
        f'The nominal expected upper-limit indicator changes from {baseline:.6f} to {grouped:.6f} '
        f'({gain:.1f}% lower) for the same surviving candidates. Releasing the final tag threshold '
        f'while keeping the categories raises the indicator to {released:.6f}. The pilot uses fixed '
        'background templates and zero additional pile-up overlay.'
    )
    section('1. Research question')
    paragraph(
        'The v4.0b study [1, 2] used a material tag to reduce photon conversions that can resemble '
        'displaced dielectron decays. This pilot retains the tag and tests whether the same selected '
        'candidates carry additional information when their near/far labels are included in the '
        'mass likelihood. Category-based mass fits in rare-decay measurements provide a precedent '
        'for the analysis strategy [3].'
    )
    section('2. Samples and frozen comparison')
    paragraph(
        'The pilot uses the 17 MeV signal and conversion-only background of the v4.0b toy, '
        'configuration A1, event arm M and overlay x = 0. The inherited full-tag scan on seed '
        '460 selects λ ≥ 9.0. Seeds 450–457 supply the evaluation templates. The same selected '
        'events, weights and mass bins enter both primary analyses. Per-seed weighted yields '
        'are averaged into one template per hypothesis. They are never interpreted as eight '
        'separate measured limits or as eight times the exposure.'
    )
    paragraph(
        'An event is near material if its reconstructed longitudinal position is within the '
        'modelled half-width plus twice its estimated longitudinal uncertainty for any generator '
        'material band. The other events form the far category. Both fits use the bin edges '
        '0, 10, 14, 17, 20, 24, 35 and 60 MeV/c². The diagnostic that releases the final tag '
        'threshold retains the parent toy’s conversion-only trimming of 1% from each tail.'
    )

    story.append(PageBreak())
    section('3. Statistical model')
    paragraph(
        'Each disjoint mass/category bin is Poisson with expectation bᵢ + μsᵢ, where μ is a '
        'dimensionless multiplier on the toy signal normalisation. The calculation floors each '
        'underlying background bin at 0.05 expected events. The single-spectrum model sums the '
        'same floored near/far templates, so the aggregate expected background is identical '
        'between the two primary analyses.'
    )
    paragraph(
        'For trial μ the likelihood-ratio ordering uses Σᵢ nᵢ ln(1 + μsᵢ/bᵢ). The lower-tail '
        'probability under signal plus background is divided by the corresponding background-only '
        'probability, using the background-only median score as the reference. The pilot locates '
        'the approximate 0.05 crossing with 16,000 Poisson pseudoexperiments per hypothesis. '
        'Fixed random streams are reused across trial strengths. The statistic is a finite-'
        'simulation expected-limit indicator under the specified templates.'
    )
    section('4. Results')
    rows = [
        ('Mass analysis', 'Final full-tag cut', 'Expected limit ↓', 'Ratio to reference'),
        ('Single spectrum', 'λ ≥ 9', f'{baseline:.6f}', '1.000'),
        ('Near/far joint fit', 'λ ≥ 9', f'{grouped:.6f}', f'{ratio:.3f}'),
        ('Near/far joint fit', 'Released', f'{released:.6f}', f'{released/baseline:.3f}'),
    ]
    table = Table([
        [Paragraph(cell, styles['table_head' if index == 0 else 'table']) for cell in row]
        for index, row in enumerate(rows)
    ], colWidths=[54*mm, 39*mm, 36*mm, 38*mm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), NAVY),
        ('BACKGROUND', (0,2), (-1,2), colors.HexColor('#e3f3f2')),
        ('LINEBELOW', (0,1), (-1,-1), .35, RULE),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(table)
    story.append(Spacer(1, 7))
    paragraph(
        'Table 1. Nominal expected upper-limit indicators for the same toy signal normalisation. '
        'Lower values correspond to a stronger expected limit in this model.', 'small'
    )
    selected = methods['two_full_cut']
    s = np.asarray(selected['signal']).sum(axis=1)
    b = np.asarray(selected['background_raw']).sum(axis=1)
    paragraph(
        f'The matched comparison retains mean weighted signal yields of {s[0]:.1f} near material '
        f'and {s[1]:.1f} far from it. The raw background yields are {b[0]:.3f} and {b[1]:.3f}, '
        'respectively, before applying the bin floor. The categories therefore provide different '
        'signal-to-background mixtures even with the same aggregate selected sample.'
    )
    story.append(Image(str(target / FIGURE), width=165*mm, height=61*mm))
    paragraph(
        'Figure 1. Seed-averaged weighted mass templates after the full-tag cut. Background '
        'values are plotted before the bin floor. Separate y-axis scales are used.', 'small'
    )

    story.append(PageBreak())
    section('5. Interpretation and limitations')
    paragraph(
        'At a fixed tag threshold the category labels retain information about how the '
        'surviving signal and conversions are distributed. The result supports evaluating a '
        'category fit downstream of the tag. Releasing the threshold increases the selected '
        'conversion background and weakens the nominal expected limit despite preserving more signal.'
    )
    paragraph(
        'This is a single-geometry, single-mass, single-overlay pilot. It includes only modelled '
        'conversions as background, and the inherited conversion-tail trimming uses the known '
        'simulated background identity. The templates are seed-averaged and held fixed. '
        'No background shape or normalisation uncertainty, template statistical uncertainty, '
        'or detector calibration is propagated. The low counts, bin floor and finite simulation '
        'can affect the median-based statistic. The observed improvement has no estimated '
        'sampling interval in this pilot. The output is a sensitivity comparison within the toy.'
    )
    paragraph(
        'The result JSON also records a diagnostic with every background bin scaled by 1.2 '
        'and a separate random stream. This probes a second fixed template and has no '
        'interpretation as a nuisance-parameter interval. Because the median is discrete, '
        'the limit indicator can change nonmonotonically under such a rescaling.'
    )
    section('6. Independent follow-up')
    paragraph(
        'Keep the full-tag cut and matched candidates at the centre of the comparison. '
        'Freeze the category rule and mass bins using calibration samples, and use unused '
        'seeds for evaluation. Use a common background model with shared normalisation and '
        'shape variations, constrained by simulated control data, and examine one nonzero '
        'overlay condition. Report the ratio of expected limits and its precision. The '
        'nominal pilot difference is a planning input for that study.'
    )
    section('7. Code and data availability')
    paragraph(
        'The companion archive contains the analysis code, configuration, per-seed weighted '
        'histograms, fixed-template results, execution log, report source and imported v4.0b '
        'code and tables. File integrity can be checked with the included SHA-256 manifest.'
    )
    section('References')
    paragraph('[1] W. S. Paik, ALP-ttbar Toy MC v4.0b post-registration, 2026. '
              '<link href="https://doi.org/10.5281/zenodo.25177633">doi:10.5281/zenodo.25177633</link>.', 'small')
    paragraph('[2] W. S. Paik, ALP-ttbar Toy MC v4.0b pre-registration, 2026. '
              '<link href="https://doi.org/10.5281/zenodo.25147235">doi:10.5281/zenodo.25147235</link>.', 'small')
    paragraph('[3] LHCb Collaboration, Evidence for the decay B⁰ → μ⁺μ⁻ and improved measurements '
              'of the decay B<sub>s</sub>⁰ → μ⁺μ⁻, 2026. '
              '<link href="https://arxiv.org/abs/2611.00230">arXiv:2611.00230</link>.', 'small')

    doc = SimpleDocTemplate(str(target / REPORT), pagesize=A4, leftMargin=21*mm,
                            rightMargin=21*mm, topMargin=18*mm, bottomMargin=22*mm,
                            title=TITLE,
                            author='Won Shik Paik', subject='Exploratory toy Monte Carlo research note')
    doc.build(story, onFirstPage=draw_page, onLaterPages=draw_page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'rebuilt_report')
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result = json.loads((ROOT / 'pilot_results.json').read_text())
    draw_templates(result, args.output_dir / FIGURE)
    make_report(result, args.output_dir)


if __name__ == '__main__':
    main()
