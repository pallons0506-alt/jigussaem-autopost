import pathlib, sys
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(sys.argv[1])

FONT = "'Noto Sans CJK KR', 'Noto Sans KR', sans-serif"
INK, SOFT, BLUE, DBLUE = "#111111", "#3B4556", "#2F6BFF", "#1E4FD1"
SKY, WHITE, TINT, NOTE, PEACH, CORAL, KAKAO = "#DCEEFF", "#FFFFFF", "#EEF4FF", "#FFF6D6", "#FFEBDF", "#FF7A59", "#FEE500"

LOGO = ('<svg width="40" height="40" viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill="#2F6BFF"/>'
        '<path d="M8 16c5 2 7-3 12-1s5 6 10 4M10 27c4-2 8 1 12-1s6-3 9-2" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/></svg>')
XBOX = ('<svg width="44" height="44" viewBox="0 0 44 44" style="flex:0 0 44px;margin-top:4px"><rect x="3" y="3" width="38" height="38" rx="8" fill="none" stroke="#111" stroke-width="4"/>'
        '<path d="M13 13l18 18M31 13L13 31" stroke="#E5484D" stroke-width="5" stroke-linecap="round"/></svg>')
CHECK = ('<svg width="44" height="44" viewBox="0 0 44 44" style="flex:0 0 44px;margin-top:4px"><rect x="3" y="3" width="38" height="38" rx="8" fill="#2F6BFF"/>'
         '<path d="M12 23l7 7 13-15" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def page(bg, inner, n, total, foot_color=SOFT, cover=False):
    right = "밀어서 보기 →" if cover else f"{n} / {total}"
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
*{{word-break:keep-all;box-sizing:border-box}} body{{margin:0}}
</style></head><body>
<div style="width:1080px;height:1350px;padding:88px 88px 64px;background:{bg};font-family:{FONT};color:{INK};display:flex;flex-direction:column;position:relative;overflow:hidden">
{inner}
<div style="display:flex;justify-content:space-between;align-items:center;margin-top:auto;padding-top:32px;font-size:26px;font-weight:700;color:{foot_color}">
<span>@학점은행제 지구쌤</span><span>{right}</span></div>
</div></body></html>"""


def eyebrow(t, color=BLUE):
    return f'<span style="font-size:30px;font-weight:700;color:{color}">{t}</span>'


def h1(t, size=76, mt=24):
    return f'<h1 style="margin:{mt}px 0 0;font-size:{size}px;line-height:1.25;font-weight:900;letter-spacing:-0.03em">{t}</h1>'


def note(t, mt="auto"):
    return f'<div style="margin-top:{mt};background:{NOTE};border-radius:24px;padding:30px 36px;font-size:31px;line-height:1.55;font-weight:500">{t}</div>'


def bignum_rows(rows, top_mt=48):
    out = [f'<div style="margin-top:{top_mt}px;border-top:6px solid {BLUE};display:flex;flex-direction:column">']
    for i, (num, title, desc, color) in enumerate(rows):
        border = "" if i == len(rows) - 1 else "border-bottom:2px solid #E3E8F0;"
        out.append(f'''<div style="display:flex;align-items:center;gap:32px;padding:30px 0;{border}">
<div style="flex:0 0 220px;font-size:96px;font-weight:900;color:{color};line-height:1">{num}</div>
<div style="display:flex;flex-direction:column;gap:8px"><span style="font-size:40px;font-weight:900">{title}</span>
<span style="font-size:29px;font-weight:500;color:{SOFT};line-height:1.45">{desc}</span></div></div>''')
    out.append("</div>")
    return "".join(out)


def checklist(items, icon=XBOX, rotate=True):
    rot = "transform:rotate(-1.2deg);" if rotate else ""
    out = [f'<div style="margin-top:48px;background:#fff;border:4px solid #111;border-radius:28px;padding:12px 40px;display:flex;flex-direction:column;{rot}">']
    for i, (t, d) in enumerate(items):
        border = "" if i == len(items) - 1 else "border-bottom:2px dashed #D9CFC8;"
        out.append(f'''<div style="display:flex;gap:24px;padding:26px 0;{border}">{icon}
<div style="display:flex;flex-direction:column;gap:6px"><span style="font-size:36px;font-weight:900">{t}</span>
<span style="font-size:29px;font-weight:500;color:{SOFT};line-height:1.45">{d}</span></div></div>''')
    out.append("</div>")
    return "".join(out)


def steps(items, dark_last=True):
    out = ['<div style="margin-top:52px;display:flex;flex-direction:column;gap:20px">']
    for i, (t, d) in enumerate(items):
        last = dark_last and i == len(items) - 1
        bg, fg, num, sub = (INK, WHITE, "#FFC93C", "#D6DCE5") if last else (WHITE, INK, BLUE, SOFT)
        out.append(f'''<div style="background:{bg};color:{fg};border-radius:24px;padding:28px 36px;display:flex;align-items:center;gap:28px">
<span style="flex:0 0 auto;font-size:44px;font-weight:900;color:{num}">{i+1:02d}</span>
<div style="display:flex;flex-direction:column;gap:4px"><span style="font-size:36px;font-weight:900">{t}</span>
<span style="font-size:28px;font-weight:500;color:{sub};line-height:1.4">{d}</span></div></div>''')
    out.append("</div>")
    return "".join(out)


def cta(headline, q, a, total):
    inner = f"""{eyebrow("궁금한 건 바로 물어보세요", "#3A3300")}
{h1(headline, 80)}
<p style="margin:24px 0 0;font-size:34px;line-height:1.5;font-weight:500">학력이랑 목표만 알려주시면<br>지구쌤이 루트 짜드릴게요.</p>
<div style="margin-top:48px;background:#BACEE0;border-radius:32px;padding:40px 36px;display:flex;flex-direction:column;gap:22px">
<div style="align-self:flex-end;max-width:680px;background:{KAKAO};border-radius:24px 24px 6px 24px;padding:22px 28px;font-size:31px;line-height:1.45;font-weight:500">{q}</div>
<div style="display:flex;gap:16px;align-items:flex-start">
<svg width="64" height="64" viewBox="0 0 64 64" style="flex:0 0 64px"><circle cx="32" cy="32" r="30" fill="#2F6BFF"/><path d="M12 26c8 3 11-4 19-2s8 9 16 6M15 42c6-3 12 1 18-1s10-4 15-3" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/></svg>
<div style="display:flex;flex-direction:column;gap:8px"><span style="font-size:26px;font-weight:700;color:#33475B">지구쌤</span>
<div style="max-width:680px;background:#fff;border-radius:6px 24px 24px 24px;padding:22px 28px;font-size:31px;line-height:1.45;font-weight:500">{a}</div></div></div></div>
<div style="margin-top:auto;background:{INK};color:#fff;border-radius:24px;padding:30px 36px;display:flex;flex-direction:column;gap:8px">
<span style="font-size:38px;font-weight:900">프로필 링크 누르고 바로 상담</span>
<span style="font-size:28px;font-weight:500;color:#D6DCE5">DM으로 ‘루트’라고 보내도 돼요 · 저장해두고 꺼내보세요</span></div>"""
    return page(KAKAO, inner, total, total, "#3A3300")


def cover(tag, title, sub, art, bg=SKY):
    inner = f"""<div style="display:flex;align-items:center;gap:12px">{LOGO}<span style="font-size:30px;font-weight:700;color:{DBLUE}">{tag}</span></div>
{h1(title, 88, 36)}
<p style="margin:28px 0 0;font-size:36px;line-height:1.45;font-weight:500;color:{SOFT}">{sub}</p>
<div style="position:relative;flex:1;margin-top:24px">{art}</div>"""
    return page(bg, inner, 1, 7, cover=True)


def sticker(text, left, top):
    return f'<div style="position:absolute;left:{left}px;top:{top}px;background:#fff;border:3px solid #111;border-radius:18px;padding:14px 22px;font-size:30px;font-weight:700">{text}</div>'


# ---------------- 12/17 사회복지사 2급 (대졸) ----------------
sw_art = f"""<svg viewBox="0 0 904 520" width="904" height="520" style="position:absolute;right:0;bottom:0">
<g stroke="#fff" stroke-width="10" stroke-linejoin="round">
<rect x="430" y="120" width="440" height="390" rx="32" fill="#FF7A59"/>
<rect x="470" y="60" width="360" height="90" rx="24" fill="#FFC93C"/></g>
<g fill="#fff"><rect x="490" y="200" width="320" height="22" rx="11"/><rect x="490" y="250" width="260" height="22" rx="11"/>
<rect x="490" y="300" width="300" height="22" rx="11"/><rect x="490" y="350" width="220" height="22" rx="11"/></g>
<circle cx="790" cy="430" r="58" fill="#2F6BFF" stroke="#fff" stroke-width="8"/>
<path d="M762 430l20 20 34-38" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</svg>{sticker("시험 없음", 0, 70)}{sticker("17과목 + 실습", 40, 190)}{sticker("온라인 수강 OK", 0, 310)}"""

sw = [
    cover("사회복지사 2급 · 대졸자편", "4년제 나왔으면<br>사회복지사 2급,<br>시험 없이 따요", "학점은행제로 17과목 + 실습만 채우면 끝", sw_art),
    page(WHITE, f"""{eyebrow("먼저, 조건부터 볼게요")}
{h1("대졸자는 학위가 있으니<br>과목이랑 실습만 채우면 돼요")}
{bignum_rows([("17", "사회복지 과목", "필수 10과목 + 선택 7과목 (과목당 3학점)", BLUE),
              ("51", "학점", "필수 30학점 + 선택 21학점 이상", BLUE),
              ("160", "현장실습 시간", "보건복지부가 선정한 기관에서 실습", "#C2410C")])}
{note("<b style='font-weight:900'>포인트!</b> 국가시험이 없어요.<br>요건을 채우면 협회에 자격증을 신청해요.")}""", 2, 7),
    page(WHITE, f"""{eyebrow("그럼 얼마나 걸릴까?")}
{h1("빨라도 최소 3학기예요")}
<div style="margin-top:52px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px">
<div style="background:{TINT};border-radius:24px;padding:32px 28px"><div style="font-size:30px;font-weight:700;color:{SOFT}">1학기</div><div style="font-size:72px;font-weight:900;color:{BLUE}">8과목</div><div style="font-size:27px;color:{SOFT};margin-top:8px">24학점</div></div>
<div style="background:{TINT};border-radius:24px;padding:32px 28px"><div style="font-size:30px;font-weight:700;color:{SOFT}">2학기</div><div style="font-size:72px;font-weight:900;color:{BLUE}">8과목</div><div style="font-size:27px;color:{SOFT};margin-top:8px">24학점</div></div>
<div style="background:{INK};color:#fff;border-radius:24px;padding:32px 28px"><div style="font-size:30px;font-weight:700;color:#D6DCE5">3학기</div><div style="font-size:72px;font-weight:900;color:#FFC93C">1과목</div><div style="font-size:27px;color:#D6DCE5;margin-top:8px">+ 현장실습</div></div></div>
<p style="margin:40px 0 0;font-size:34px;line-height:1.6;font-weight:500">한 학기에 인정되는 학점이 <b style="font-weight:900">최대 24학점</b>이라<br>17과목(51학점)은 한 번에 못 들어요.</p>
{note("<b style='font-weight:900'>꿀팁!</b> 1년에 인정되는 학점도 최대 42학점이에요.<br>시작 학기를 잘 잡아야 기간이 안 늘어나요.")}""", 3, 7),
    page(WHITE, f"""{eyebrow("제일 많이 막히는 곳")}
{h1("현장실습은<br>이렇게 진행돼요")}
{steps([("실습기관 찾기", "보건복지부가 선정한 사회복지기관이어야 해요"),
        ("기관 실습 160시간", "평일·주말 일정은 기관마다 달라요"),
        ("실습세미나 15회", "온라인 교육원은 그중 3회 이상 대면이에요"),
        ("실습 과목 학점 인정", "이론 16과목 + 실습 1과목 = 17과목 완성")])}""", 4, 7),
    page(PEACH, f"""<span style="align-self:flex-start;background:{CORAL};border-radius:999px;padding:8px 22px;font-size:28px;font-weight:900">주의</span>
{h1("혼자 하다가<br>꼭 여기서 꼬여요", 76, 28)}
{checklist([("과목명만 보고 수강하기", "교육원 과목이 협회 인정 과목인지 확인해야 해요"),
            ("실습기관을 늦게 알아보기", "인기 기관은 일찍 마감돼요. 이론 들을 때 미리!"),
            ("한 학기에 몰아서 듣기", "학기당 24학점 넘는 건 인정이 안 돼요"),
            ("대면 세미나 일정 놓치기", "온라인이어도 대면 3회는 꼭 참석해야 해요")])}""", 5, 7, "#5B4A40"),
    page(SKY, f"""{eyebrow("그래서 지구쌤은요", DBLUE)}
{h1("과목부터 실습까지<br>순서대로 짜드려요")}
{steps([("지금 상황 진단", "최종학력 · 전공 · 이미 들은 과목 확인"),
        ("학기별 17과목 배치", "필수·선택 과목을 학기 한도에 맞게"),
        ("실습 일정 미리 잡기", "실습기관 찾는 시기와 세미나 일정까지"),
        ("자격증 신청까지", "협회 신청 마지막 단계까지 같이 마무리")])}""", 6, 7, SOFT),
    cta("나는 몇 학기면<br>딸 수 있을까?", "4년제 경영학과 나왔는데 사회복지사 2급 가능해요?", "그럼요! 전공 상관없이 17과목이랑 실습만 채우면 돼요. 시작 학기부터 같이 잡아볼까요?", 7),
]

# ---------------- 12/18 기사 응시자격 (4년제 비전공) ----------------
gi_art = f"""<svg viewBox="0 0 904 520" width="904" height="520" style="position:absolute;right:0;bottom:0">
<g stroke="#fff" stroke-width="10" stroke-linejoin="round">
<rect x="380" y="160" width="500" height="340" rx="32" fill="#2F6BFF"/>
<circle cx="630" cy="300" r="90" fill="#FFC93C"/></g>
<path d="M630 240v60l40 30" stroke="#111" stroke-width="14" fill="none" stroke-linecap="round"/>
<rect x="430" y="420" width="400" height="26" rx="13" fill="#fff"/>
<g transform="translate(700 40)"><circle cx="70" cy="70" r="64" fill="#1FB57A" stroke="#fff" stroke-width="8"/>
<text x="70" y="86" font-family="Noto Sans CJK KR" font-weight="900" font-size="44" fill="#fff" text-anchor="middle">48</text></g>
</svg>{sticker("비전공 OK", 0, 60)}{sticker("경력 없어도 OK", 30, 180)}{sticker("온라인 수강", 0, 300)}"""

gi = [
    cover("기사 응시자격 · 4년제 비전공편", "전공 안 맞아서<br>기사 시험 못 본다고요?<br>48학점이면 돼요", "4년제 졸업자라면 106학점을 다 채울 필요 없어요", gi_art),
    page(WHITE, f"""{eyebrow("왜 막힐까요?")}
{h1("기사 시험은<br>관련 학과 졸업이 기준이에요")}
{bignum_rows([("106", "처음부터 학점으로", "관련 전공 106학점 이상 인정받기", "#9AA3B2"),
              ("48", "4년제 졸업자라면", "학점은행제 타전공 학사로<br>관련 학과 졸업자가 되기", BLUE)])}
{note("<b style='font-weight:900'>포인트!</b> 이미 학사학위가 있으면<br>새 전공 학위는 전공 48학점이면 받을 수 있어요.")}""", 2, 7),
    page(WHITE, f"""{eyebrow("한눈에 비교")}
{h1("106학점 vs 48학점,<br>차이가 커요")}
<div style="margin-top:52px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px">
<div style="background:#F1F3F7;border-radius:28px;padding:36px"><div style="font-size:30px;font-weight:700;color:{SOFT}">학점만 쌓는 길</div>
<div style="font-size:110px;font-weight:900;color:#8A94A6;line-height:1.1">106</div><div style="font-size:30px;font-weight:700;color:{SOFT};margin-top:8px">학점 필요</div>
<div style="font-size:28px;color:{SOFT};line-height:1.5;margin-top:20px">수업만으로는<br>2년 넘게 걸릴 수 있어요</div></div>
<div style="background:{BLUE};color:#fff;border-radius:28px;padding:36px"><div style="font-size:30px;font-weight:700;color:#DCE6FF">타전공 학사 길</div>
<div style="font-size:110px;font-weight:900;color:#fff;line-height:1.1">48</div><div style="font-size:30px;font-weight:700;color:#DCE6FF;margin-top:8px">전공 학점</div>
<div style="font-size:28px;color:#DCE6FF;line-height:1.5;margin-top:20px">학기 한도 안에서<br>훨씬 빨리 끝나요</div></div></div>
{note("<b style='font-weight:900'>참고!</b> 수업 학점은 학기당 24학점, 1년 42학점까지 인정돼요.<br>그래서 학점 수가 적을수록 기간이 확 줄어요.")}""", 3, 7),
    page(WHITE, f"""{eyebrow("타전공 학사, 이건 꼭 알아두세요")}
{h1("48학점을<br>채우는 규칙")}
{checklist([("전공필수 과목 포함", "희망 전공의 표준교육과정 필수 과목을 들어야 해요"),
            ("수업 학점 18학점 이상", "평가인정 과목이나 시간제 등록으로 18학점 이상"),
            ("예전 학위 학점은 제외", "첫 학위 이후 새로 딴 학점만 인정돼요"),
            ("자격증 학점은 1개만", "타전공은 자격증 학점을 하나만 인정해요")], CHECK, False)}""", 4, 7),
    page(PEACH, f"""<span style="align-self:flex-start;background:{CORAL};border-radius:999px;padding:8px 22px;font-size:28px;font-weight:900">주의</span>
{h1("혼자 하다가<br>꼭 여기서 꼬여요", 76, 28)}
{checklist([("전공 이름만 보고 고르기", "응시할 종목과 관련 학과로 인정되는지 먼저 확인"),
            ("아무 과목이나 48학점", "전공필수가 빠지면 학위가 안 나와요"),
            ("학위 신청 시기 놓치기", "학위는 2월·8월, 놓치면 시험도 반년 밀려요"),
            ("시험 일정 따로 보기", "학위 받는 시기와 원서 접수 시기를 같이 맞춰야 해요")])}""", 5, 7, "#5B4A40"),
    page(SKY, f"""{eyebrow("그래서 지구쌤은요", DBLUE)}
{h1("응시할 기사부터<br>거꾸로 짜드려요")}
{steps([("목표 기사 종목 확인", "전기·소방·정보처리 등 관련 학과 기준 확인"),
        ("인정되는 전공 고르기", "그 종목에 맞는 학점은행제 전공 선택"),
        ("48학점 학기 배치", "전공필수 포함, 학기 한도에 맞게"),
        ("학위 → 시험 접수까지", "학위 수여와 원서 접수 일정까지 맞춰요")])}""", 6, 7, SOFT),
    cta("내 전공으로<br>어떤 기사 볼 수 있지?", "4년제 영문과 나왔는데 전기기사 볼 수 있어요?", "가능해요! 관련 전공으로 타전공 학사 48학점을 채우면 돼요. 지금 학력부터 같이 볼까요?", 7),
]

# ---------------- 12/19 편입 ----------------
tr_art = f"""<svg viewBox="0 0 904 520" width="904" height="520" style="position:absolute;right:0;bottom:0">
<g stroke="#fff" stroke-width="10" stroke-linejoin="round">
<rect x="380" y="300" width="230" height="200" rx="26" fill="#1FB57A"/>
<rect x="640" y="140" width="240" height="360" rx="26" fill="#8B7CF6"/></g>
<path d="M500 270 C 520 150, 600 110, 690 110" stroke="#111" stroke-width="10" fill="none" stroke-linecap="round" stroke-dasharray="4 22"/>
<path d="M672 88l28 22-30 20" stroke="#111" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<g font-family="Noto Sans CJK KR" font-weight="900" fill="#fff" text-anchor="middle">
<text x="495" y="412" font-size="36">전문학사</text><text x="760" y="330" font-size="40">편입</text></g>
</svg>{sticker("고졸부터 가능", 0, 60)}{sticker("일반편입 · 학사편입", 30, 180)}"""

tr = [
    cover("편입 · 학점은행제편", "전문대 안 나와도<br>편입할 수 있어요", "학점은행제로 지원자격 만드는 2가지 길", tr_art),
    page(WHITE, f"""{eyebrow("편입은 크게 두 갈래예요")}
{h1("내 학력에 따라<br>갈 길이 달라요")}
<div style="margin-top:52px;display:flex;flex-direction:column;gap:24px">
<div style="background:{TINT};border-radius:28px;padding:36px 40px;display:flex;align-items:center;gap:32px">
<span style="flex:0 0 auto;background:#138A5C;color:#fff;border-radius:16px;padding:12px 22px;font-size:34px;font-weight:900">일반편입</span>
<div style="display:flex;flex-direction:column;gap:6px"><span style="font-size:36px;font-weight:900">3학년으로 들어가기</span><span style="font-size:29px;color:{SOFT}">전문학사 학위로 지원자격 만들기</span></div></div>
<div style="background:{TINT};border-radius:28px;padding:36px 40px;display:flex;align-items:center;gap:32px">
<span style="flex:0 0 auto;background:#6D5AE6;color:#fff;border-radius:16px;padding:12px 22px;font-size:34px;font-weight:900">학사편입</span>
<div style="display:flex;flex-direction:column;gap:6px"><span style="font-size:36px;font-weight:900">학사 학위가 있는 사람</span><span style="font-size:29px;color:{SOFT}">학사 학위로 다른 학교·전공 지원</span></div></div></div>
{note("<b style='font-weight:900'>포인트!</b> 학점은행제 학위도 대학 졸업과<br>같은 학력으로 인정돼서 편입 지원에 쓸 수 있어요.")}""", 2, 7),
    page(WHITE, f"""{eyebrow("필요한 학점은요")}
{h1("학위 기준만<br>채우면 돼요")}
{bignum_rows([("80", "전문학사 (일반편입용)", "전공 45학점 + 교양 15학점 이상", "#138A5C"),
              ("140", "학사 (학사편입용)", "전공 60학점 + 교양 30학점 이상", "#6D5AE6")])}
{note("<b style='font-weight:900'>꿀팁!</b> 수업 학점은 학기당 24학점, 1년 42학점까지예요.<br>자격증·독학사 시험 합격 학점은 이 한도와 별개라<br>잘 섞으면 기간을 줄일 수 있어요.")}""", 3, 7),
    page(WHITE, f"""{eyebrow("편입 준비 순서")}
{h1("학점이랑 시험,<br>같이 가야 해요")}
{steps([("목표 학교 모집요강 확인", "지원자격·시험 과목은 학교마다 달라요"),
        ("학점은행제로 학위 설계", "편입 원서 전에 학위가 나오도록"),
        ("학점 쌓으면서 시험 준비", "영어 등 필기·면접 준비를 같이"),
        ("학위 받고 원서 접수", "2월·8월 학위 일정에 맞춰 지원")])}""", 4, 7),
    page(PEACH, f"""<span style="align-self:flex-start;background:{CORAL};border-radius:999px;padding:8px 22px;font-size:28px;font-weight:900">주의</span>
{h1("혼자 하다가<br>꼭 여기서 꼬여요", 76, 28)}
{checklist([("모집요강 안 보고 시작하기", "학교마다 인정 학력·제출 서류가 달라요"),
            ("학위 수여 시기 계산 실수", "학위는 2월·8월! 원서 마감보다 늦으면 안 돼요"),
            ("학점만 쌓고 시험은 나중에", "학위 나올 때 시험 준비도 끝나 있어야 해요"),
            ("교양·전공 비율 놓치기", "총 학점을 채워도 전공·교양이 모자라면 안 돼요")])}""", 5, 7, "#5B4A40"),
    page(SKY, f"""{eyebrow("그래서 지구쌤은요", DBLUE)}
{h1("원서 날짜부터<br>거꾸로 짜드려요")}
{steps([("목표 학교·전형 확인", "일반편입인지 학사편입인지부터"),
        ("학위 나오는 시점 계산", "원서 일정에 맞는 2월·8월 학위"),
        ("학기별 과목 · 자격증 조합", "전공·교양 비율까지 맞춰서"),
        ("원서 접수까지 체크", "학위 신청부터 서류까지 같이")])}""", 6, 7, SOFT),
    cta("나는 언제쯤<br>편입할 수 있을까?", "고졸인데 학점은행제로 4년제 3학년 편입 가능해요?", "가능해요! 전문학사 80학점으로 일반편입 지원자격을 만들 수 있어요. 목표 학교부터 같이 볼까요?", 7),
]

CAPTIONS = {
"2026-12-17": """📚 대졸자 사회복지사 2급, 학점은행제로 시험 없이 따는 방법
⠀
"4년제 나왔는데 사회복지사 2급 따려면 얼마나 걸려요?"
상담에서 정말 자주 받는 질문이에요.

✔️ 필수 10과목 + 선택 7과목 = 17과목 (51학점)
✔️ 현장실습 160시간 + 실습세미나 15회
✔️ 국가시험 없음, 요건 채우면 자격증 신청
✔️ 학기당 24학점 한도라 빨라도 최소 3학기

근데 실습기관을 늦게 찾거나 과목을 몰아서 들으면
기간이 훌쩍 늘어나요 😢

전공 상관없이 시작할 수 있어요.
지구쌤이 과목 배치부터 실습 일정까지 1:1로 짜드릴게요.

📌 저장해두고 필요할 때 꺼내보세요
💬 프로필 링크 또는 DM으로 '루트' 보내기

#학점은행제 #사회복지사2급 #사회복지사자격증 #대졸자 #온라인수강""",
"2026-12-18": """⚡ 비전공 4년제도 학점은행제 타전공 48학점이면 기사 응시자격 만들 수 있어요
⠀
"전공이 안 맞아서 기사 시험을 못 본대요…"
이런 분들, 106학점을 처음부터 채울 필요 없어요.

✔️ 기사 시험은 관련 학과 졸업이 기준
✔️ 이미 학사학위가 있으면 타전공 학사 전공 48학점
✔️ 전공필수 포함 + 수업 학점 18학점 이상
✔️ 예전 학위 학점은 인정 안 되고, 자격증 학점은 1개만

전공 이름만 보고 고르면
응시하려는 기사와 관련 학과로 인정이 안 될 수도 있어요 😢

목표 기사 종목부터 거꾸로,
지구쌤이 1:1로 루트 짜드릴게요.

📌 저장해두고 필요할 때 꺼내보세요
💬 프로필 링크 또는 DM으로 '루트' 보내기

#학점은행제 #기사자격증 #기사응시자격 #타전공 #비전공자""",
"2026-12-19": """🎓 학점은행제로 편입 지원자격 만들기, 일반편입·학사편입 총정리
⠀
"전문대 안 나왔는데 편입할 수 있을까요?"
학점은행제로 지원자격을 만들 수 있어요.

✔️ 일반편입(3학년): 전문학사 80학점 (전공 45 + 교양 15)
✔️ 학사편입: 학사 140학점 (전공 60 + 교양 30)
✔️ 학점은행제 학위도 대학 졸업과 같은 학력으로 인정
✔️ 학위는 2월·8월, 원서 일정에 맞춰 역산하기

학점만 쌓고 시험 준비를 미루거나
학위 나오는 시기를 잘못 계산하면 1년이 밀려요 😢

목표 학교 원서 날짜부터 거꾸로,
지구쌤이 1:1로 루트 짜드릴게요.

📌 저장해두고 필요할 때 꺼내보세요
💬 프로필 링크 또는 DM으로 '루트' 보내기

#학점은행제 #편입 #일반편입 #학사편입 #편입준비""",
}

SETS = {"2026-12-17": sw, "2026-12-18": gi, "2026-12-19": tr}

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    for date, slides in SETS.items():
        d = OUT / "posts" / date
        d.mkdir(parents=True, exist_ok=True)
        for i, html in enumerate(slides, 1):
            pg.set_content(html, wait_until="load")
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(d / f"jigussaem_{i:02d}.jpg"), type="jpeg", quality=92,
                          clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
            # overflow check
            over = pg.evaluate("""() => { const r=document.body.firstElementChild; return r.scrollHeight>1350 || r.scrollWidth>1080 }""")
            if over:
                print("OVERFLOW", date, i)
        (d / "caption.txt").write_text(CAPTIONS[date], encoding="utf-8")
    b.close()
print("done")
