"""Offline decision and quality checks for the RADA prototype."""
from __future__ import annotations
import re
from datetime import date, datetime


def detect_details(prompt: str) -> tuple[str, str]:
    text = prompt.lower()
    if re.search(r'\b(cross[ -]?functional|multiple departments|several departments|different departments|across departments|two departments|three departments)\b', text):
        dept = 'More than 1 department'
    elif re.search(r'\b(one department|single department|within (?:one|a single) department|one team only)\b', text):
        dept = 'Single department'
    else:
        dept = 'Select an answer'
    match = re.search(r'\b(\d+(?:\.\d+)?|one|two|three|four|five|six|eight|twelve)\s*[- ]?\s*(days?|weeks?|months?)\b', text)
    duration = 'Select an answer'
    if match:
        n = {'one':1, 'two':2, 'three':3, 'four':4, 'five':5, 'six':6, 'eight':8, 'twelve':12}.get(match[1])
        n = n if n is not None else float(match[1])
        weeks = n / 7 if match[2].startswith('day') else n * 4.345 if match[2].startswith('month') else n
        duration = 'Less than 4 weeks' if weeks < 4 else 'More than 4 weeks' if weeks > 4 else 'Exactly 4 weeks'
    return dept, duration


def decide(prompt: str, departments: str, duration: str) -> tuple[str, str]:
    if departments not in ('Single department', 'More than 1 department') or duration not in ('Less than 4 weeks', 'More than 4 weeks', 'Exactly 4 weeks'):
        raise ValueError('Select a department quantity and duration.')
    if duration == 'Exactly 4 weeks':
        return 'A3 Chart', 'The source decision tree does not specify exactly four weeks. A3 is a provisional choice at this boundary; confirm it with a project lead.'
    if duration == 'More than 4 weeks':
        return 'A3 Chart', 'The project is expected to last more than four weeks. This prototype selects A3 for longer projects.'
    if departments == 'Single department':
        return '4 Corner Chart', 'The project involves one department and is expected to take less than four weeks.'
    text = prompt.lower()
    if re.search(r'\b(clear and limited|well[- ]defined scope|clearly defined scope|limited scope|fixed scope)\b', text):
        return '4 Corner Chart', 'The project involves multiple departments, takes less than four weeks, and its described scope is clear and limited.'
    if re.search(r'\b(open[- ]ended|unclear scope|changing scope|flexible scope|undefined scope)\b', text):
        return 'A3 Chart', 'The project involves multiple departments, takes less than four weeks, and its described scope is not clear and limited.'
    return 'A3 Chart', 'The project involves multiple departments and takes less than four weeks. Its scope is not clearly described, so A3 is provisional. Describe a clear and limited scope in the prompt if appropriate.'


def text_value(value) -> str:
    if value is None:
        return ''
    try:
        if value != value:
            return ''
    except Exception:
        pass
    if isinstance(value, datetime): return value.date().isoformat()
    if isinstance(value, date): return value.isoformat()
    return str(value).strip()


def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)?|\d+(?:\.\d+)?%?", text.lower())


def has_detail(text):
    return sum(len(w)>2 for w in words(text)) >= 3


def has_target(text):
    text = re.sub(r'\b(?:19|20)\d{2}\b|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b', '', text)
    return bool(re.search(r'(?:\b\d+(?:\.\d+)?\s*(?:%|percent|percentage|patients?|appointments?|cases?|calls?|minutes?|hours?|days?|dollars?|visits?|reports?|scans?|exams?|per\s+\w+)|\$\s*\d+|\b(?:from|to|at least|at most|no more than|fewer than|more than|target(?: of)?|by)\s+\d+(?:\.\d+)?\b)', text, re.I))


def has_time(text):
    return bool(re.search(r'\b(?:by|before|within|until|deadline|due|end of)\s+\S+|\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\b|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b|\b\d+\s*(?:days?|weeks?|months?|quarters?)\b', text, re.I))


def valid_date(value):
    if value is None: return None
    if isinstance(value, datetime): return value.date()
    if isinstance(value, date): return value
    try: return date.fromisoformat(str(value).strip()[:10])
    except (ValueError, TypeError): return None


def review(chart: dict, plan: list[dict]) -> tuple[int, list[tuple[str, str]]]:
    used = [r for r in plan if any(text_value(r.get(k)) for k in ('Task','Start Date','Due Date','Who','Status R/Y/G'))]
    corners = ('Corner 1 — Problem / Goals & Objectives', 'Corner 2 — Critical Issues / Deliverables', 'Corner 3 — Plan', 'Corner 4 — Accomplishments / Next Steps')
    one,two,three,four=corners
    p,g,i,d,a,n = (text_value(chart.get(k)) for k in ('problem','goals','issues','deliverables','accomplishments','next_steps'))
    checks=[]; findings=[]
    def add(corner, ok, message):
        checks.append(bool(ok))
        if not ok: findings.append((corner,message))
    add(one,has_detail(p),'Describe the current problem and its impact in more detail.')
    add(one,has_detail(g),'State the intended improvement and what it applies to.')
    add(one,has_target(g),'Add a quantifiable target and unit where measurement is appropriate.')
    add(one,has_time(g),'Add a deadline or timeframe for the objective.')
    add(two,has_detail(i) or bool(re.search(r'\b(?:none|no issues?|no known)\b', i, re.I)),'Describe the main risks, constraints, or dependencies, or state that none are known.')
    add(two,has_detail(d),'Specify the tangible output or deliverable.')
    add(three,any(has_detail(text_value(r.get('Task'))) for r in used),'Add at least one specific task to the Plan.')
    add(three,bool(used) and all(not text_value(r.get('Task')) or all(text_value(r.get(k)) for k in ('Start Date','Due Date','Who','Status R/Y/G')) for r in used),'For each task, provide a start date, due date, owner, and R/Y/G status.')
    add(three,all(not (valid_date(r.get('Start Date')) and valid_date(r.get('Due Date'))) or valid_date(r.get('Start Date')) <= valid_date(r.get('Due Date')) for r in used),'Correct any task whose due date is earlier than its start date.')
    add(three,all(text_value(r.get('Task')) or not any(text_value(r.get(k)) for k in ('Start Date','Due Date','Who','Status R/Y/G')) for r in used),'Add a task description to each populated Plan row.')
    add(four,has_detail(a) or bool(re.search(r'\b(?:not started|none|no accomplishments|not yet)\b', a, re.I)),'Describe completed work, or state that work has not started.')
    add(four,has_detail(n),'Describe the next action, responsible person, and timing.')
    vague = re.compile(r'\b(?:asap|soon|quickly|eventually|various|somehow|maybe|tbd|tba|etc\.?|better|appropriate)\b', re.I)
    for corner, content in ((one,p+' '+g),(two,i+' '+d),(three,' '.join(text_value(r.get('Task'))+' '+text_value(r.get('Who')) for r in used)),(four,a+' '+n)):
        if vague.search(content): findings.append((corner,'Replace vague terms with specific details, measures, owners, or dates where possible.'))
    if i and d and re.sub(r'\W','',i.lower()) == re.sub(r'\W','',d.lower()): findings.append((two,'The issues and deliverables appear identical; clarify their distinct roles.'))
    return round(100*sum(checks)/len(checks)), findings
