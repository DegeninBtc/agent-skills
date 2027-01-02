#!/usr/bin/env python3
"""推文草稿的文字检查。标准输入读一条，或用 --json 读字符串数组。

「必改」是发出去会出错的内容，退出码为 1。「留意」只提示堆砌，由作者判断。
字数请用 check-post.cjs。事实对不对，这里查不出来。
"""
import json
import re
import sys

MUST = {
    "占位符没填": r"\[(?:待[补核][^\]]*|工具|数字|金额|时间|结果|链接|名字|概念\d?|系统)\]|\bTODO\b|X{3,}|example\.com",
    "聊天残留": r"(?:^|\n)\s*(?:好的，|以下是|这是为你|希望(?:这|以上).{0,8}(?:帮助|有用))|如需(?:调整|修改)|需要我(?:继续|再)",
    "Markdown 不会显示": r"\*\*[^*\n]+\*\*|(?:^|\n)#{1,4} \S|\[[^\]\n]+\]\(https?://",
}
# 每组命中达到次数才提示。单独出现一次通常没问题。
NOTE = {
    "空泛夸奖": (2, r"质感拉满|细节拉满|直接拉满|天花板|封神|王炸|炸裂|震撼|惊艳|绝绝子|遥遥领先|杀疯|降维打击"),
    "意义拔高": (1, r"标志着|重新定义|见证了|彰显|折射出|新时代|未来可期|拭目以待|不可估量"),
    "套话": (1, r"值得(?:一看|关注|注意的是)|干货满满|建议收藏|话不多说|众所周知|赋能|不容错过|深度好文"),
    "「不是…而是…」": (2, r"不是[^。！？\n]{1,25}而是|与其说[^。！？\n]{1,25}不如说"),
    "破折号": (2, r"——|—(?!—)"),
    "感叹号": (5, r"[！!]"),
    "话题标签": (3, r"(?<!\S)#[^\s#]+"),
    "没有出处的转述": (1, r"业内(?:人士)?(?:认为|指出)|有专家|有人说|据说|网传"),
}
CLAIM = re.compile(r"实测|亲测|首个|首次|全网|唯一|第一(?![次视人眼版集个步条位])|实时|零(?:外部)?(?:素材|资产|贴图|代码)|"
                   r"(?:完全|全部|全)开源|可商用|一句(?:话|提示词)|一次(?:直出|生成)")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
CLOSING = re.compile(r"(?:你怎么看|你们怎么看|大家怎么看|你觉得呢|评论区(?:聊聊|见解|告诉我))[？?！!～~。]*\s*\Z")


def check(text):
    must = [name for name, pattern in MUST.items() if re.search(pattern, text)]
    note = []
    for name, (least, pattern) in NOTE.items():
        hits = re.findall(pattern, text)
        if len(hits) >= least:
            shown = "、".join(dict.fromkeys(h for h in hits if len(h) > 1))
            note.append(f"{name} {len(hits)} 处" + (f"（{shown[:40]}）" if shown else ""))
    if len(EMOJI.findall(text)) > 3:
        note.append("emoji 超过 3 个")
    if CLOSING.search(text.strip()):
        note.append("结尾提问太宽，改成具体选项或删掉")
    claims = list(dict.fromkeys(CLAIM.findall(text)))
    if claims:
        note.append("逐个核对出处：" + "、".join(claims))
    if re.search(r"评论区|首评", text):
        note.append("提到评论区，确认首评已写好")
    if not text.strip():
        must.append("正文为空")
    return {"必改": must, "留意": note}


def openings(posts):
    """同一批稿子的开头前四个字相同，读者会觉得在刷同一条。"""
    seen = {}
    for i, text in enumerate(posts, 1):
        head = re.sub(r"\W", "", text)[:4]
        if head:
            seen.setdefault(head, []).append(i)
    return [f"第 {'、'.join(map(str, ids))} 条开头都是「{head}」" for head, ids in seen.items() if len(ids) > 1]


def main(args):
    if args not in ([], ["--json"]):
        sys.exit("用法：python3 scripts/lint_copy.py [--json] < 草稿文件")
    raw = sys.stdin.read()
    try:
        posts = json.loads(raw) if args else [raw]
    except json.JSONDecodeError:
        sys.exit("--json 需要字符串数组，每条稿件占一个元素。")
    if not isinstance(posts, list) or not posts or any(not isinstance(p, str) for p in posts):
        sys.exit("--json 需要字符串数组，每条稿件占一个元素。")
    results = [{"稿件": i, **check(p)} for i, p in enumerate(posts, 1)]
    report = {"结果": results, "整批": openings(posts)} if args else results[0]
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return any(r["必改"] for r in results)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
