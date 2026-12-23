"""지구쌤 릴스(짧은 팁 영상) 템플릿.

사용법: 이 파일을 임시 폴더에 복사하고 맨 아래 REELS 내용을 바꾼 뒤
    python3 -I <복사본> <outdir>
를 실행하면 <outdir>/posts/YYYY-MM-DD/ 에 아래 3개 파일이 생긴다.
    reel.mp4         1080x1920, 30fps, H.264 + 무음 AAC, 약 15초
    reel_cover.jpg   썸네일(첫 장면 완성 화면)
    reel_caption.txt 캡션

구성(고정): 훅(하늘색, 2.6초) → 팁 3개(흰색 / 연노랑 / 연코랄, 각 3초) → CTA(노랑, 3초)
- 지구쌤 캐릭터(학사모 쓴 지구)가 훅과 CTA에 나온다.
- 팁마다 그림 하나: ILLS 의 키 중에서 고른다.
- 글자는 릴스 UI에 가리지 않게 위 300px, 아래 460px, 오른쪽 160px 를 비운다.
- 한 줄에 들어가는 글자 수(대략): 훅 1·2줄 7자, 훅 큰 글씨 3자(big_size 로 조절),
  팁 제목 7자, 도장 4자, 설명 한 줄 16자(<br> 로 두 줄까지), CTA 한 줄 6자.
"""
import pathlib, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

FPS = 30
FONT = "'Noto Sans CJK KR', 'Noto Sans KR', sans-serif"
INK, BLUE, SKY, YEL, CORAL, PEACH, WHITE, RED, CREAM, GREEN = (
    "#111111", "#2F6BFF", "#DCEEFF", "#FEE500", "#FF7A59", "#FFEBDF", "#FFFFFF", "#E5484D", "#FFF6D6", "#1FB57A")

CSS = f"""
*{{box-sizing:border-box;word-break:keep-all;margin:0}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:{FONT};background:#000}}
.scene{{position:absolute;inset:0;padding:290px 160px 460px 90px;display:flex;flex-direction:column;justify-content:flex-start;
  animation:wipe .28s cubic-bezier(.2,.8,.2,1) both}}
@keyframes wipe{{from{{clip-path:inset(100% 0 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
.pop{{display:inline-block;animation:pop .45s cubic-bezier(.2,1.6,.4,1) both}}
@keyframes pop{{0%{{opacity:0;transform:translateY(60px) scale(.6)}}100%{{opacity:1;transform:none}}}}
.slam{{display:inline-block;animation:slam .4s cubic-bezier(.2,1.4,.4,1) both}}
@keyframes slam{{0%{{opacity:0;transform:scale(2.2) rotate(-8deg)}}100%{{opacity:1;transform:scale(1) rotate(-8deg)}}}}
.slamflat{{display:inline-block;animation:slamflat .45s cubic-bezier(.2,1.4,.4,1) both}}
@keyframes slamflat{{0%{{opacity:0;transform:scale(1.9)}}100%{{opacity:1;transform:none}}}}
.slide{{animation:slide .5s cubic-bezier(.2,1,.3,1) both}}
@keyframes slide{{0%{{opacity:0;transform:translateX(-260px)}}100%{{opacity:1;transform:none}}}}
.fade{{animation:fade .4s ease both}}
@keyframes fade{{0%{{opacity:0;transform:translateY(24px)}}100%{{opacity:1;transform:none}}}}
.hl{{background:linear-gradient({YEL},{YEL}) no-repeat 0 85%/0% 38%;animation:hl .45s ease both}}
@keyframes hl{{to{{background-size:100% 38%}}}}
.up{{animation:up .5s cubic-bezier(.2,1,.3,1) both}}
@keyframes up{{0%{{opacity:0;transform:translateY(200px)}}100%{{opacity:1;transform:none}}}}
.bar{{position:absolute;left:0;top:0;height:14px;background:{BLUE};z-index:99;animation:bar linear both}}
@keyframes bar{{from{{width:0}}to{{width:1080px}}}}
.brand{{position:absolute;left:90px;top:170px;font-size:34px;font-weight:900;z-index:98;display:flex;gap:14px;align-items:center;
  background:rgba(17,17,17,.85);color:#fff;border-radius:999px;padding:10px 30px 10px 12px}}
.big{{font-weight:900;letter-spacing:-0.04em;line-height:1.12}}
.ill{{position:absolute;left:0;right:0;top:1010px;height:470px;display:flex;justify-content:center;align-items:flex-end}}
.float{{animation:float 1.6s ease-in-out infinite alternate}}
@keyframes float{{from{{transform:translateY(0)}}to{{transform:translateY(-22px)}}}}
.popin{{animation:popin .55s cubic-bezier(.2,1.6,.4,1) both}}
@keyframes popin{{0%{{opacity:0;transform:scale(.3) translateY(120px)}}100%{{opacity:1;transform:none}}}}
.wave{{transform-origin:20% 90%;animation:wave .5s ease-in-out infinite alternate}}
@keyframes wave{{from{{transform:rotate(-12deg)}}to{{transform:rotate(18deg)}}}}
"""

LOGO = ('<svg width="54" height="54" viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill="#2F6BFF"/>'
        '<path d="M8 16c5 2 7-3 12-1s5 6 10 4M10 27c4-2 8 1 12-1s6-3 9-2" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/></svg>')
TXT = 'font-family="Noto Sans CJK KR" font-weight="900"'


def d(t):
    return f"animation-delay:{t:.2f}s"


# ---------------- 캐릭터 ----------------
def mascot(face="smile", size=440, wave=False):
    """지구쌤 캐릭터. face: smile / wow / think"""
    eyes = {
        "smile": '<path d="M150 205q18-22 36 0M234 205q18-22 36 0" stroke="#111" stroke-width="12" fill="none" stroke-linecap="round"/>',
        "wow": '<circle cx="168" cy="200" r="17" fill="#111"/><circle cx="252" cy="200" r="17" fill="#111"/><circle cx="174" cy="194" r="5" fill="#fff"/><circle cx="258" cy="194" r="5" fill="#fff"/>',
        "think": '<circle cx="168" cy="205" r="15" fill="#111"/><circle cx="252" cy="205" r="15" fill="#111"/><path d="M146 172l40-8M234 164l40 8" stroke="#111" stroke-width="10" stroke-linecap="round"/>',
    }[face]
    mouth = {"smile": '<path d="M178 250q32 34 64 0" stroke="#111" stroke-width="12" fill="#FF7A59" stroke-linecap="round" stroke-linejoin="round"/>',
             "wow": '<ellipse cx="210" cy="262" rx="22" ry="28" fill="#111"/>',
             "think": '<path d="M185 262q25-12 50 0" stroke="#111" stroke-width="12" fill="none" stroke-linecap="round"/>'}[face]
    arm = ('<g class="wave"><path d="M360 230q50-30 40-90" stroke="#2F6BFF" stroke-width="26" fill="none" stroke-linecap="round"/>'
           '<circle cx="400" cy="132" r="24" fill="#2F6BFF" stroke="#fff" stroke-width="6"/></g>') if wave else ""
    return f"""<svg width="{size}" height="{size}" viewBox="0 0 420 420" style="overflow:visible">
<ellipse cx="210" cy="405" rx="120" ry="16" fill="rgba(0,0,0,.12)"/>
<circle cx="210" cy="225" r="165" fill="#2F6BFF" stroke="#fff" stroke-width="10"/>
<defs><clipPath id="gc"><circle cx="210" cy="225" r="160"/></clipPath></defs>
<path clip-path="url(#gc)" d="M58 250c20-10 50 0 62 24s-6 50-30 52-44-20-48-40zM300 330c24-14 56-6 62 14s-20 30-44 30-34-30-18-44zM96 120c18-22 54-26 74-10s4 30-20 34-60 0-54-24z" fill="#3CCB7F"/>
<circle cx="135" cy="245" r="20" fill="#FF9FB0" opacity=".8"/><circle cx="285" cy="245" r="20" fill="#FF9FB0" opacity=".8"/>
{eyes}{mouth}
<g transform="translate(210 62) rotate(-8)"><rect x="-62" y="10" width="124" height="44" rx="10" fill="#111" stroke="#fff" stroke-width="6"/>
<path d="M-120 0L0-48 120 0 0 48z" fill="#111" stroke="#fff" stroke-width="6" stroke-linejoin="round"/>
<path d="M95 8v62" stroke="#FFC93C" stroke-width="8"/><circle cx="95" cy="74" r="12" fill="#FFC93C"/></g>
{arm}</svg>"""


# ---------------- 팁 그림 (ILLS 키로 고른다) ----------------
def _svg(w, h, body):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible">{body}</svg>'


ILLS = {
    "diploma": _svg(560, 420, f"""<rect x="40" y="60" width="480" height="320" rx="24" fill="#FFF6D6" stroke="#111" stroke-width="10"/>
<rect x="90" y="120" width="380" height="26" rx="13" fill="#C9B88A"/><rect x="130" y="175" width="300" height="20" rx="10" fill="#DCCFA8"/><rect x="150" y="215" width="260" height="20" rx="10" fill="#DCCFA8"/>
<circle cx="420" cy="310" r="46" fill="#FF7A59" stroke="#111" stroke-width="8"/><path d="M400 350l-14 50 34-18 34 18-14-50" fill="#FF7A59" stroke="#111" stroke-width="8" stroke-linejoin="round"/>
<text x="150" y="320" {TXT} font-size="64" fill="#111">학위증</text>"""),
    "lock": _svg(560, 440, """<rect x="70" y="30" width="300" height="380" rx="22" fill="#fff" stroke="#111" stroke-width="10"/>
<rect x="110" y="90" width="220" height="22" rx="11" fill="#C9D3E3"/><rect x="110" y="140" width="180" height="22" rx="11" fill="#C9D3E3"/><rect x="110" y="190" width="200" height="22" rx="11" fill="#C9D3E3"/>
<g transform="translate(300 190)"><path d="M40 70v-40a60 60 0 0 1 120 0v40" stroke="#111" stroke-width="22" fill="none"/>
<rect x="0" y="70" width="200" height="160" rx="26" fill="#FFC93C" stroke="#111" stroke-width="10"/><circle cx="100" cy="140" r="20" fill="#111"/><rect x="92" y="140" width="16" height="50" rx="8" fill="#111"/></g>"""),
    "missing": _svg(600, 440, f"""<rect x="40" y="80" width="240" height="320" rx="20" fill="#fff" stroke="#111" stroke-width="10"/>
<rect x="75" y="140" width="170" height="20" rx="10" fill="#C9D3E3"/><rect x="75" y="185" width="130" height="20" rx="10" fill="#C9D3E3"/>
<path d="M90 300l30 30 60-70" stroke="#1FB57A" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="320" y="40" width="240" height="320" rx="20" fill="#fff" stroke="#111" stroke-width="10" stroke-dasharray="26 18"/>
<text x="440" y="235" {TXT} font-size="150" fill="#FF7A59" text-anchor="middle">?</text>"""),
    "cert": _svg(560, 420, f"""<rect x="30" y="70" width="500" height="320" rx="28" fill="#2F6BFF" stroke="#111" stroke-width="10"/>
<circle cx="140" cy="200" r="62" fill="#fff" stroke="#111" stroke-width="8"/><path d="M110 200l22 22 40-46" stroke="#2F6BFF" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="240" y="150" width="230" height="26" rx="13" fill="#fff"/><rect x="240" y="205" width="170" height="22" rx="11" fill="#BFD0FF"/>
<text x="70" y="350" {TXT} font-size="56" fill="#fff">자격증</text>"""),
    "calendar": _svg(520, 440, f"""<rect x="40" y="60" width="440" height="360" rx="28" fill="#fff" stroke="#111" stroke-width="10"/>
<rect x="40" y="60" width="440" height="96" rx="28" fill="#FF7A59" stroke="#111" stroke-width="10"/>
<rect x="120" y="30" width="22" height="70" rx="11" fill="#111"/><rect x="378" y="30" width="22" height="70" rx="11" fill="#111"/>
""" + "".join(f'<rect x="{80 + c * 92}" y="{190 + r * 72}" width="60" height="48" rx="10" fill="{"#2F6BFF" if (r, c) == (1, 2) else "#E3E8F0"}"/>' for r in range(3) for c in range(4))),
    "phone": _svg(420, 460, """<rect x="110" y="20" width="220" height="420" rx="36" fill="#111"/><rect x="128" y="60" width="184" height="330" rx="14" fill="#DCEEFF"/>
<circle cx="220" cy="180" r="58" fill="#1FB57A" stroke="#fff" stroke-width="8"/><path d="M190 180l22 22 40-46" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="160" y="270" width="120" height="20" rx="10" fill="#2F6BFF"/><rect x="175" y="310" width="90" height="16" rx="8" fill="#9DB8FF"/>"""),
    "school": _svg(560, 420, f"""<path d="M40 170L280 50l240 120z" fill="#8B7CF6" stroke="#111" stroke-width="10" stroke-linejoin="round"/>
<rect x="70" y="170" width="420" height="220" fill="#fff" stroke="#111" stroke-width="10"/>
""" + "".join(f'<rect x="{110 + i * 95}" y="210" width="50" height="140" rx="10" fill="#DCEEFF" stroke="#111" stroke-width="6"/>' for i in range(4))
        + f'<text x="280" y="140" {TXT} font-size="44" fill="#fff" text-anchor="middle">대학</text>'),
    "books": _svg(540, 420, """<rect x="60" y="120" width="90" height="280" rx="12" fill="#2F6BFF" stroke="#111" stroke-width="10"/>
<rect x="160" y="80" width="90" height="320" rx="12" fill="#FFC93C" stroke="#111" stroke-width="10"/>
<rect x="260" y="140" width="90" height="260" rx="12" fill="#1FB57A" stroke="#111" stroke-width="10"/>
<g transform="rotate(14 420 260)"><rect x="370" y="110" width="90" height="290" rx="12" fill="#FF7A59" stroke="#111" stroke-width="10"/></g>"""),
    "exam": _svg(520, 440, f"""<rect x="60" y="30" width="340" height="400" rx="22" fill="#fff" stroke="#111" stroke-width="10"/>
<text x="230" y="110" {TXT} font-size="48" fill="#111" text-anchor="middle">시험지</text>
<circle cx="120" cy="180" r="18" fill="#1FB57A"/><rect x="155" y="168" width="190" height="22" rx="11" fill="#C9D3E3"/>
<circle cx="120" cy="250" r="18" fill="#1FB57A"/><rect x="155" y="238" width="160" height="22" rx="11" fill="#C9D3E3"/>
<circle cx="120" cy="320" r="18" fill="#FF7A59"/><rect x="155" y="308" width="180" height="22" rx="11" fill="#C9D3E3"/>
<g transform="translate(380 190) rotate(25)"><rect x="0" y="0" width="44" height="220" rx="10" fill="#FFC93C" stroke="#111" stroke-width="8"/><path d="M0 220l22 44 22-44z" fill="#111"/></g>"""),
    "clock": _svg(460, 440, """<circle cx="230" cy="230" r="190" fill="#fff" stroke="#111" stroke-width="12"/>
<path d="M230 230V110M230 230l90 60" stroke="#111" stroke-width="18" stroke-linecap="round"/><circle cx="230" cy="230" r="18" fill="#FF7A59"/>
""" + "".join(f'<circle cx="{230 + 160 * c:.0f}" cy="{230 + 160 * s:.0f}" r="10" fill="#2F6BFF"/>' for c, s in [(1, 0), (0, 1), (-1, 0), (0, -1)])),
}


# ---------------- 장면 ----------------
def stamp(text, t, color=RED):
    return (f'<span class="slam" style="{d(t)};border:12px solid {color};color:{color};border-radius:24px;'
            f'padding:8px 36px;font-size:130px;white-space:nowrap;font-weight:900;letter-spacing:-0.03em">{text}</span>')


def hook_scene(line1, line2, big, big_size=300, face="wow"):
    return f"""<div class="scene" style="background:{SKY};color:{INK};animation:none;padding-top:300px">
<div><span class="pop big" style="{d(.1)};font-size:116px;white-space:nowrap">{line1}</span></div>
<div style="margin-top:8px"><span class="pop big" style="{d(.35)};font-size:116px;white-space:nowrap"><span class="hl" style="{d(.75)}">{line2}</span></span></div>
<div style="margin-top:6px"><span class="slamflat big" style="{d(.95)};font-size:{big_size}px;color:{BLUE};white-space:nowrap">{big}</span></div>
<div class="ill"><div class="popin" style="{d(1.2)}"><div class="float">{mascot(face)}</div></div></div>
</div>"""


POINT_BG = [(WHITE, BLUE), (CREAM, BLUE), (PEACH, CORAL)]


def point_scene(t0, i, p):
    bg, numc = POINT_BG[i]
    color = {"red": RED, "blue": BLUE, "green": GREEN}[p.get("stamp_color", "red")]
    return f"""<div class="scene" style="{d(t0)};background:{bg};color:{INK}">
<div style="display:flex;align-items:center;gap:36px">
<div class="slide big" style="{d(t0 + .05)};font-size:250px;color:{numc};line-height:.85">{i + 1}</div>
<div style="margin-top:20px">{stamp(p["stamp"], t0 + .9, color)}</div></div>
<div style="margin-top:26px"><span class="pop big" style="{d(t0 + .35)};font-size:{p.get("title_size", 118)}px;white-space:nowrap">{p["title"]}</span></div>
<div class="fade" style="{d(t0 + 1.2)};margin-top:30px;font-size:54px;font-weight:700;line-height:1.45">{p["sub"]}</div>
<div class="ill"><div class="popin" style="{d(t0 + .55)}"><div class="float">{ILLS[p["ill"]]}</div></div></div>
</div>"""


def cta_scene(t, line1, line2, box="프로필 링크 → 1:1 체크"):
    return f"""<div class="scene" style="{d(t)};background:{YEL};color:{INK};padding-top:300px">
<div><span class="pop big" style="{d(t + .25)};font-size:128px;white-space:nowrap">{line1}</span></div>
<div><span class="pop big" style="{d(t + .5)};font-size:128px;white-space:nowrap">{line2}</span></div>
<div class="up" style="{d(t + .9)};margin-top:44px;background:{INK};color:#fff;border-radius:32px;padding:36px 44px;align-self:flex-start">
<div style="font-size:58px;font-weight:900">{box}</div>
<div style="margin-top:10px;font-size:44px;font-weight:600;color:#D6DCE5">DM으로 ‘루트’ 보내도 돼요</div></div>
<div class="ill"><div class="popin" style="{d(t + .6)}"><div class="float">{mascot("smile", wave=True)}</div></div></div>
</div>"""


T = [0, 2.6, 5.6, 8.6, 11.6]
TOTAL = 14.6
COVER_T = 2.4


def build_html(r):
    scenes = [hook_scene(**r["hook"])]
    scenes += [point_scene(T[i + 1], i, p) for i, p in enumerate(r["points"])]
    scenes.append(cta_scene(T[4], *r["cta"]))
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
{''.join(scenes)}
<div class="brand">{LOGO}<span>학점은행제 지구쌤</span></div>
<div class="bar" style="animation-duration:{TOTAL}s"></div>
</body></html>"""


def render(r, folder, browser):
    folder.mkdir(parents=True, exist_ok=True)
    pg = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.set_content(build_html(r), wait_until="load")
    pg.evaluate("document.fonts.ready")
    pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for i in range(int(TOTAL * FPS)):
            pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={i * 1000 / FPS})")
            pg.screenshot(path=str(tmp / f"f{i:05d}.jpg"), type="jpeg", quality=92)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "f%05d.jpg"),
                        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
                        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
                        str(folder / "reel.mp4")], check=True)
    # 썸네일: 첫 장면 완성 화면 (진행 바 숨김)
    pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={COVER_T * 1000})")
    pg.evaluate("document.querySelector('.bar').style.display='none'")
    pg.screenshot(path=str(folder / "reel_cover.jpg"), type="jpeg", quality=92)
    pg.close()
    (folder / "reel_caption.txt").write_text(r["caption"], encoding="utf-8")


# ---------------- 예시 (이 부분을 바꿔서 쓴다) ----------------
REELS = {
"2026-12-28": {
    "hook": {"line1": "학위 받고 나면", "line2": "절대 못 돌리는", "big": "3가지"},
    "points": [
        {"title": "학위 취소", "stamp": "불가", "sub": "학위를 받은 뒤엔<br>개인 사정으로 취소할 수 없어요", "ill": "diploma"},
        {"title": "학점 추가·취소", "stamp": "불가", "sub": "학위를 받은 뒤엔<br>학점을 넣거나 뺄 수 없어요", "ill": "lock"},
        {"title": "미신청 학점", "stamp": "불가", "sub": "학위 전에 인정 신청을 안 하면<br>나중에 학위 연계 때 못 넣어요", "ill": "missing"},
    ],
    "cta": ("학위 신청 전", "같이 봐요"),
    "caption": """🎓 학점은행제 학위 받고 나면 되돌릴 수 없는 3가지
\u2800
✔️ 학위 받은 뒤엔 개인 사정으로 취소 불가
✔️ 학위 후엔 학점 추가·취소 불가
✔️ 학위 전에 인정 신청 안 한 학점은 나중에 추가 불가

학위 신청 전에 빠진 학점 없는지
지구쌤이 1:1로 같이 확인해드릴게요.

📌 저장해두고 필요할 때 꺼내보세요
💬 프로필 링크 또는 DM으로 '루트' 보내기

#학점은행제 #학위신청 #학점인정 #학위취득 #학점은행제팁""",
},
}

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    with sync_playwright() as p:
        b = p.chromium.launch()
        for date, r in REELS.items():
            render(r, out / "posts" / date, b)
            print("릴스 완료", date)
        b.close()
