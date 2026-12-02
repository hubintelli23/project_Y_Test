#!/usr/bin/env python3
"""사전 테스트 버전(demo/) 을 만듭니다. 프롤로그 + 공통 챕터 1~2 + 자유시간 1·2 까지만 플레이되고 '체험판은 여기까지' 화면으로 끝납니다.
 - 본 게임 파일은 건드리지 않고 demo/ 폴더에 따로 만듭니다 (demo/ 폴더만 올리면 단독으로 동작)
 - 저장 데이터 이름이 달라서 본 게임의 저장·세이브와 섞이지 않습니다
 - 테스트 모드·엔딩 도감·후일담·CG 회상·공통 루트 건너뛰기는 숨김
 사용: python3 tools/build_demo.py   (원고·순서도를 고친 뒤 다시 실행하면 demo/ 가 새로 만들어집니다)"""
import csv, os, re, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, 'demo')
KEEP_CH = {'prologue', 'ch1', 'ch2'}                                        # 포함할 공통 루트 chapter_id
KEEP_NODES = {'START', 'TITLE', 'FT_1', 'FT_2', 'DEMO_END'} | {f'{p}_EP{k}' for p in ('PROLOGUE', 'CH1', 'CH2') for k in range(1, 7)}
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
def wr(p, rows, fields):
    with open(p, 'w', encoding='utf-8-sig', newline='') as fp:
        w = csv.DictWriter(fp, fieldnames=fields, lineterminator='\r\n'); w.writeheader(); w.writerows(rows)
if os.path.isdir(D): shutil.rmtree(D)
for d in ('flow', 'story', 'img', 'chars', 'bgm', 'tools'): os.makedirs(os.path.join(D, d))
# --- 순서도: 필요한 노드·연결만, 끝에 DEMO_END ---
for f in os.listdir(os.path.join(ROOT, 'flow')): shutil.copy(os.path.join(ROOT, 'flow', f), os.path.join(D, 'flow', f))
nodes = rd(os.path.join(ROOT, 'flow', 'flow_nodes.csv')); nf = list(nodes[0].keys())
nodes = [n for n in nodes if n['node_id'] in KEEP_NODES - {'DEMO_END'}]
nodes.append({**{c: '' for c in nf}, 'node_id': 'DEMO_END', 'type': 'scene', 'group': 'COMMON', 'title': '사전 테스트 버전은 여기까지', 'script_id': 'DEMO_END'})
edges = rd(os.path.join(ROOT, 'flow', 'flow_edges.csv')); ef = list(edges[0].keys())
edges = [e for e in edges if e['from_id'] in KEEP_NODES and e['to_id'] in KEEP_NODES]                    # 원래 연결 중 둘 다 포함된 것만
edges = [e for e in edges if not (e['from_id'] == 'FT_2')]
blank = lambda **kw: {**{c: '' for c in ef}, 'kind': 'next', **kw}
edges += [blank(from_id='PROLOGUE_EP6', to_id='CH1_EP1'), blank(from_id='FT_2', to_id='DEMO_END'), blank(from_id='DEMO_END', to_id='TITLE')]
wr(os.path.join(D, 'flow', 'flow_nodes.csv'), nodes, nf); wr(os.path.join(D, 'flow', 'flow_edges.csv'), edges, ef)
assets = rd(os.path.join(ROOT, 'flow', 'flow_assets.csv')); af = list(assets[0].keys())
assets = [a for a in assets if re.match(r'(prologue|ch1|ch2)_ep\d', a['node_id'])]
wr(os.path.join(D, 'flow', 'flow_assets.csv'), assets, af)
# --- 원고: 프롤로그·챕터 1~2 + 마지막 안내 ---
rows = rd(os.path.join(ROOT, 'story', 'project_y_common_route.csv')); sf = list(rows[0].keys())
rows = [r for r in rows if r['chapter_id'] in KEEP_CH]
end = ['사전 테스트 버전은 여기까지입니다.', '프롤로그와 챕터 1~2, 그리고 자유시간 시스템을 플레이해 주셨어요.', '이후 이야기는 정식 버전에서 이어집니다. 플레이해 주셔서 감사합니다.']
for i, t in enumerate(end, 1):
    rows.append({**{c: '' for c in sf}, 'chapter_id': 'demo_end', 'chapter_title': '사전 테스트 버전은 여기까지', 'episode_no': '1', 'episode_title': '체험판 종료', 'node_id': f'demo_end_ep1_{i:04d}', 'type': 'narration', 'text': t, 'break_before': 'TRUE' if i == 1 else ''})
wr(os.path.join(D, 'story', 'project_y_common_route.csv'), rows, sf)
# --- index.html: 체험판용 수정 ---
s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, a[:60]; s = s.replace(a, b, 1)
s = s.replace("'projectY.", "'projectY.demo.")                                                                   # 저장 이름 분리
rep("const DEMO = false;", "const DEMO = true;")                                                           # 사전 테스트 버전: 테스트 모드 사용 불가, 개발 중 경고창 없음
rep("async function discoverStoryFiles(){", "async function discoverStoryFiles(){ return ['story/project_y_common_route.csv']; }   // 체험판은 파일 목록을 고정\nasync function _discoverStoryFilesUnused(){")
s = re.sub(r"const APP_VERSION='([^']*)'", lambda m: f"const APP_VERSION='{m.group(1)} · 사전 테스트'", s, count=1)
rep("<title>우리들의 시간 · Project Y</title>", "<title>우리들의 시간 · 사전 테스트 버전</title>")
rep('<div class="en">Project Y</div>', '<div class="en">Project Y · 사전 테스트 버전</div>')
rep("</style>", "#bGal,#bDlc,#bCg,#bCSkip,#bDevJump,#bDemo{display:none!important}   /* 사전 테스트 버전: 체험 범위 밖 메뉴 숨김 */\n</style>")
# 1) 원고를 index.html 안에도 내장: story 폴더를 못 읽는 환경(파일만 따로 올린 경우 등)에서도 이야기가 나옵니다
import json
story_txt = open(os.path.join(D, 'story', 'project_y_common_route.csv'), encoding='utf-8-sig').read()
rep("const DEMO = true;", "const DEMO = true;\nconst STORY_EMBED = {'story/project_y_common_route.csv': " + json.dumps(story_txt, ensure_ascii=False) + "};   // 사전 테스트 원고 내장본(폴더를 못 읽을 때 사용)")
# 2) 배경·캐릭터·BGM 폴더 자동 선택: demo/ 안에 있으면 그것을, 없으면 한 단계 위(본 게임) 폴더를 씁니다
first_char = sorted(os.listdir(os.path.join(ROOT, 'chars')))[0]
rep("const IMG_DIR = 'img/', CHAR_DIR = 'chars/', CG_DIR = 'cg/', BGM_DIR = 'bgm/';", """let IMG_DIR = 'img/', CHAR_DIR = 'chars/', CG_DIR = 'cg/', BGM_DIR = 'bgm/';
(function(){   // 사전 테스트 버전: demo/ 안에 파일이 없으면 상위 폴더(본 게임)의 img · chars · bgm 을 사용
  const has=u=>{ try{ const x=new XMLHttpRequest(); x.open('HEAD',u,false); x.send(); return x.status>=200&&x.status<400; }catch(e){ return false; } };
  if(!has(IMG_DIR+'bg_cafe.webp') && has('../img/bg_cafe.webp')) IMG_DIR='../img/';
  if(!has(CHAR_DIR+'%s') && has('../chars/%s')) CHAR_DIR='../chars/';
  if(!has(BGM_DIR+'bgm_title.mp3') && has('../bgm/bgm_title.mp3')) BGM_DIR='../bgm/';
  CG_DIR='../cg/';
})();""" % (first_char, first_char))
rep("tryBg([IMG_DIR+TITLE_BG, TITLE_BG]);", "tryBg([IMG_DIR+TITLE_BG, TITLE_BG, '../img/'+TITLE_BG, '../'+TITLE_BG]);")
# 3) 타이틀 안내 문구
rep('<div class="en">Project Y · 사전 테스트 버전</div>', '<div class="en">Project Y</div>\n    <div class="demo-note">이 버전은 사전 플레이 테스트 버전입니다</div>')
rep("</style>", ".demo-note{display:inline-block;margin-top:16px;padding:8px 12px;border:1px solid var(--hair2);border-radius:var(--r);font-size:13px;color:var(--silver)}\n</style>")
open(os.path.join(D, 'index.html'), 'w', encoding='utf-8').write(s)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'embed_flow.py'), D], check=True)
# --- 에셋: 이미지·캐릭터는 전부, BGM 은 쓰이는 곡만 ---
for d in ('img', 'chars'):
    for f in os.listdir(os.path.join(ROOT, d)): shutil.copy(os.path.join(ROOT, d, f), os.path.join(D, d, f))
for f in ('bg_title.webp',):
    if os.path.exists(os.path.join(ROOT, f)): shutil.copy(os.path.join(ROOT, f), os.path.join(D, f))
txt = ''.join(open(os.path.join(D, 'flow', f), encoding='utf-8-sig').read() for f in ('flow_assets.csv', 'flow_freetime.csv', 'flow_actions.csv'))   # 실제로 재생되는 곡만
want = set(re.findall(r'[A-Za-z0-9_]+\.mp3', txt)) | {'bgm_title.mp3'}; got = []
for f in sorted(want):
    p = os.path.join(ROOT, 'bgm', f)
    if os.path.exists(p): shutil.copy(p, os.path.join(D, 'bgm', f)); got.append(f)
shutil.copy(os.path.join(ROOT, 'tools', 'embed_flow.py'), os.path.join(D, 'tools', 'embed_flow.py'))
size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(D) for f in fs)
print(f'demo/ 완료 — 노드 {len(nodes)} · 연결 {len(edges)} · 원고 {len(rows)}줄 · BGM {len(got)}곡 · 총 {size/1e6:.0f}MB')
