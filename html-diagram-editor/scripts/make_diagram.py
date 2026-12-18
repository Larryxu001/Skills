#!/usr/bin/env python3
"""吃 JSON 生成单文件交互式图表 HTML（流程图/思维导图/组织图/关系图）。

用法:
  python3 make_diagram.py input.json [-o out.html] [--template path]
输入 JSON: {"title": "...", "type": "flowchart|mindmap|org|graph",
            "theme": "dots|white|grid|warm|blueprint|dark",                # 可选,默认 dots
            "categories": {"键": {"label": "中文名", "bar": "#2563eb"}},   # 可选
            "nodes": [{"id": "1", "x": 40, "y": 200,                      # x/y 可选
                       "shape": "rect|rounded|square|diamond|circle|ellipse|hexagon",  # 可选,默认 rect
                       "w": 320, "h": 160,   # 可选节点宽高(拖拽画出/自定义尺寸),不给用形状默认
                       "fill": "#4472c4",    # 可选节点底色(整卡填充,深底自动浅字),不给默认白底
                       "props": [{"key": "title", "label": "标题", "type": "title", "value": "..."},
                                 {"label": "副标题", "type": "text", "value": "..."}]}],  # v5 统一属性数组
            # 旧格式仍兼容并自动迁移为 props: title/badge/desc/owner/category/color/link/note/fields
            "edges": [{"from": "1", "to": "2",                              # 无连线标签(旧 label 自动忽略)
                       "color": "#dc2626", "style": "solid|dashed|dotted", # 可选
                       "width": 2, "arrow": true}],                        # 可选
            "texts": [{"id": "t1", "text": "通过", "x": 360, "y": 180,      # 可选画布文字标注
                       "fontSize": 14, "color": "#1a1d21"}]}               # fontSize/color 可选
无坐标时自动布局: flowchart/org 按最长路径分层(左→右), mindmap 按树形(根在左),
graph 按分层; 已给坐标的节点保留原位(全给则不布局)。
"""
import argparse, json, sys
from collections import defaultdict, deque
from pathlib import Path

COL, ROW, X0 = 300, 175, 40

def layers(nodes, edges):
    """最长路径分层；有环时剩余节点按顺序追加层。"""
    ids = [str(n["id"]) for n in nodes]
    succ, indeg = defaultdict(list), {i: 0 for i in ids}
    for e in edges:
        f, t = str(e["from"]), str(e["to"])
        if f in indeg and t in indeg and f != t:
            succ[f].append(t); indeg[t] += 1
    layer = {i: 0 for i in ids}
    q, seen = deque([i for i in ids if indeg[i] == 0]), set()
    while q:
        u = q.popleft(); seen.add(u)
        for v in succ[u]:
            layer[v] = max(layer[v], layer[u] + 1)
            indeg[v] -= 1
            if indeg[v] == 0: q.append(v)
    rest = [i for i in ids if i not in seen]
    base = max(layer.values(), default=0) + 1
    for k, i in enumerate(rest): layer[i] = base + k
    return layer

def layout_flow(nodes, edges):
    layer = layers(nodes, edges)
    by = defaultdict(list)
    for n in nodes: by[layer[str(n["id"])]].append(n)
    tallest = max(len(v) for v in by.values())
    for lv, group in by.items():
        y0 = 60 + (tallest - len(group)) * ROW // 2
        for i, n in enumerate(group):
            n.setdefault("x", X0 + lv * COL); n.setdefault("y", y0 + i * ROW)

def layout_mindmap(nodes, edges):
    """树形: 根=无入边节点(多个则并排), 子节点纵向展开, 叶子等距。"""
    ids = [str(n["id"]) for n in nodes]
    children, has_parent = defaultdict(list), set()
    for e in edges:
        f, t = str(e["from"]), str(e["to"])
        if f in ids and t in ids and t not in has_parent and f != t:
            children[f].append(t); has_parent.add(t)
    by_id = {str(n["id"]): n for n in nodes}
    roots = [i for i in ids if i not in has_parent] or ids[:1]
    cursor = [60]
    def place(i, depth, seen):
        if i in seen: return cursor[0]
        seen = seen | {i}
        kids = [c for c in children[i] if c not in seen]
        if not kids:
            y = cursor[0]; cursor[0] += ROW
        else:
            ys = [place(c, depth + 1, seen) for c in kids]
            y = (ys[0] + ys[-1]) // 2
        by_id[i].setdefault("x", X0 + depth * COL); by_id[i].setdefault("y", y)
        return y
    for r in roots: place(r, 0, set())
    for n in nodes:  # 环/孤儿兜底
        n.setdefault("x", X0); n.setdefault("y", cursor[0]); cursor[0] += ROW

PROP_TYPES = {"title","badge","text","textarea","tag","category","color","link","note"}
_seq = [0]
def mk_prop(key, label, typ, value):
    _seq[0] += 1
    return {"id": f"p{_seq[0]}", "key": key or "custom", "label": label,
            "type": typ if typ in PROP_TYPES else "text",
            "value": "" if value is None else str(value)}
def legacy_to_props(n, seq):
    props = [mk_prop("color", "色条颜色", "color", n.get("color", "")),
             mk_prop("badge", "标号", "badge", n.get("badge") or f"#{seq}"),
             mk_prop("title", "标题", "title", n.get("title") or "未命名节点"),
             mk_prop("desc", "详细说明", "textarea", n.get("desc", "")),
             mk_prop("owner", "标签 / 负责人", "tag", n.get("owner", "")),
             mk_prop("category", "分类", "category", n.get("category", ""))]
    for f in n.get("fields") or []:
        if isinstance(f, dict):
            props.append(mk_prop("custom", str(f.get("label") or "字段"), "text", f.get("value", "")))
    props.append(mk_prop("link", "链接", "link", n.get("link", "")))
    props.append(mk_prop("note", "备注", "note", n.get("note", "")))
    return props
def normalize_fill(n):
    """节点底色 fill：#RRGGBB/rgba 保留；也可写在 props 的 fill 属性里，提取到顶层。"""
    import re
    if isinstance(n.get("props"), list):
        rest=[]
        for pr in n["props"]:
            if isinstance(pr,dict) and (pr.get("type")=="fill" or pr.get("key")=="fill"):
                if not n.get("fill") and pr.get("value"): n["fill"]=pr["value"]
            else: rest.append(pr)
        n["props"]=rest
    f=str(n.get("fill") or "").strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}",f): n["fill"]=f.lower()
    elif re.fullmatch(r"rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*(?:,\s*[\d.]+\s*)?\)",f): n["fill"]=f
    else: n.pop("fill",None)

def normalize_props(n, seq):
    """v5: 统一 props 数组；旧固定字段+fields 自动迁移。"""
    if isinstance(n.get("props"), list) and n["props"]:
        n["props"] = [mk_prop(pr.get("key"), str(pr.get("label") or pr.get("type") or "属性"),
                              pr.get("type"), pr.get("value", ""))
                      if not pr.get("id") else
                      {"id": pr["id"], "key": pr.get("key") or "custom",
                       "label": str(pr.get("label") or "属性"),
                       "type": pr.get("type") if pr.get("type") in PROP_TYPES else "text",
                       "value": "" if pr.get("value") is None else str(pr.get("value"))}
                      for pr in n["props"] if isinstance(pr, dict)]
    else:
        n["props"] = legacy_to_props(n, seq)
    for k in ("title","badge","desc","owner","category","color","link","note","fields"):
        n.pop(k, None)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input"); ap.add_argument("-o", "--output")
    ap.add_argument("--template", default=str(Path(__file__).resolve().parent.parent / "templates" / "diagram.html"))
    a = ap.parse_args()
    data = json.loads(Path(a.input).read_text(encoding="utf-8"))
    nodes, edges = data.get("nodes", []), data.get("edges", [])
    if not nodes: sys.exit("错误: nodes 为空")
    ids = [str(n.get("id", i + 1)) for i, n in enumerate(nodes)]
    if len(set(ids)) != len(ids): sys.exit("错误: 节点 id 重复")
    for seq, (n, i) in enumerate(zip(nodes, ids), 1):
        n["id"] = i
        if n.get("shape") not in ("rect","rounded","square","diamond","circle","ellipse","hexagon"):
            n["shape"] = "rect"
        for k in ("w", "h"):  # 自定义宽高:正数保留取整,无效删除走形状默认
            try:
                v = round(float(n[k]))
                if v > 0: n[k] = v
                else: n.pop(k, None)
            except (KeyError, TypeError, ValueError):
                n.pop(k, None)
        normalize_fill(n)       # 节点底色 fill(可选,默认白底)
        normalize_props(n, seq)  # 统一 props；标号默认按创建先后自动 #1、#2…
    idset = set(ids)
    edges = [e for e in edges if str(e.get("from")) in idset and str(e.get("to")) in idset]
    for e in edges:
        e["from"], e["to"] = str(e["from"]), str(e["to"])
        e.setdefault("id", f"e{e['from']}-{e['to']}")
        e.pop("label", None)  # 连线标签已取消，旧数据忽略；标注改用 texts
    data["edges"] = edges
    texts, seen_t = [], set()
    for i, t in enumerate(data.get("texts") or [], 1):
        if not isinstance(t, dict) or not str(t.get("text") or "").strip():
            continue
        tid = str(t.get("id") or f"t{i}")
        if tid in seen_t: tid = f"t{i}-{len(seen_t)}"
        seen_t.add(tid)
        item = {"id": tid, "text": str(t["text"]),
                "x": round(float(t.get("x") or 0)), "y": round(float(t.get("y") or 0))}
        try:
            if float(t.get("fontSize") or 0) > 0: item["fontSize"] = round(float(t["fontSize"]))
        except (TypeError, ValueError): pass
        import re as _re
        if _re.fullmatch(r"#[0-9a-fA-F]{6}", str(t.get("color") or "")):
            item["color"] = str(t["color"]).lower()
        texts.append(item)
    data["texts"] = texts
    data.setdefault("title", "交互式图表"); data.setdefault("type", "flowchart")
    if data.get("theme") not in ("dots","white","grid","warm","blueprint","dark"): data["theme"]="dots"
    if not all("x" in n and "y" in n for n in nodes):
        (layout_mindmap if data["type"] == "mindmap" else layout_flow)(nodes, edges)
    tpl = Path(a.template).read_text(encoding="utf-8")
    marker = "/*__DIAGRAM_DATA__*/"
    if marker not in tpl: sys.exit("错误: 模板缺 DIAGRAM_DATA 占位符")
    head, rest = tpl.split(marker, 1)
    _, tail = rest.split(";", 1)
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = head + payload + ";" + tail
    out = Path(a.output) if a.output else Path(a.input).with_suffix(".html")
    out.write_text(html, encoding="utf-8")
    print(f"已生成 {out}（{len(nodes)} 节点 / {len(edges)} 连线 / {len(texts)} 文字 / {len(html.encode())} 字节）")

if __name__ == "__main__":
    main()
