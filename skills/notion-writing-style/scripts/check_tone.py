#!/usr/bin/env python3
"""원고에서 agent 말투 버릇을 찾는다.

references/natural-korean.md 의 "쓰지 않는 버릇" 표에서 기계로 찾을 수 있는 표현만 본다.
코드 블록(```)과 인라인 코드(`...`), 인용(>) 줄은 검사하지 않는다.

종료 코드: 0 = 걸린 줄 없음, 1 = 걸린 줄 있음, 2 = 입력 오류.
`--check` 는 견본 원고로 규칙이 기대대로 걸리는지 본다(0 = 모두 맞음).
"""

import argparse
import re
import sys

# (버릇 이름, 정규식, 대신 쓸 방법)
RULES = [
    ("묻고 답하는 도입", r"(걸까요|일까요|을까요|ㄹ까요)\?", "답을 첫 문장에 바로 쓴다"),
    ("묻고 답하는 도입", r"떠오를\s*(겁니다|것이다|거다)", "답을 첫 문장에 바로 쓴다"),
    ("글 안내 문장", r"읽고\s*나면", "지운다. 제목이 안내한다"),
    ("글 안내 문장", r"(가장\s*)?많이\s*헷갈", "지운다"),
    ("글 안내 문장", r"다음\s*(절|장|섹션)에서", "지운다"),
    ("글 안내 문장", r"(바로|한눈에)\s*보입니다|바로\s*보인다", "지운다"),
    ("글 안내 문장", r"(살펴|알아)\s*(봅니다|보겠습니다|보자|본다)", "지운다"),
    ("글 안내 문장", r"아래\s*(표|그림)를\s*보면", "지운다"),
    ("지은 비유", r"(세|두|네)\s*겹", "실제 구성 이름으로 쓴다"),
    ("지은 비유", r"사는\s*곳|살고|에\s*삽니다", "저장 위치·있는 곳으로 쓴다"),
    ("지은 비유", r"창구", "실제 이름(형식, 입구, API)으로 쓴다"),
    ("지은 비유", r"갈림길", "분기로 쓴다"),
    ("지은 비유", r"짝을\s*이", "대응한다로 쓴다"),
    ("지은 비유", r"단단히", "지운다"),
    ("포장한 결론", r"정리하면", "사실만 남긴다"),
    ("포장한 결론", r"핵심은", "사실만 남긴다"),
    ("포장한 결론", r"라기보다", "사실을 그대로 쓴다"),
    ("포장한 결론", r"(중|가운데)\s*둘만", "사실을 그대로 나열한다"),
    ("포장한 결론", r"^결국\b|[.!?]\s*결국\s", "지운다"),
    ("방어 단서", r"구조상\s*그렇다는", "확인 못 한 것은 한 곳에 모은다"),
    ("방어 단서", r"확인한\s*(것은|건)\s*아닙니다", "확인 못 한 것은 한 곳에 모은다"),
    ("구어 어미", r"(죠|인데요|거든요)[.!?]", "평서문으로 쓴다"),
    ("과장 부사", r"통째로", "뜻이 같으면 지운다"),
]

COMPILED = [(name, re.compile(pat), fix) for name, pat, fix in RULES]
INLINE_CODE = re.compile(r"`[^`]*`|<code>.*?</code>")


def check(lines):
    hits = []
    in_fence = False
    for no, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or line.lstrip().startswith(">"):
            continue
        text = INLINE_CODE.sub("", line)
        for name, pat, fix in COMPILED:
            m = pat.search(text)
            if m:
                hits.append((no, name, m.group(0), fix, line.strip()))
    return hits


# --check 견본: (원고, 기대하는 (줄 번호, 버릇 이름) 목록). 손으로 만든 짧은 원고다.
SAMPLES = [
    (["# 주문 모델", "정확히 무엇을 만드는 걸까요?", "정리하면 주문 table은 세 개다.",
      "데이터 모델은 세 겹으로 담깁니다.", "주문 table은 3계층 12개다."],
     [(2, "묻고 답하는 도입"), (3, "포장한 결론"), (4, "지은 비유")]),
    (["주문 table은 3계층 12개다.", "원천 table과 1:1로 만들지 않고 분석 grain 단위로 합쳤다.", "",
      "```", "정확히 무엇을 만드는 걸까요?", "정리하면 세 겹으로 담깁니다.", "```", "",
      "버릇 예로 `정리하면`, `세 겹`, <code>걸까요?</code> 를 든다.",
      "> 정확히 무엇을 만드는 걸까요?", "  > 정리하면 세 겹으로 담깁니다."],
     []),
    (["```", "정리하면", "```", "정리하면 두 개다."], [(4, "포장한 결론")]),
]


def self_check():
    """견본 원고에서 걸리는 줄이 기대와 같은지 본다. 규칙을 고친 뒤 돌린다."""
    bad = 0
    for i, (lines, want) in enumerate(SAMPLES, 1):
        got = [(no, name) for no, name, *_ in check([l + "\n" for l in lines])]
        if got != want:
            bad += 1
            print(f"견본 {i}: 기대 {want}, 실제 {got}")
    print(f"견본 {len(SAMPLES)}개 중 {bad}개 다름" if bad else f"견본 {len(SAMPLES)}개 모두 맞음")
    return 1 if bad else 0


def main():
    if sys.argv[1:] == ["--check"]:
        return self_check()
    p = argparse.ArgumentParser(description="원고에서 agent 말투 버릇을 찾는다. --check 는 견본으로 규칙을 확인한다")
    p.add_argument("path", help="검사할 원고 파일 (Markdown 또는 Notion-flavored Markdown)")
    args = p.parse_args()
    try:
        with open(args.path, encoding="utf-8") as f:
            lines = f.readlines()
    except OSError as e:
        print(f"원고를 읽지 못했다: {e}", file=sys.stderr)
        return 2
    hits = check(lines)
    for no, name, found, fix, line in hits:
        print(f"{no}: [{name}] '{found}' → {fix}\n    {line[:120]}")
    print(f"걸린 줄 {len(hits)}개" if hits else "걸린 줄 없음")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
