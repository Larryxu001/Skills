#!/usr/bin/env python3
"""吃 JSON 生成单文件交互式图表 HTML（流程图/思维导图/组织图/关系图）。

用法:
  python3 make_diagram.py input.json [-o out.html] [--template path]
输入 JSON: {"title": "...", "type": "flowchart|mindmap|org|graph",
            "theme": "dots|white|grid|warm|blueprint|dark",                # 可选,默认 dots
            "categories": {"键": {"label": "中文名", "bar": "#2563eb"}},   # 可选
            "nodes": [{"id": "1", "badge": "#1", "title": "...", "desc": "...", "owner": "标签",
                       "category": "任意分类名", "color": "#ff6600",        # badge标号/分类自由文本/色条任意RGB或rgba,可选
                       "fields": [{"label": "副标题", "value": "..."}],   # 动态自定义字段,可选任意名
                       "link": "https://...", "note": "备注",              # 可选,有则卡片展示
                       "x": 40, "y": 200}],                                # x/y 可选
            "edges": [{"from": "1", "to": "2", "label": "是",               # label 可选
                       "color": "#dc2626", "style": "solid|dashed|dotted", # 可选
                       "width": 2, "arrow": true}]}                        # 可选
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
        n["id"] = i; n.setdefault("title", "未命名节点")
        n.setdefault("badge", f"#{seq}")  # 标号按创建先后自动 #1、#2…，可手动改
        if not isinstance(n.get("fields"), list): n["fields"] = []
        n["fields"] = [{"label": str(f.get("label", "")), "value": str(f.get("value", ""))}
                       for f in n["fields"] if isinstance(f, dict)]
    idset = set(ids)
    edges = [e for e in edges if str(e.get("from")) in idset and str(e.get("to")) in idset]
    for e in edges:
        e["from"], e["to"] = str(e["from"]), str(e["to"])
        e.setdefault("id", f"e{e['from']}-{e['to']}")
    data["edges"] = edges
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
    print(f"已生成 {out}（{len(nodes)} 节点 / {len(edges)} 连线 / {len(html.encode())} 字节）")

if __name__ == "__main__":
    main()
