"""Responsive HTML dashboard built from the current Streamlit session only."""
from html import escape


STYLE = """
<style>
.cm {color:#f5f6ff;font:16px/1.5 system-ui,sans-serif;container-type:inline-size}
.cm * {box-sizing:border-box}
.cm .hero2 {position:relative;overflow:hidden;background:radial-gradient(ellipse at 90% 0%,#176776,transparent 48%),linear-gradient(115deg,#241a54,#48369d 60%,#172141);color:#fff;border-radius:22px;
 display:flex;align-items:center;justify-content:space-between;padding:32px 4%;gap:18px}
.cm .label {font-size:12px;font-weight:750;letter-spacing:.1em;text-transform:uppercase}
.cm .hero2 .label {color:#81edd4}
.cm .title {font-size:clamp(28px,4.7cqw,49px);line-height:1.1;letter-spacing:-.05em;
 font-weight:780;margin:14px 0}
.cm .intro {color:#dde6ff;max-width:43ch}
.cm .art {width:34%;flex-shrink:0}
.cm .art svg {width:100%;height:auto;display:block}
.cm .stats,.cm .panels {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:18px 0}
.cm .tile,.cm .panel {padding:20px;border:1px solid #333959;background:#171b31;border-radius:17px}
.cm .tile {position:relative;overflow:hidden;background:linear-gradient(125deg,#191e36,#14172c)}
.cm .tile:after {content:"";position:absolute;right:-22px;bottom:-26px;width:63px;height:63px;border-radius:50%;border:12px solid var(--tone);opacity:.16}
.cm .tile strong {color:var(--tone)}
.cm .tile strong {display:block;font-size:32px;letter-spacing:-.04em;line-height:1.1;margin-top:10px}
.cm .muted {font-size:14px;color:#b9c2dd}
.cm .panels {grid-template-columns:1.25fr 1fr}
.cm .panel {min-width:0}
.cm .heading {font-weight:740;font-size:19px;letter-spacing:-.025em;margin-bottom:12px}
.cm .row {display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 0;
 border-top:1px solid #323858;font-size:15px}
.cm .row span {overflow-wrap:anywhere;min-width:0}
.cm .badge {background:#133d40;color:#7bf3ce;border-radius:20px;padding:4px 10px;font-size:13px;white-space:nowrap}
.cm .warn {background:#463122;color:#ffca86}
.cm .percent {font-size:36px;font-weight:750;color:#75eed7;letter-spacing:-.04em}
@media(prefers-reduced-motion:no-preference){
 .cm .tile {transition:transform .2s,border-color .2s}
 .cm .tile:hover {transform:translateY(-3px);border-color:var(--tone)}
 .cm .fill {transform-origin:left;animation:cmGrow .65s ease-out}
 @keyframes cmGrow {from{transform:scaleX(0)}to{transform:scaleX(1)}}
}
.cm .track {height:12px;border-radius:10px;background:#303858;overflow:hidden;margin:16px 0}
.cm .fill {background:linear-gradient(90deg,#9a80ff,#59efcf);height:100%;border-radius:10px}
.cm .empty {background:#232846;border-radius:12px;padding:16px;color:#ccd2ed;font-size:15px}
@container (max-width:760px){.cm .stats{grid-template-columns:repeat(2,1fr)}.cm .panels{grid-template-columns:1fr}}
@container (max-width:540px){.cm .hero2{padding:22px;display:block}.cm .art{width:65%;margin:14px auto 0}
.cm .tile{padding:14px}.cm .stats{gap:10px}.cm .row{align-items:start;flex-wrap:wrap}}
</style>
"""

ART = """
<div class="art" aria-hidden="true">
<svg viewBox="0 0 320 202" xmlns="http://www.w3.org/2000/svg">
 <circle cx="161" cy="99" r="96" fill="#344580"/>
 <circle cx="272" cy="42" r="23" fill="#ffbe77"/>
 <path d="M20 48h24M32 36v24M280 151h24M292 139v24" stroke="#81edd4" stroke-width="5"/>
 <rect x="47" y="30" width="213" height="144" rx="15" fill="#101a39" stroke="#a7acff" stroke-width="3"/>
 <path d="M47 60H260" stroke="#a7acff" stroke-width="2"/>
 <circle cx="66" cy="45" r="4" fill="#ff9982"/><circle cx="80" cy="45" r="4" fill="#ffcb66"/>
 <circle cx="94" cy="45" r="4" fill="#81edd4"/>
 <path d="M69 83h36M118 83h62M83 105h48M144 105h64M83 127h76M68 149h38" stroke="#a1abff" stroke-width="8" stroke-linecap="round"/>
 <path d="M69 83h36M144 105h64M68 149h38" stroke="#81edd4" stroke-width="8" stroke-linecap="round"/>
 <rect x="181" y="116" width="96" height="66" rx="15" fill="#81edd4"/>
 <path d="M212 139l-11 10 11 10M245 139l11 10-11 10M234 132l-11 34" stroke="radial-gradient(ellipse at 90% 0%,#176776,transparent 48%),linear-gradient(115deg,#241a54,#48369d 60%,#172141)" stroke-width="6" stroke-linecap="round" fill="none"/>
</svg></div>
"""


def dashboard_html(files, engine, messages):
    count = len(messages)
    answered = sum(not result.refused for _, result in messages)
    cited = sum(any(hit.get("cited") for hit in result.sources) for _, result in messages)
    metrics = [
        ("Documents", len(files), "#ad95ff"),
        ("Indexed passages", len(engine.chunks) if engine else 0, "#60efd0"),
        ("Questions", count, "#ffc479"),
        ("Answered", answered, "#78bcff"),
    ]
    cards = "".join(
        f'<div class="tile" style="--tone:{color}"><div class="muted">{name}</div>'
        f'<strong>{value}</strong></div>' for name, value, color in metrics
    )
    rows = []
    for question, result in reversed(messages[-4:]):
        preview = question[:110] + ("…" if len(question) > 110 else "")
        status = "Refused" if result.refused else "Answered"
        tone = "warn" if result.refused else ""
        rows.append(f'<div class="row"><span>{escape(preview)}</span>'
                    f'<b class="badge {tone}">{status}</b></div>')
    recent = "".join(rows) or (
        '<div class="empty">Start with a sample question in Chat. Your four most recent '
        'questions will appear here.</div>'
    )
    ratio = round(100 * cited / count) if count else 0
    summary = f"{cited} of {count} responses include citations" if count else "No responses yet"
    hint = ("Ask a Python question, inspect the sources or walk through a snippet."
            if engine else "Open Documents to load your notes or restore the sample collection.")
    return f"""{STYLE}
    <section class="cm" aria-label="Python learning dashboard">
      <div class="hero2"><div>
        <div class="label">CodeMentor AI / Study workspace</div>
        <div class="title" role="heading" aria-level="1">Your Python lab</div>
        <div class="intro">{hint}</div></div>{ART}
      </div>
      <div class="stats">{cards}</div>
      <div class="panels">
        <div class="panel"><div class="heading">Recent questions</div>{recent}</div>
        <div class="panel"><div class="heading">Source coverage</div>
          <div class="percent">{ratio}%</div><div>{summary}</div>
          <div class="track"><div class="fill" style="width:{ratio}%"></div></div>
          <div class="muted">Citations link answers to your notes. Check the passages in Chat to verify each answer.</div>
        </div>
      </div>
    </section>"""
