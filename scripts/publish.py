"""
지구쌤 인스타 캐러셀 자동 게시 스크립트 (GitHub Actions에서 실행)

동작
  1) 오늘 날짜(한국 시간) 폴더 posts/YYYY-MM-DD/ 를 찾아요.
  2) 폴더 안의 JPG(파일 이름 순서)와 caption.txt 로 캐러셀을 만들어 게시해요.
  3) 게시가 끝나면 posted.json 을 남겨서 같은 게시물이 두 번 올라가지 않게 해요.
  4) 폴더에 reel.mp4 가 있으면 캐러셀 다음에 릴스도 올려요.
     reel_caption.txt 를 캡션으로, reel_cover.jpg 를 썸네일로 쓰고
     끝나면 reel_posted.json 을 남겨요. (캐러셀과 따로 기록돼서 한쪽이 실패해도 다른 쪽은 다시 안 올라가요)

필요한 값 (GitHub 저장소 Settings > Secrets and variables > Actions)
  IG_ACCESS_TOKEN : 인스타그램 액세스 토큰  (절대 파일에 적지 마세요)
  IG_USER_ID      : 인스타그램 비즈니스/크리에이터 계정 ID

선택 값 (같은 화면의 Variables 탭)
  GRAPH_HOST    : 기본 graph.facebook.com
                  '인스타그램 로그인' 방식 토큰이면 graph.instagram.com
  GRAPH_VERSION : 기본 v23.0
  IMAGE_HOST    : 기본 jsdelivr, 이미지 불러오기 오류가 나면 raw 로 바꿔 보세요
"""

import datetime
import json
import os
import pathlib
import sys
import time

import requests

KST = datetime.timezone(datetime.timedelta(hours=9))
POST_DATE = os.environ.get("POST_DATE") or datetime.datetime.now(KST).strftime("%Y-%m-%d")
DRY_RUN = os.environ.get("DRY_RUN") == "1"

HOST = os.environ.get("GRAPH_HOST") or "graph.facebook.com"
VERSION = os.environ.get("GRAPH_VERSION") or "v23.0"
IMAGE_HOST = os.environ.get("IMAGE_HOST") or "jsdelivr"
BASE = f"https://{HOST}/{VERSION}"


def image_url(path: pathlib.Path) -> str:
    repo = os.environ["GITHUB_REPOSITORY"]          # 예: myname/jigussaem-autopost
    sha = os.environ["GITHUB_SHA"]                  # 지금 커밋에 고정해서 캐시 문제 방지
    if IMAGE_HOST == "raw":
        return f"https://raw.githubusercontent.com/{repo}/{sha}/{path.as_posix()}"
    return f"https://cdn.jsdelivr.net/gh/{repo}@{sha}/{path.as_posix()}"


def call(method, path, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    kwargs = {"data": params} if method == "POST" else {"params": params}
    r = requests.request(method, f"{BASE}/{path}", timeout=60, **kwargs)
    if not r.ok:
        raise SystemExit(f"API 오류 {r.status_code}: {r.text}")   # 응답만 출력, 토큰은 출력 안 함
    return r.json()


def wait_until_ready(container_id, tries=36, delay=5):
    for _ in range(tries):
        status = call("GET", container_id, fields="status_code").get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            detail = call("GET", container_id, fields="status").get("status", "")
            raise SystemExit(f"컨테이너 {container_id} 처리 실패: {status} {detail}")
        time.sleep(delay)
    raise SystemExit(f"컨테이너 {container_id} 처리 시간이 너무 오래 걸려요")


def record(path, media_id):
    path.write_text(json.dumps({
        "media_id": media_id,
        "posted_at": datetime.datetime.now(KST).isoformat(timespec="seconds"),
    }, ensure_ascii=False, indent=2), encoding="utf-8")


def post_carousel(folder):
    if (folder / "posted.json").exists():
        print(f"{POST_DATE} 캐러셀은 이미 올라갔어요.")
        return
    images = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg") and p.name.startswith("jigussaem_"))
    caption_file = folder / "caption.txt"
    if not images:
        print(f"{POST_DATE} 캐러셀 이미지가 없어요. 건너뛸게요.")
        return
    if not 2 <= len(images) <= 10:
        raise SystemExit(f"JPG가 2~10장 필요해요 (지금 {len(images)}장)")
    if not caption_file.exists():
        raise SystemExit("caption.txt 가 없어요")
    caption = caption_file.read_text(encoding="utf-8").strip()

    urls = [image_url(p) for p in images]
    print(f"{POST_DATE} 캐러셀 준비: {len(urls)}장")
    for u in urls:
        print("  ", u)
    if DRY_RUN:
        print("DRY_RUN 이라 캐러셀은 실제 게시하지 않았어요.")
        return

    ig_user = os.environ["IG_USER_ID"]
    children = []
    for i, url in enumerate(urls, 1):
        child = call("POST", f"{ig_user}/media", image_url=url, is_carousel_item="true")
        children.append(child["id"])
        print(f"{i}/{len(urls)}장 업로드")
    for cid in children:
        wait_until_ready(cid)

    carousel = call("POST", f"{ig_user}/media", media_type="CAROUSEL",
                    children=",".join(children), caption=caption)
    wait_until_ready(carousel["id"])
    published = call("POST", f"{ig_user}/media_publish", creation_id=carousel["id"])
    record(folder / "posted.json", published["id"])
    print(f"캐러셀 게시 완료! 미디어 ID: {published['id']}")


def post_reel(folder):
    video = folder / "reel.mp4"
    if not video.exists():
        return
    if (folder / "reel_posted.json").exists():
        print(f"{POST_DATE} 릴스는 이미 올라갔어요.")
        return
    caption_file = folder / "reel_caption.txt"
    if not caption_file.exists():
        raise SystemExit("reel_caption.txt 가 없어요")
    caption = caption_file.read_text(encoding="utf-8").strip()
    params = {"media_type": "REELS", "video_url": image_url(video), "caption": caption, "share_to_feed": "true"}
    cover = folder / "reel_cover.jpg"
    if cover.exists():
        params["cover_url"] = image_url(cover)
    print(f"{POST_DATE} 릴스 준비:")
    print("   영상", params["video_url"])
    print("   썸네일", params.get("cover_url", "(없음, 첫 화면 사용)"))
    if DRY_RUN:
        print("DRY_RUN 이라 릴스는 실제 게시하지 않았어요.")
        return

    ig_user = os.environ["IG_USER_ID"]
    container = call("POST", f"{ig_user}/media", **params)
    wait_until_ready(container["id"], tries=60, delay=10)   # 영상은 처리 시간이 길어서 최대 10분 기다려요
    published = call("POST", f"{ig_user}/media_publish", creation_id=container["id"])
    record(folder / "reel_posted.json", published["id"])
    print(f"릴스 게시 완료! 미디어 ID: {published['id']}")


def main():
    folder = pathlib.Path("posts") / POST_DATE
    if not folder.is_dir():
        print(f"{POST_DATE} 에 올릴 게시물이 없어요. 종료할게요.")
        return
    post_carousel(folder)
    post_reel(folder)


if __name__ == "__main__":
    try:
        main()
    except KeyError as e:
        sys.exit(f"설정값이 빠졌어요: {e} (Secrets/Variables 확인)")
