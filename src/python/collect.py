"""Fetch a pilot set of independent works from Wikisource."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

WORKS = {
    "魯迅": ["藤野先生", "從百草園到三味書屋", "阿長與《山海經》", "父親的病", "五猖會", "無常", "瑣記", "范愛農", "風箏", "孔乙己", "一件小事", "藥", "故鄉"],
    "朱自清": ["背影", "荷塘月色", "匆匆", "溫州的蹤跡/綠", "春 (朱自清)", "兒女", "歌聲", "南京"],
    "徐志摩": ["我所知道的康橋", "翡冷翠山居閒話", "天目山中筆記", "想飛", "落葉", "海灘上種花"],
}


def is_colophon(text):
    compact = re.sub(r"\s+", "", text)
    return bool(re.match(
        r"^[（(]?(?:[一二三四五六七八九十〇零]{4}年|[一二三四五六七八九十]{1,3}月)|^三二八$",
        compact,
    ))

def fetch(job):
    author, title = job
    url = "https://zh.wikisource.org/zh-hant/" + quote(title.replace(" ", "_"))
    try:
        with urlopen(Request(url, headers={"User-Agent": "StylometryCoursePilot/1.0"}), timeout=25) as response:
            soup = BeautifulSoup(response.read(), "html.parser")
        pages = soup.select(".mw-parser-output")
        page = max(pages, key=lambda node: len(node.get_text()), default=None)
        if page is None:
            raise ValueError("缺少正文")
        for element in page.select("table, sup, .ws-noexport, .licenseContainer, .noprint, .mw-editsection"):
            element.decompose()
        paragraphs = []
        for paragraph in page.select("p"):
            body = paragraph.get_text().strip().replace("\u200b", "")
            if not body or re.match(r"^[（(]?\d{4}年.*(?:原載|作於|寫畢)", body):
                continue
            if author == "徐志摩" and title == "天目山中筆記" and body.startswith("佛於大眾中"):
                continue
            paragraphs.append(body)
        while paragraphs and is_colophon(paragraphs[-1]):
            paragraphs.pop()
        if sum(map(len, paragraphs)) < 300:
            raise ValueError("正文過短或頁面導向其他條目")
        if not paragraphs:
            raise ValueError("缺少長段落")
        return dict(doc_id=f"{author}/{title}", label=author, source_type="human",
                    title=title, source_url=url, text="\n".join(paragraphs))
    except (OSError, ValueError) as error:
        print(f"{title}: {error}")
        return None


if __name__ == "__main__":
    jobs = [(author, title) for author, titles in WORKS.items() for title in titles]
    with ThreadPoolExecutor(max_workers=3) as executor:
        documents = [row for row in executor.map(fetch, jobs) if row]
    with open("data/human.jsonl", "w", encoding="utf-8") as output:
        for row in documents:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Downloaded {len(documents)} works")
