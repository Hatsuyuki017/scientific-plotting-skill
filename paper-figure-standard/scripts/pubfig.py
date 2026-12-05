r"""pubfig: journal figure packages whose every text object is typeset by real LaTeX (XeLaTeX).

中文：期刊级图包工具。图内全部文字经 XeLaTeX 排版；一张 Matplotlib 图经 PGF 源生成 PDF、SVG，再由 PDF 栅格化为 600 dpi 的 PNG 与 TIFF，另写 caption.txt；同时负责字体探测、文字审查、布局检查、机检与目视复核图。

Generalised from the Krill workspace module Code/figure_standard/krill_figstyle.py, which implements
Document/FIGURE_STANDARD.md (effective 2026-10-10). Workspace-specific colour encodings were left out; the
LaTeX chain, export, QA and no-delete rules are the same.

Chain (one Matplotlib figure -> one PGF source -> four files):

    <id>.pgf --xelatex (pgfsys-xetex)   --> XDV --xdvipdfmx--> <id>.pdf   vector, embedded fonts, real text
    <id>.pgf --xelatex (pgfsys-dvisvgm) --> XDV --dvisvgm----> <id>.svg   vector, <text> + embedded WOFF2 fonts
    <id>.pdf --PyMuPDF raster (>= 600 dpi)------------------> <id>.png  (RGB) and <id>.tiff (RGB, LZW)

Matplotlib's PGF backend hands every string (tick labels, offsets, colorbar ticks, legends, panel letters) to
XeLaTeX; MathText is never used. Fonts are resolved by compiling probe documents: text font Arial > Helvetica >
TeX Gyre Heros (Helvetica clone) > DejaVu Sans; math operators Fira Math > TeX Gyre DejaVu Math > Latin Modern
Math. Digits, Latin and Greek letters in math mode come from the text font, so numbers look the same in text and
math. The resolved fonts are written into every package's metadata.

The module never deletes files. Scratch work goes to <tempdir>/pubfig/<figure_id>/ and is overwritten.
"""
from __future__ import annotations

import base64
import datetime as _dt
import hashlib
import html as _html
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

import matplotlib

matplotlib.use("pgf")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

__version__ = "1.0.0"
STANDARD = "Krill workspace FIGURE_STANDARD.md (2026-10-10), generalised"

MM = 1 / 25.4
WIDTH_DOUBLE_MM = 183.0
WIDTH_SINGLE_MM = 89.0
RASTER_DPI = 600
MIN_TEXT_PT = 6.0      # text below this size must be recorded and reviewed by eye
MIN_GLYPH_PT = 5.0     # hard floor, scripts included

# Colour-vision-friendly palette (Okabe & Ito 2008) and neutral greys.
OKABE_ITO = {"black": "#000000", "orange": "#E69F00", "skyblue": "#56B4E9", "green": "#009E73",
             "yellow": "#F0E442", "blue": "#0072B2", "vermillion": "#D55E00", "purple": "#CC79A7",
             "grey": "#7F7F7F"}
NEUTRAL = {"axis": "#222222", "light": "#BDBDBD", "mid": "#8C8C8C", "dark": "#4D4D4D", "land": "#D9D9D9"}

ENGINE = "xelatex"

TEXT_FONT_CANDIDATES = [
    {"name": "Arial", "token": "arial", "regular": "Arial", "italic": "Arial Italic", "bold": "Arial Bold",
     "bolditalic": "Arial Bold Italic"},
    {"name": "Helvetica", "token": "helvetica", "regular": "Helvetica", "italic": "Helvetica Oblique",
     "bold": "Helvetica Bold", "bolditalic": "Helvetica Bold Oblique"},
    {"name": "TeX Gyre Heros (Helvetica clone)", "token": "texgyreheros", "regular": "texgyreheros-regular.otf",
     "italic": "texgyreheros-italic.otf", "bold": "texgyreheros-bold.otf",
     "bolditalic": "texgyreheros-bolditalic.otf"},
    {"name": "DejaVu Sans", "token": "dejavusans", "regular": "DejaVu Sans", "italic": "DejaVu Sans Oblique",
     "bold": "DejaVu Sans Bold", "bolditalic": "DejaVu Sans Bold Oblique"},
]
MATH_FONT_CANDIDATES = [
    {"name": "Fira Math", "token": "firamath", "file": "FiraMath-Regular.otf"},
    {"name": "TeX Gyre DejaVu Math", "token": "texgyredejavumath", "file": "texgyredejavu-math.otf"},
    {"name": "Latin Modern Math", "token": "latinmodernmath", "file": "latinmodern-math.otf"},
]
# Optional: a larger U+2218 ring so that ^{\circ} degree signs stay legible at 7 pt.
RING_FONT = {"name": "Lete Sans Math", "token": "letesansmath", "file": "LeteSansMath.otf"}

SCRATCH_ROOT = Path(os.environ.get("PUBFIG_SCRATCH", Path(tempfile.gettempdir()) / "pubfig"))
TEX_ENV = {"extra_mem_top": "30000000", "extra_mem_bot": "20000000"}  # capacity for dense vector point clouds

_FONTS: dict | None = None


# ----------------------------------------------------------------------------- small utilities
def _sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _tmp_sibling(dst: Path) -> Path:
    return dst.with_name(f".{dst.stem}.pubfig-tmp{dst.suffix}")


def install_file(src, dst) -> None:
    """Copy content to a temporary sibling, then atomically replace dst. Safe for iCloud 'dataless' files; nothing
    is deleted."""
    dst = Path(dst)
    tmp = _tmp_sibling(dst)
    shutil.copyfile(src, tmp)
    os.replace(tmp, dst)


def write_text_atomic(path, text: str) -> None:
    path = Path(path)
    tmp = _tmp_sibling(path)
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def save_image_atomic(img, path, **kw) -> None:
    path = Path(path)
    tmp = _tmp_sibling(path)
    img.save(tmp, **kw)  # the temporary name keeps the suffix, so PIL infers the format
    os.replace(tmp, path)


def _scratch(figure_id: str, kind: str) -> Path:
    d = SCRATCH_ROOT / re.sub(r"[^A-Za-z0-9_.-]", "_", figure_id) / kind
    d.mkdir(parents=True, exist_ok=True)
    return d


def _protected_roots() -> list[Path]:
    raw = os.environ.get("PUBFIG_PROTECTED", "")
    return [Path(p).expanduser().resolve() for p in raw.split(os.pathsep) if p.strip()]


def assert_not_protected(path, extra=()) -> None:
    """Refuse to write under a protected template directory (env PUBFIG_PROTECTED, os.pathsep-separated, or extra)."""
    p = Path(path).expanduser().resolve()
    for root in [*_protected_roots(), *[Path(x).expanduser().resolve() for x in extra]]:
        if p == root or root in p.parents:
            raise PermissionError(f"refusing to write under protected directory {root}")


def _run(cmd, cwd, log_lines, timeout=900):
    env = os.environ.copy()
    for k, v in TEX_ENV.items():
        env.setdefault(k, v)
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    log_lines.append({"cmd": [str(c) for c in cmd], "returncode": p.returncode,
                      "stdout_tail": p.stdout[-800:], "stderr_tail": p.stderr[-800:]})
    if p.returncode != 0:
        raise RuntimeError(f"command failed ({p.returncode}): {' '.join(map(str, cmd))}\n{p.stdout[-3000:]}\n{p.stderr[-2000:]}")
    return p


# ----------------------------------------------------------------------------- font resolution and preamble
def _fontspec(cmd: str, f: dict) -> str:
    return (rf"\{cmd}{{{f['regular']}}}[ItalicFont={{{f['italic']}}},BoldFont={{{f['bold']}}},"
            rf"BoldItalicFont={{{f['bolditalic']}}}]")


def build_preamble(text: dict, math: dict, ring: dict | None = None, greek_from_text: bool = True) -> str:
    """XeLaTeX preamble: fontspec text font, unicode-math operators, digits/Latin(/Greek) from the text font,
    script sizes clamped to >= 5 pt, no ssty optical variants (they have no Unicode code point in SVG text)."""
    up = "up/num,up/Latin,up/latin" + (",up/Greek,up/greek" if greek_from_text else "")
    it = "it/Latin,it/latin" + (",it/Greek,it/greek" if greek_from_text else "")
    lines = [
        r"\usepackage{fontspec}",
        _fontspec("setmainfont", text),
        _fontspec("setsansfont", text),
        r"\renewcommand{\familydefault}{\sfdefault}",
        r"\usepackage[warnings-off={mathtools-colon,mathtools-overbracket}]{unicode-math}",
        rf"\setmathfont{{{math['file']}}}[script-features={{}},sscript-features={{}}]",
        rf"\setmathfont{{{text['regular']}}}[range={{{up}}}]",
        rf"\setmathfont{{{text['italic']}}}[range={{{it}}}]",
        rf"\setmathfont{{{text['bold']}}}[range={{bfup/num,bfup/Latin,bfup/latin}}]",
    ]
    if ring:
        lines.append(rf'\setmathfont{{{ring["file"]}}}[range={{"2218}},script-features={{}},sscript-features={{}}]')
    lines += [
        rf"\setmathrm{{{text['regular']}}}[ItalicFont={{{text['italic']}}},BoldFont={{{text['bold']}}}]",
        r"\providecommand{\mathdefault}[1]{#1}",
        r"\makeatletter",
        r"\gdef\calculate@math@sizes{%",
        r"  \dimen@\f@size\p@",
        r"  \@tempdimb\defaultscriptratio\dimen@",
        r"  \ifdim\@tempdimb<5\p@ \@tempdimb5\p@\fi",
        r"  \dimen@\defaultscriptscriptratio\dimen@",
        r"  \ifdim\dimen@<5\p@ \dimen@5\p@\fi",
        r"  \expandafter\xdef\csname S@\f@size\endcsname{%",
        r"    \gdef\noexpand\tf@size{\f@size}%",
        r"    \gdef\noexpand\sf@size{\strip@pt\@tempdimb}%",
        r"    \gdef\noexpand\ssf@size{\strip@pt\dimen@}%",
        r"    \noexpand\math@fontstrue}}",
        r"\makeatother",
        r"\ExplSyntaxOn",
        r"\cs_gset:Nn \__um_superscript:n { #1 }",
        r"\ExplSyntaxOff",
    ]
    return "\n".join(lines)


_PROBE_BODY = (r"Ag 0123456789 \textbf{Bold} \textit{Italic} "
               r"$x_{1}^{-2}\;10^{3}\;-0.25\;\mathrm{m\,s^{-1}}\;60^{\circ}\mathrm{S}\;\times\;\pm\;\leq\;\geq$")
_PROBE_GREEK = r" $\alpha\beta\Gamma\Delta\mu$"


def _probe(preamble: str, body: str, tag: str) -> tuple[bool, str]:
    d = _scratch("_font_probe", tag)
    (d / "p.tex").write_text("\n".join([r"\documentclass{article}", preamble, r"\begin{document}", body,
                                        r"\end{document}", ""]), encoding="utf-8")
    try:
        p = subprocess.run([ENGINE, "-no-pdf", "-interaction=nonstopmode", "-halt-on-error", "p.tex"], cwd=d,
                           capture_output=True, text=True, timeout=240)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)
    log = (d / "p.log").read_text(encoding="utf-8", errors="replace") if (d / "p.log").exists() else p.stdout
    ok = p.returncode == 0 and "Missing character" not in log
    return ok, log[-1500:]


def resolve_fonts(force: bool = False) -> dict:
    """Pick text/math fonts by compiling probe documents. Override with env PUBFIG_TEXT_FONT (prefix of a
    candidate name, e.g. 'Arial') or PUBFIG_MATH_FONT (prefix, e.g. 'Fira'). Raises RuntimeError with the probe
    log if nothing compiles: report blocked_latex_dependency, never fall back to MathText."""
    global _FONTS
    if _FONTS and not force:
        return _FONTS
    if shutil.which(ENGINE) is None:
        raise RuntimeError("blocked_latex_dependency: xelatex not found on PATH")
    want_t = os.environ.get("PUBFIG_TEXT_FONT", "").lower()
    want_m = os.environ.get("PUBFIG_MATH_FONT", "").lower()
    tried = []
    math = None
    for m in MATH_FONT_CANDIDATES:
        if want_m and not m["name"].lower().startswith(want_m):
            continue
        ok, log = _probe(r"\usepackage{unicode-math}" + "\n" + rf"\setmathfont{{{m['file']}}}", r"$x+1=\alpha$", "math")
        tried.append({"math": m["name"], "ok": ok})
        if ok:
            math = m
            break
    if math is None:
        raise RuntimeError(f"blocked_latex_dependency: no usable OpenType math font; tried {tried}")
    ring = None
    ok, _ = _probe(r"\usepackage{unicode-math}" + "\n" + rf"\setmathfont{{{RING_FONT['file']}}}", r"$x^{\circ}$", "ring")
    if ok:
        ring = RING_FONT
    last_log = ""
    for t in TEXT_FONT_CANDIDATES:
        if want_t and not t["name"].lower().startswith(want_t):
            continue
        for greek in (True, False):
            pre = build_preamble(t, math, ring, greek_from_text=greek)
            ok, last_log = _probe(pre, _PROBE_BODY + _PROBE_GREEK, f"text_{t['token']}_{int(greek)}")
            tried.append({"text": t["name"], "greek_from_text": greek, "ok": ok})
            if ok:
                _FONTS = {"text": t, "math": math, "ring": ring, "greek_from_text": greek, "preamble": pre,
                          "probes": tried, "fallback_used": t["name"] != "Arial"}
                return _FONTS
    raise RuntimeError(f"blocked_latex_dependency: no text font compiled; tried {tried}\n{last_log}")


def font_record() -> dict:
    f = resolve_fonts()
    return {"text": f["text"]["name"], "text_files_or_names": {k: f["text"][k] for k in ("regular", "italic", "bold", "bolditalic")},
            "math_operators": f["math"]["name"] + f" ({f['math']['file']})",
            "degree_ring": (f["ring"]["name"] if f["ring"] else "math font's own U+2218"),
            "digits_latin_in_math": f["text"]["name"],
            "greek_in_math": f["text"]["name"] if f["greek_from_text"] else f["math"]["name"],
            "fallback_used": f["fallback_used"],
            "notes": "ssty optical variants disabled; math script sizes clamped to >= 5 pt; primes set without extra raise"}


# ----------------------------------------------------------------------------- style
def use_style(base_fontsize: float = 7.5) -> dict:
    """Workspace default style; every string is typeset by XeLaTeX through the PGF backend. Returns font record."""
    fonts = resolve_fonts()
    plt.rcParams.update({
        "pgf.texsystem": ENGINE,
        "pgf.rcfonts": False,
        "pgf.preamble": fonts["preamble"],
        "text.usetex": False,          # the PGF backend typesets every string with LaTeX regardless of this flag
        "font.family": "sans-serif",
        "font.size": base_fontsize,
        "axes.titlesize": base_fontsize,
        "axes.labelsize": base_fontsize,
        "xtick.labelsize": base_fontsize - 0.5,
        "ytick.labelsize": base_fontsize - 0.5,
        "legend.fontsize": base_fontsize - 0.5,
        "legend.title_fontsize": base_fontsize - 0.5,
        "axes.formatter.use_mathtext": True,   # tick labels emitted as $\mathdefault{...}$ -> LaTeX math mode
        "axes.formatter.limits": (-3, 4),
        "axes.unicode_minus": False,            # minus comes from LaTeX math, not a Unicode glyph
        "axes.linewidth": 0.6,
        "axes.edgecolor": NEUTRAL["axis"],
        "axes.labelcolor": "#111111",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlepad": 3.0,
        "axes.labelpad": 2.5,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.minor.width": 0.45, "ytick.minor.width": 0.45,
        "xtick.major.size": 2.8, "ytick.major.size": 2.8,
        "xtick.minor.size": 1.6, "ytick.minor.size": 1.6,
        "xtick.major.pad": 2.0, "ytick.major.pad": 2.0,
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.color": NEUTRAL["axis"], "ytick.color": NEUTRAL["axis"],
        "lines.linewidth": 1.0,
        "lines.markersize": 3.0,
        "patch.linewidth": 0.6,
        "hatch.linewidth": 0.5,
        "legend.frameon": False,
        "legend.borderaxespad": 0.3,
        "legend.handlelength": 1.6,
        "legend.labelspacing": 0.3,
        "legend.columnspacing": 1.0,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.bbox": None,          # canvas = final print size; never tight-crop one format alone
        "savefig.dpi": RASTER_DPI,     # resolution of any rasterized layer embedded in the vector output
        "figure.dpi": 150,
        "pcolormesh.snap": True,
        "image.cmap": "viridis",
        "image.interpolation": "nearest",
    })
    return font_record()


def new_figure(width_mm: float = WIDTH_DOUBLE_MM, height_mm: float = 100.0, **kw):
    return plt.figure(figsize=(width_mm * MM, height_mm * MM), **kw)


def panel_label(ax, letter: str, x: float = -0.10, y: float = 1.02, fontsize: float = 9.0, transform=None, **kw):
    """Lower-case bold panel letter at a fixed position (default top-left, outside the axes)."""
    kw.setdefault("ha", "left")
    kw.setdefault("va", "bottom")
    return ax.text(x, y, r"\textbf{%s}" % letter, transform=transform or ax.transAxes, fontsize=fontsize, **kw)


def vector_colorbar(fig, mappable, **kw):
    """Colorbar whose colour ramp stays vector (Matplotlib rasterizes ramps with >= 50 levels by default)."""
    cb = fig.colorbar(mappable, **kw)
    if getattr(cb, "solids", None) is not None:
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor("face")
    cb.outline.set_linewidth(0.5)
    return cb


# ----------------------------------------------------------------------------- LaTeX-safe formatters
def tex_num(x: float, nd: int = 2, signed: bool = False, thousands: bool = True) -> str:
    """Number as LaTeX math, e.g. -0.35 -> '$-0.35$', 4007 -> '$4{,}007$'."""
    s = f"{x:+.{nd}f}" if signed else f"{x:.{nd}f}"
    if thousands:
        neg = s.startswith("-")
        core = s.lstrip("+-")
        ip, _, fp = core.partition(".")
        ip = re.sub(r"(\d)(?=(\d{3})+$)", r"\1{,}", ip)
        core = ip + ("." + fp if fp else "")
        s = ("-" if neg else ("+" if signed and not neg else "")) + core
    return f"${s}$"


def lon_formatter(decimals: int = 0):
    def f(x, pos=None):
        hemi = r"\mathrm{W}" if x < 0 else (r"\mathrm{E}" if x > 0 else "")
        return rf"${abs(x):.{decimals}f}^{{\circ}}{hemi}$"
    return FuncFormatter(f)


def lat_formatter(decimals: int = 0):
    def f(x, pos=None):
        hemi = r"\mathrm{S}" if x < 0 else (r"\mathrm{N}" if x > 0 else "")
        return rf"${abs(x):.{decimals}f}^{{\circ}}{hemi}$"
    return FuncFormatter(f)


def date_formatter(fmt: str = "%d %b"):
    """Dates for LaTeX: numbers in math mode, month names as text, e.g. '$1$\\,Dec'."""
    import matplotlib.dates as mdates

    def f(x, pos=None):
        s = mdates.num2date(x).strftime(fmt)
        s = re.sub(r"\b0(\d)\b", r"\1", s) if "%d" in fmt else s
        return re.sub(r"(\d+)", r"$\1$", s).replace(" ", r"\,")
    return FuncFormatter(f)


def fixed_math_formatter(decimals: int = 2, signed: bool = False):
    def f(x, pos=None):
        v = f"{x:+.{decimals}f}" if signed else f"{x:.{decimals}f}"
        if v.startswith("-") and float(v) == 0:
            v = v[1:]
        return rf"$\mathdefault{{{v}}}$"
    return FuncFormatter(f)


def integer_math_formatter(thousands: bool = True):
    def f(x, pos=None):
        v = int(round(x))
        s = f"{v:,}".replace(",", "{,}") if thousands else str(v)
        return rf"$\mathdefault{{{s}}}$"
    return FuncFormatter(f)


def percent_formatter(decimals: int = 0, scale: float = 100.0):
    def f(x, pos=None):
        return rf"$\mathdefault{{{x * scale:.{decimals}f}\%}}$"
    return FuncFormatter(f)


UNITS = {
    "m_s": r"$\mathrm{m\,s^{-1}}$",
    "cm_s": r"$\mathrm{cm\,s^{-1}}$",
    "km": r"$\mathrm{km}$",
    "m": r"$\mathrm{m}$",
    "degC": r"$^{\circ}\mathrm{C}$",
    "per_m2": r"$\mathrm{m^{-2}}$",
    "nasc": r"$\mathrm{m^{2}\,nmi^{-2}}$",
    "years": r"years",
    "gbp": r"\pounds",
}


def tex_escape(s: str) -> str:
    """Escape LaTeX special characters in plain text (not math)."""
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{",
           "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(rep.get(c, c) for c in s)


# ----------------------------------------------------------------------------- in-figure text audit
_UNICODE_MATHLIKE = set("−–°′″²³¹⁰⁴⁵⁶⁷⁸⁹⁺⁻₀₁₂₃₄₅₆₇₈₉±×÷≤≥≈≠∞µμαβγδεθλσπΔΣΩ‰")
_STAT_RX = re.compile(r"(\bn\s*=|\bp\s*[<=>]|\br\s*=|R\^?\{?2|R²|\\pm|±|mean\s*=|median\s*=|SD\s*=|\bSE\b|"
                      r"\\chi|χ|\bAIC\b|\bCI\b|\*\*+)", re.I)


def _drawn_texts(fig) -> list:
    """Text artists that are actually drawn. Matplotlib keeps Text objects for ticks outside the view limits;
    those are skipped so that the audit and layout checks see only what appears on the page."""
    fig.canvas.draw()
    tick_all, tick_drawn = set(), set()
    for ax in fig.get_axes():
        for axis in (ax.xaxis, ax.yaxis):
            for tick in [*axis.get_major_ticks(), *axis.get_minor_ticks()]:
                tick_all.update({id(tick.label1), id(tick.label2)})
            try:
                drawn = axis._update_ticks()  # private but long-standing: the ticks Matplotlib draws
            except Exception:
                drawn = [*axis.get_major_ticks(), *axis.get_minor_ticks()]
            for tick in drawn:
                for lab in (tick.label1, tick.label2):
                    if lab.get_visible():
                        tick_drawn.add(id(lab))
    out = []
    for t in fig.findobj(match=matplotlib.text.Text):
        if not (t.get_text() and t.get_visible()):
            continue
        if id(t) in tick_all and id(t) not in tick_drawn:
            continue
        out.append(t)
    return out


def collect_text_objects(fig) -> list[dict]:
    """All drawn text artists after a full draw (ticks, offsets, legends, colorbars, annotations)."""
    return [{"text": t.get_text(), "fontsize": round(float(t.get_fontsize()), 2)} for t in _drawn_texts(fig)]


def audit_text(text_objects: list[dict], max_chars: int = 48) -> list[dict]:
    """Flags in-figure strings that break the text boundary or the LaTeX rule:
    unicode_glyph: a Unicode math glyph typed as a character (use LaTeX math instead);
    statistic_like / long_text: probably belongs in caption.txt;
    below_min_pt / below_glyph_floor: size rules."""
    out = []
    for t in text_objects:
        s = t["text"]
        plain = re.sub(r"\$[^$]*\$", "X", s)
        reasons = []
        bad = sorted({c for c in s if c in _UNICODE_MATHLIKE})
        if bad:
            reasons.append("unicode_glyph " + "".join(bad))
        if len(plain) > max_chars:
            reasons.append(f"long_text ({len(plain)} chars)")
        if _STAT_RX.search(s):
            reasons.append("statistic_like")
        if t["fontsize"] < MIN_GLYPH_PT:
            reasons.append(f"below_glyph_floor ({t['fontsize']} pt)")
        elif t["fontsize"] < MIN_TEXT_PT:
            reasons.append(f"below_min_pt ({t['fontsize']} pt)")
        if reasons:
            out.append({"text": s, "fontsize": t["fontsize"], "reasons": reasons})
    return out


def layout_check(fig, pad_px: float = 0.0) -> dict:
    """Geometric check on the drawn figure: text boxes that overlap each other or leave the canvas.
    Call before export_package (it closes the figure)."""
    import numpy as np
    W, H = fig.bbox.width, fig.bbox.height
    try:
        renderer = fig._get_renderer()  # works for every backend, the PGF one included
    except Exception:
        renderer = None
    items = []
    for t in _drawn_texts(fig):
        try:
            bb = t.get_window_extent()
        except Exception:
            continue
        if bb.width <= 0 or bb.height <= 0:
            continue
        poly = np.array([[bb.x0, bb.y0], [bb.x1, bb.y0], [bb.x1, bb.y1], [bb.x0, bb.y1]])
        rot = t.get_rotation() % 360
        if rot % 90 and renderer is not None:
            # rotated text: the drawn rectangle has the unrotated size and the same centre as its axis-aligned box
            try:
                t.set_rotation(0)
                b0 = t.get_window_extent(renderer)
            finally:
                t.set_rotation(rot)
            th = np.radians(rot)
            Rm = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
            half = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * [b0.width / 2, b0.height / 2]
            poly = np.array([(bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2]) + half @ Rm.T
        items.append((t.get_text(), bb, poly))
    outside = [s for s, bb, _ in items if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > W + 0.5 or bb.y1 > H + 0.5]

    def sat_overlap(P, Q):  # convex polygons overlap by more than pad_px on every separating axis
        for poly in (P, Q):
            for k in range(4):
                e = poly[(k + 1) % 4] - poly[k]
                n = np.array([-e[1], e[0]])
                nn = np.hypot(*n)
                if nn == 0:
                    continue
                n = n / nn
                a, b = P @ n, Q @ n
                if min(a.max(), b.max()) - max(a.min(), b.min()) <= pad_px:
                    return False
        return True
    overlaps = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][1], items[j][1]
            if (min(a.x1, b.x1) - max(a.x0, b.x0) > pad_px) and (min(a.y1, b.y1) - max(a.y0, b.y0) > pad_px) \
                    and sat_overlap(items[i][2], items[j][2]):
                overlaps.append((items[i][0], items[j][0]))
    return {"n_text": len(items), "overlaps": overlaps, "outside_canvas": outside}


# ----------------------------------------------------------------------------- export
_IMG_RX = re.compile(r"\\(?:pgfimage|includegraphics)\[(?P<opts>[^\]]*)\]\{(?P<file>[^}]+)\}")


def _svg_pgf_source(pgf_text: str) -> tuple[str, list[str]]:
    """Replace \\pgfimage calls by a placeholder macro understood by the dvisvgm pass."""
    files = []

    def sub(m):
        opts = dict(kv.split("=", 1) for kv in m.group("opts").split(",") if "=" in kv)
        files.append(m.group("file"))
        return r"\pubfigsvgimage{%s}{%s}{PUBFIGIMG%d}" % (opts.get("width", "1in"), opts.get("height", "1in"), len(files) - 1)
    return _IMG_RX.sub(sub, pgf_text), files


_SVG_IMAGE_MACRO = r"""
\newlength{\pubfigimgw}\newlength{\pubfigimgh}
\newcommand{\pubfigsvgimage}[3]{\setlength{\pubfigimgw}{#1}\setlength{\pubfigimgh}{#2}%
\hbox to \pubfigimgw{\vbox to \pubfigimgh{\vss\hbox{\raise\pubfigimgh\hbox{\special{dvisvgm:raw <image x="{?x}" y="{?y}" width="\strip@pt\dimexpr0.99626\pubfigimgw\relax" height="\strip@pt\dimexpr0.99626\pubfigimgh\relax" preserveAspectRatio="none" xlink:href="#3"/>}}}}\hss}}
"""


def _wrapper(pgf_name: str, svg: bool, preamble: str) -> str:
    lines = [r"\documentclass[border=0pt]{standalone}"]
    if svg:
        lines.append(r"\def\pgfsysdriver{pgfsys-dvisvgm.def}")
    lines += [r"\usepackage{pgf}", preamble]
    if svg:
        lines += [r"\makeatletter", _SVG_IMAGE_MACRO.strip(), r"\makeatother"]
    lines += [r"\begin{document}", rf"\input{{{pgf_name}}}", r"\end{document}", ""]
    return "\n".join(lines)


def _raster(pdf_path: Path, png_path: Path, tiff_path: Path, dpi: int):
    import pymupdf as fitz
    from PIL import Image
    doc = fitz.open(pdf_path)
    if len(doc) != 1:
        raise RuntimeError(f"expected one-page PDF, got {len(doc)}")
    page = doc[0]
    pix = page.get_pixmap(dpi=dpi, alpha=False, colorspace=fitz.csRGB)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    img.save(png_path, dpi=(dpi, dpi), optimize=True)
    img.save(tiff_path, dpi=(dpi, dpi), compression="tiff_lzw")
    w, h = page.rect.width, page.rect.height
    doc.close()
    return w, h, img.size


def _compile_pgf(tmp: Path, figure_id: str, log_lines: list, preamble: str) -> None:
    pgf = tmp / f"{figure_id}.pgf"
    (tmp / f"{figure_id}_pdf.tex").write_text(_wrapper(pgf.name, False, preamble), encoding="utf-8")
    _run([ENGINE, "-no-pdf", "-interaction=nonstopmode", "-halt-on-error", f"{figure_id}_pdf.tex"], tmp, log_lines)
    _run(["xdvipdfmx", "-q", "-o", f"{figure_id}.pdf", f"{figure_id}_pdf.xdv"], tmp, log_lines)
    svg_src, img_files = _svg_pgf_source(pgf.read_text(encoding="utf-8"))
    (tmp / f"{figure_id}_svgsrc.pgf").write_text(svg_src, encoding="utf-8")
    (tmp / f"{figure_id}_svg.tex").write_text(_wrapper(f"{figure_id}_svgsrc.pgf", True, preamble), encoding="utf-8")
    _run([ENGINE, "-no-pdf", "-interaction=nonstopmode", "-halt-on-error", f"{figure_id}_svg.tex"], tmp, log_lines)
    _run(["dvisvgm", "--font-format=woff2", "--exact-bbox", "--bbox=papersize", "-o", f"{figure_id}.svg",
          f"{figure_id}_svg.xdv"], tmp, log_lines)
    svg_path = tmp / f"{figure_id}.svg"
    s = svg_path.read_text(encoding="utf-8")
    for i, fn in enumerate(img_files):
        data = base64.b64encode((tmp / fn).read_bytes()).decode("ascii")
        s = re.sub(rf"(['\"])PUBFIGIMG{i}\1", lambda m: f"{m.group(1)}data:image/png;base64,{data}{m.group(1)}", s)
    if "PUBFIGIMG" in s:
        raise RuntimeError("unresolved raster placeholder in SVG")
    svg_path.write_text(s, encoding="utf-8")


def _tool_versions() -> dict:
    def first(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip().splitlines()[0]
        except Exception:
            return None
    import pymupdf
    return {"engine": first([ENGINE, "--version"]), "xdvipdfmx": first(["xdvipdfmx", "--version"]),
            "dvisvgm": first(["dvisvgm", "--version"]), "matplotlib": matplotlib.__version__,
            "pymupdf": pymupdf.VersionBind, "python": platform.python_version(), "platform": platform.platform()}


def export_package(fig, out_dir, figure_id: str, caption: str, *, build_dir=None, raster_dpi: int = RASTER_DPI,
                   extra_meta: dict | None = None, close: bool = True) -> dict:
    """Write <out_dir>/<figure_id>/{<id>.pdf,.tiff,.png,.svg,caption.txt} from one PGF source typeset by XeLaTeX.
    LaTeX sources, logs and <id>_export_meta.json go to build_dir (default <out_dir>/_build/<figure_id>)."""
    out_dir = Path(out_dir)
    pkg = out_dir / figure_id
    build = Path(build_dir) if build_dir else out_dir / "_build" / figure_id
    assert_not_protected(pkg)
    assert_not_protected(build)
    pkg.mkdir(parents=True, exist_ok=True)
    build.mkdir(parents=True, exist_ok=True)
    fonts = resolve_fonts()
    log_lines: list = []
    texts = collect_text_objects(fig)
    layout = layout_check(fig)
    w_in, h_in = fig.get_size_inches()
    tmp = _scratch(figure_id, "export")
    fig.savefig(tmp / f"{figure_id}.pgf", backend="pgf")
    _compile_pgf(tmp, figure_id, log_lines, fonts["preamble"])
    pw, ph, px = _raster(tmp / f"{figure_id}.pdf", tmp / f"{figure_id}.png", tmp / f"{figure_id}.tiff", raster_dpi)
    for ext in ("pdf", "svg", "png", "tiff"):
        install_file(tmp / f"{figure_id}.{ext}", pkg / f"{figure_id}.{ext}")
    used_imgs = sorted(set(m.group("file") for m in _IMG_RX.finditer((tmp / f"{figure_id}.pgf").read_text(encoding="utf-8"))))
    for name in [f"{figure_id}.pgf", f"{figure_id}_svgsrc.pgf", f"{figure_id}_pdf.tex", f"{figure_id}_svg.tex",
                 f"{figure_id}_pdf.log", f"{figure_id}_svg.log", *used_imgs]:
        install_file(tmp / name, build / name)
    write_text_atomic(pkg / "caption.txt", caption.strip() + "\n")
    meta = {
        "figure_id": figure_id,
        "created_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "standard": STANDARD,
        "pubfig_version": __version__,
        "module_sha256": _sha256(Path(__file__)),
        "backend_chain": "matplotlib PGF backend -> one PGF source -> xelatex (pgfsys-xetex) + xdvipdfmx -> PDF; "
                         "xelatex (pgfsys-dvisvgm) + dvisvgm --font-format=woff2 -> SVG; PyMuPDF raster of PDF -> PNG/TIFF",
        "tools": _tool_versions(),
        "fonts": font_record(),
        "font_probes": fonts["probes"],
        "preamble": fonts["preamble"],
        "figsize_mm": [round(float(w_in) * 25.4, 2), round(float(h_in) * 25.4, 2)],
        "pdf_page_mm": [round(pw / 72 * 25.4, 2), round(ph / 72 * 25.4, 2)],
        "raster_px": list(px),
        "raster_dpi": raster_dpi,
        "text_objects": texts,
        "text_audit": audit_text(texts),
        "layout_check": layout,
        "files": {ext: {"path": str(pkg / f"{figure_id}.{ext}"), "sha256": _sha256(pkg / f"{figure_id}.{ext}")}
                  for ext in ("pdf", "svg", "png", "tiff")},
        "caption_sha256": _sha256(pkg / "caption.txt"),
        "commands": log_lines,
    }
    meta.update(extra_meta or {})
    write_text_atomic(build / f"{figure_id}_export_meta.json", json.dumps(meta, indent=1, ensure_ascii=False))
    if close:
        plt.close(fig)
    return meta


def export_tikz_package(tikz_body: str, out_dir, figure_id: str, caption: str, *, extra_preamble: str = "",
                        build_dir=None, raster_dpi: int = RASTER_DPI, border_pt: float = 1.0,
                        extra_meta: dict | None = None, text_inventory: list[dict] | None = None) -> dict:
    """Same four-format chain for a TikZ figure (schematics, or scenes built by tikzscene.py). `text_inventory`
    ({"text", "fontsize"} per node) is recorded and audited like Matplotlib text objects."""
    out_dir = Path(out_dir)
    pkg = out_dir / figure_id
    build = Path(build_dir) if build_dir else out_dir / "_build" / figure_id
    assert_not_protected(pkg)
    assert_not_protected(build)
    pkg.mkdir(parents=True, exist_ok=True)
    build.mkdir(parents=True, exist_ok=True)
    fonts = resolve_fonts()
    log_lines: list = []

    def doc(svg: bool) -> str:
        head = [rf"\documentclass[border={border_pt}pt]{{standalone}}"]
        if svg:
            head.append(r"\def\pgfsysdriver{pgfsys-dvisvgm.def}")
        head += [r"\usepackage{tikz}", fonts["preamble"], extra_preamble, r"\begin{document}", tikz_body,
                 r"\end{document}", ""]
        return "\n".join(head)

    tmp = _scratch(figure_id, "export_tikz")
    (tmp / f"{figure_id}_pdf.tex").write_text(doc(False), encoding="utf-8")
    _run([ENGINE, "-no-pdf", "-interaction=nonstopmode", "-halt-on-error", f"{figure_id}_pdf.tex"], tmp, log_lines)
    _run(["xdvipdfmx", "-q", "-o", f"{figure_id}.pdf", f"{figure_id}_pdf.xdv"], tmp, log_lines)
    (tmp / f"{figure_id}_svg.tex").write_text(doc(True), encoding="utf-8")
    _run([ENGINE, "-no-pdf", "-interaction=nonstopmode", "-halt-on-error", f"{figure_id}_svg.tex"], tmp, log_lines)
    _run(["dvisvgm", "--font-format=woff2", "--exact-bbox", "--bbox=papersize", "-o", f"{figure_id}.svg",
          f"{figure_id}_svg.xdv"], tmp, log_lines)
    pw, ph, px = _raster(tmp / f"{figure_id}.pdf", tmp / f"{figure_id}.png", tmp / f"{figure_id}.tiff", raster_dpi)
    for ext in ("pdf", "svg", "png", "tiff"):
        install_file(tmp / f"{figure_id}.{ext}", pkg / f"{figure_id}.{ext}")
    for name in (f"{figure_id}_pdf.tex", f"{figure_id}_svg.tex", f"{figure_id}_pdf.log", f"{figure_id}_svg.log"):
        install_file(tmp / name, build / name)
    write_text_atomic(pkg / "caption.txt", caption.strip() + "\n")
    meta = {"figure_id": figure_id, "created_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "standard": STANDARD, "pubfig_version": __version__,
            "backend_chain": "TikZ source -> xelatex (pgfsys-xetex) + xdvipdfmx -> PDF; xelatex (pgfsys-dvisvgm) + "
                             "dvisvgm --font-format=woff2 -> SVG; PyMuPDF raster of PDF -> PNG/TIFF",
            "tools": _tool_versions(), "fonts": font_record(), "preamble": fonts["preamble"],
            "tikz_extra_preamble": extra_preamble, "pdf_page_mm": [round(pw / 72 * 25.4, 2), round(ph / 72 * 25.4, 2)],
            "raster_px": list(px), "raster_dpi": raster_dpi,
            "files": {ext: {"path": str(pkg / f"{figure_id}.{ext}"), "sha256": _sha256(pkg / f"{figure_id}.{ext}")}
                      for ext in ("pdf", "svg", "png", "tiff")},
            "caption_sha256": _sha256(pkg / "caption.txt"), "commands": log_lines}
    if text_inventory is not None:
        meta["text_objects"] = text_inventory
        meta["text_audit"] = audit_text(text_inventory)
    meta.update(extra_meta or {})
    write_text_atomic(build / f"{figure_id}_export_meta.json", json.dumps(meta, indent=1, ensure_ascii=False))
    return meta


# ----------------------------------------------------------------------------- QA
def find_browser() -> str | None:
    cands = [os.environ.get("PUBFIG_CHROME"),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Chromium.app/Contents/MacOS/Chromium",
             shutil.which("google-chrome"), shutil.which("google-chrome-stable"),
             shutil.which("chromium"), shutil.which("chromium-browser")]
    for c in cands:
        if c and Path(c).exists():
            return c
    return None


def render_svg_chrome(svg_path, out_png, width_px: int, height_px: int) -> None:
    """Rasterise an SVG with headless Chrome at a fixed pixel size (fonts come from the SVG's embedded WOFF2)."""
    browser = find_browser()
    if browser is None:
        raise RuntimeError("no headless Chrome/Chromium found (set PUBFIG_CHROME)")
    svg_path = Path(svg_path).resolve()
    page = svg_path.with_suffix(".qa.html")
    page.write_text(f"<!doctype html><html><head><style>html,body{{margin:0;padding:0;background:#fff}}"
                    f"img{{display:block;width:{width_px}px;height:{height_px}px}}</style></head>"
                    f"<body><img src='{svg_path.name}'></body></html>", encoding="utf-8")
    flags = ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
             f"--window-size={width_px},{height_px}", "--default-background-color=FFFFFFFF",
             "--virtual-time-budget=4000", f"--screenshot={Path(out_png).resolve()}"]
    if platform.system() == "Linux" and hasattr(os, "geteuid") and os.geteuid() == 0:
        flags.insert(0, "--no-sandbox")
    last = None
    for _ in range(3):  # headless Chrome occasionally hangs; QA only
        try:
            subprocess.run([browser, *flags, page.as_uri()], capture_output=True, text=True, timeout=150, check=True)
            return
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
            last = e
    raise RuntimeError(f"headless Chrome failed 3 times: {last}")


def _pdf_fonts(doc) -> list[dict]:
    out = []
    for f in doc[0].get_fonts(full=True):
        xref, ext, ftype, basefont = f[0], f[1], f[2], f[3]
        out.append({"name": basefont, "type": ftype, "embedded": ext not in ("n/a", "")})
    return out


def qa_package(pkg_dir, figure_id: str | None = None, *, min_dpi: int = RASTER_DPI, compare_px: int = 1600,
               allowed_font_tokens: list[str] | None = None) -> dict:
    """Machine checks for one figure package. Visual review by eye is still required (visual_review_images)."""
    import numpy as np
    import pymupdf as fitz
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    pkg = Path(pkg_dir)
    fid = figure_id or pkg.name
    res = {"figure_id": fid, "package": str(pkg)}
    files = {e: pkg / f"{fid}.{e}" for e in ("pdf", "tiff", "png", "svg")}
    files["caption"] = pkg / "caption.txt"
    res["files_present"] = {k: v.exists() for k, v in files.items()}
    res["unexpected_files"] = sorted(p.name for p in pkg.iterdir() if p.name not in {f.name for f in files.values()})
    if not all(res["files_present"].values()):
        res["machine_pass"] = False
        return res
    doc = fitz.open(files["pdf"])
    res["pdf_pages"] = len(doc)
    pw, ph = doc[0].rect.width, doc[0].rect.height
    res["pdf_mm"] = [round(pw / 72 * 25.4, 2), round(ph / 72 * 25.4, 2)]
    res["pdf_images"] = len(doc[0].get_images())
    res["pdf_text_chars"] = len(doc[0].get_text("text").strip())
    sizes = [sp["size"] for b in doc[0].get_text("rawdict")["blocks"] for ln in b.get("lines", []) for sp in ln["spans"]
             if "".join(c["c"] for c in sp["chars"]).strip()]
    res["pdf_min_glyph_bp"] = round(min(sizes), 2) if sizes else None
    res["pdf_glyphs_ge_5pt"] = bool(sizes) and min(sizes) >= MIN_GLYPH_PT * 72 / 72.27 - 0.001
    fonts = _pdf_fonts(doc)
    res["pdf_fonts"] = [f["name"] for f in fonts]
    res["pdf_fonts_all_embedded"] = bool(fonts) and all(f["embedded"] for f in fonts)
    res["pdf_type3_fonts"] = [f["name"] for f in fonts if f["type"].lower() == "type3"]
    if allowed_font_tokens is None:
        fr = resolve_fonts()
        allowed_font_tokens = [fr["text"]["token"], fr["math"]["token"]] + ([fr["ring"]["token"]] if fr["ring"] else [])
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.split("+", 1)[-1].lower())  # noqa: E731
    res["pdf_fonts_only_latex_set"] = bool(fonts) and all(any(t in norm(f["name"]) for t in allowed_font_tokens) for f in fonts)
    z = compare_px / pw
    pdf_ras = doc[0].get_pixmap(matrix=fitz.Matrix(z, z), alpha=False, colorspace=fitz.csRGB)
    a_pdf = np.frombuffer(pdf_ras.samples, dtype=np.uint8).reshape(pdf_ras.height, pdf_ras.width, 3)
    doc.close()
    for k in ("png", "tiff"):
        im = Image.open(files[k])
        dpi = im.info.get("dpi", (0, 0))
        res[f"{k}_px"] = list(im.size)
        res[f"{k}_mode"] = im.mode
        res[f"{k}_dpi"] = [round(float(dpi[0]), 1), round(float(dpi[1]), 1)]
        res[f"{k}_compression"] = im.info.get("compression", "")
        exp_w, exp_h = pw / 72 * min_dpi, ph / 72 * min_dpi
        res[f"{k}_expected_px_at_min_dpi"] = [round(exp_w), round(exp_h)]
        res[f"{k}_dpi_effective"] = round(im.size[0] / (pw / 72), 1)
        res[f"{k}_size_ok"] = res[f"{k}_dpi_effective"] >= min_dpi - 0.5 and abs(im.size[1] / im.size[0] - ph / pw) < 0.002
    a_png = np.asarray(Image.open(files["png"]).convert("RGB"))
    a_tif = np.asarray(Image.open(files["tiff"]).convert("RGB"))
    res["png_tiff_identical_pixels"] = bool(a_png.shape == a_tif.shape and np.array_equal(a_png, a_tif))
    s = files["svg"].read_text(encoding="utf-8")
    m = (re.search(r"<svg[^>]*width='([\d.]+)pt'[^>]*height='([\d.]+)pt'", s)
         or re.search(r'<svg[^>]*width="([\d.]+)pt"[^>]*height="([\d.]+)pt"', s))
    res["svg_mm"] = [round(float(m.group(1)) / 72 * 25.4, 2), round(float(m.group(2)) / 72 * 25.4, 2)] if m else None
    res["svg_text_elements"] = len(re.findall(r"<text\b", s))
    res["svg_paths"] = len(re.findall(r"<path\b", s))
    res["svg_images"] = len(re.findall(r"<image\b", s))
    res["svg_external_refs"] = len(re.findall(r"(?:xlink:)?href=['\"](?!data:|#)", s))
    res["svg_embedded_fonts"] = len(re.findall(r"@font-face", s))
    svg_txt = _html.unescape(re.sub(r"<[^>]+>", "", "".join(re.findall(r"<text\b[^>]*>(.*?)</text>", s, flags=re.S))))
    odd = [c for c in svg_txt if 0xE000 <= ord(c) <= 0xF8FF or ord(c) >= 0xF0000 or 0x1F000 <= ord(c) <= 0x1FFFF
           or unicodedata.category(c) in ("Cn", "Co", "Cs")]
    res["svg_text_odd_codepoints"] = len(odd)
    res["sizes_agree_mm"] = bool(res["svg_mm"]) and all(abs(a - b) < 0.3 for a, b in zip(res["svg_mm"], res["pdf_mm"]))
    try:
        tmp = _scratch(fid, "qa")
        shutil.copyfile(files["svg"], tmp / "q.svg")
        hpx = int(round(compare_px * ph / pw))
        render_svg_chrome(tmp / "q.svg", tmp / "svg.png", compare_px, hpx)
        a_svg = np.asarray(Image.open(tmp / "svg.png").convert("RGB").resize((a_pdf.shape[1], a_pdf.shape[0])))
        A, B = a_pdf.astype(int), a_svg.astype(int)
        best = np.full(A.shape[:2], 999)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                best = np.minimum(best, np.abs(A - np.roll(np.roll(B, dy, axis=0), dx, axis=1)).max(axis=2))
        res["svg_vs_pdf_frac_px_gt64"] = round(float((best > 64).mean()), 5)
        res["ink_frac_pdf"] = round(float((a_pdf.min(axis=2) < 200).mean()), 4)
        res["ink_frac_svg"] = round(float((a_svg.min(axis=2) < 200).mean()), 4)
        res["svg_render_checked"] = True
    except RuntimeError as e:
        res["svg_render_checked"] = False
        res["svg_render_note"] = str(e)[:300]
    cap = files["caption"].read_bytes()
    try:
        txt = cap.decode("utf-8")
        res["caption_utf8"] = True
        res["caption_chars"] = len(txt.strip())
    except UnicodeDecodeError:
        res["caption_utf8"] = False
        res["caption_chars"] = 0
    res["raster_layers_match"] = res["svg_images"] == res["pdf_images"]
    core = (not res["unexpected_files"] and res["pdf_pages"] == 1 and res["raster_layers_match"]
            and res["pdf_fonts_all_embedded"] and res["pdf_fonts_only_latex_set"] and not res["pdf_type3_fonts"]
            and res["pdf_text_chars"] > 0 and res["png_size_ok"] and res["tiff_size_ok"]
            and res["png_mode"] == "RGB" and res["tiff_mode"] == "RGB"
            and res["tiff_compression"] in ("tiff_lzw", "tiff_adobe_deflate") and res["png_tiff_identical_pixels"]
            and res["svg_text_elements"] > 0 and res["svg_external_refs"] == 0 and res["sizes_agree_mm"]
            and res["pdf_glyphs_ge_5pt"] and res["svg_text_odd_codepoints"] == 0
            and res["caption_utf8"] and res["caption_chars"] > 40)
    svg_ok = res["svg_render_checked"] and res["svg_vs_pdf_frac_px_gt64"] < 0.01
    res["machine_pass"] = bool(core and svg_ok)
    res["machine_status"] = "pass" if res["machine_pass"] else ("pass_without_svg_render" if core and not res["svg_render_checked"] else "fail")
    return res


def visual_review_images(pkg_dir, out_dir, figure_id: str | None = None, tiles=(2, 2), screen_dpi: int = 200) -> list[str]:
    """Images for by-eye QA: final-size render, 600-dpi zoom tiles, and PNG vs SVG (Chrome) comparison sheet."""
    import numpy as np
    import pymupdf as fitz
    from PIL import Image, ImageDraw
    Image.MAX_IMAGE_PIXELS = None
    pkg = Path(pkg_dir)
    fid = figure_id or pkg.name
    out = Path(out_dir)
    assert_not_protected(out)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    doc = fitz.open(pkg / f"{fid}.pdf")
    z = screen_dpi / 72
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(z, z), alpha=False)
    final = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    doc.close()
    p1 = out / f"{fid}__final_size_{screen_dpi}dpi.png"
    save_image_atomic(final, p1)
    paths.append(str(p1))
    png = Image.open(pkg / f"{fid}.png").convert("RGB")
    W, H = png.size
    nx, ny = tiles
    for iy in range(ny):
        for ix in range(nx):
            tile = png.crop((ix * W // nx, iy * H // ny, (ix + 1) * W // nx, (iy + 1) * H // ny))
            if tile.size[0] > 2400:
                tile = tile.resize((2400, int(tile.size[1] * 2400 / tile.size[0])), Image.LANCZOS)
            p = out / f"{fid}__zoom600_r{iy}c{ix}.png"
            save_image_atomic(tile, p)
            paths.append(str(p))
    if find_browser():
        w = 1600
        h = int(round(w * H / W))
        tmp = _scratch(fid, "visual")
        shutil.copyfile(pkg / f"{fid}.svg", tmp / "x.svg")
        render_svg_chrome(tmp / "x.svg", tmp / "svg.png", w, h)
        svg_r = Image.open(tmp / "svg.png").convert("RGB").resize((w, h))
        pdf_r = png.resize((w, h), Image.LANCZOS)
        d = np.abs(np.asarray(svg_r).astype(int) - np.asarray(pdf_r).astype(int)).max(axis=2)
        heat = Image.fromarray((255 - np.clip(d * 3, 0, 255)).astype("uint8")).convert("RGB")
        sheet = Image.new("RGB", (w, 3 * h + 60), "white")
        sheet.paste(pdf_r, (0, 20))
        sheet.paste(svg_r, (0, h + 40))
        sheet.paste(heat, (0, 2 * h + 60))
        dr = ImageDraw.Draw(sheet)
        dr.text((4, 2), "PNG (raster of PDF)", fill=(200, 0, 0))
        dr.text((4, h + 22), "SVG rendered by headless Chrome", fill=(200, 0, 0))
        dr.text((4, 2 * h + 42), "abs difference x3 (dark = differs)", fill=(200, 0, 0))
        p3 = out / f"{fid}__png_vs_svg.png"
        save_image_atomic(sheet, p3)
        paths.append(str(p3))
    return paths


# ----------------------------------------------------------------------------- protection snapshots
def snapshot_tree(root) -> dict:
    """{relative path: sha256} for every file under root (read-only; use before/after work near a template)."""
    root = Path(root)
    return {str(p.relative_to(root)): _sha256(p) for p in sorted(root.rglob("*")) if p.is_file()}


def compare_snapshots(before: dict, after: dict) -> dict:
    return {"added": sorted(set(after) - set(before)), "removed": sorted(set(before) - set(after)),
            "changed": sorted(k for k in set(before) & set(after) if before[k] != after[k]),
            "unchanged": not (set(after) ^ set(before)) and all(before[k] == after[k] for k in before)}
