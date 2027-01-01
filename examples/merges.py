"""Write an offline, interactive walkthrough of a single HSV hierarchy."""

import json
from pathlib import Path

import numpy as np

from selective_search.structure import HierarchicalGrouping
from selective_search.util import oversegmentation, switch_color_space


def scene():
    image = np.full((96, 144, 3), [238, 243, 251], dtype=np.uint8)
    image[16:72, 20:62] = [31, 94, 210]
    image[34:82, 84:124] = [243, 142, 42]
    return image


def boundaries(labels):
    # Each adjacent pair with different labels contributes one SVG edge.
    y, x = np.nonzero(labels[:, 1:] != labels[:, :-1])
    vertical = ''.join(f'M{i + 1} {j}v1' for j, i in zip(y, x))
    y, x = np.nonzero(labels[1:] != labels[:-1])
    return vertical + ''.join(f'M{i} {j + 1}h1' for j, i in zip(y, x))


def trace(image):
    hsv = switch_color_space(image, 'HSV')
    grouping = HierarchicalGrouping(hsv, oversegmentation(hsv, 100), 'CTSF')
    grouping.build_regions()
    grouping.build_region_pairs()
    steps = [{'regions': len(grouping.labels), 'edges': boundaries(grouping.img_seg)}]
    while not grouping.is_empty():
        i, j = grouping.get_highest_similarity()
        score = float(grouping.s[i, j])
        grouping.merge_region(i, j)
        grouping.remove_similarities(i, j)
        grouping.calculate_similarity_for_new_region()
        merged = grouping.labels[-1]
        steps.append({
            'regions': len(grouping.labels), 'edges': boundaries(grouping.img_seg),
            'pair': [i, j], 'merged': merged, 'score': score,
            'box': grouping.regions[merged]['box'],
        })
    boxes = [r['box'] for r in reversed(grouping.regions.values())]
    return steps, list(dict.fromkeys(boxes))


def render(steps):
    return """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Selective Search · Region merges</title>
<style>
body{background:#f5f7fa;color:#14223e;font:16px/1.5 system-ui;margin:3vh auto;padding:0 5%;max-width:680px}
h1{font-size:clamp(24px,5vw,36px);margin:0}p{margin:.55em 0}
svg{display:block;width:100%;max-height:52vh;margin:1em 0}
nav{display:flex;align-items:center;gap:12px}input{flex:1;min-width:40px;accent-color:#115d48}
button{border:0;border-radius:6px;background:#115d48;color:white;padding:10px 14px;font:inherit}
button:disabled{background:#556779}output{display:block;margin-top:14px;font-variant-numeric:tabular-nums}
</style>
<h1>Selective Search · 区域合并</h1>
<p>Dark lines show region boundaries. Green outlines the latest merged box.</p>
<p lang="zh">深色线表示区域边界，绿色框表示最新合并区域的外接框。相似度用于选择下一对区域。</p>
<svg viewBox="-2 -2 148 100" role="img" aria-label="Two shapes with segmentation boundaries">
<rect width="144" height="96" fill="#eef3fb"/>
<rect x="20" y="16" width="42" height="56" fill="#1f5ed2"/>
<rect x="84" y="34" width="40" height="48" fill="#f38e2a"/>
<path id="edges" stroke="#14223e" stroke-width=".32" fill="none"/>
<rect id="box" stroke="#008451" stroke-width=".95" fill="none"/>
</svg>
<nav><button id="prev">← Back</button>
<input id="step" type="range" min="0" value="0" aria-label="Merge step">
<button id="next">Next →</button></nav>
<output id="status" aria-live="polite"></output>
<script>
const frames = """ + json.dumps(steps, separators=(',', ':')) + """;
const byId = id => document.getElementById(id);
const slider = byId('step'), box = byId('box');
slider.max = frames.length - 1;
function show(i) {
  const frame = frames[i];
  byId('prev').disabled = i === 0;
  byId('next').disabled = i === frames.length - 1;
  byId('edges').setAttribute('d', frame.edges);
  const [x, y, right, bottom] = frame.box || [0, 0, 0, 0];
  box.setAttribute('x', x);
  box.setAttribute('y', y);
  box.setAttribute('width', right - x);
  box.setAttribute('height', bottom - y);
  byId('status').textContent = `Step ${i}/${slider.max} · ${frame.regions} regions` +
    (i ? ` · ${frame.pair.join(' + ')} → ${frame.merged} · CTSF ${frame.score.toFixed(4)} · (${frame.box.join(', ')})` : '');
}
slider.oninput = () => show(+slider.value);
byId('prev').onclick = () => { slider.stepDown(); show(+slider.value); };
byId('next').onclick = () => { slider.stepUp(); show(+slider.value); };
show(0);
</script></html>"""


if __name__ == '__main__':
    steps, boxes = trace(scene())
    Path('merges.html').write_text(render(steps), encoding='utf-8')
    print(f"merges.html · {len(steps) - 1} merges · {len(boxes)} distinct proposals")
