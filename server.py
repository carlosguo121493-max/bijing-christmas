import os, json, time, threading, random
from flask import Flask, request, jsonify, send_from_directory

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, 'data', 'messages.json')
GIFTS = os.path.join(BASE, 'data', 'gifts.json')
os.makedirs(os.path.dirname(DATA), exist_ok=True)

DEFAULT = [
    {
        'id': 1,
        'name': '写给你的人',
        'message': '把这份贺卡传下去吧，等它被大家写满的时候，就是今年最好的礼物。',
        'pen': 'ink',
        'sticker': 'snow',
        'likes': 0,
        'ts': int(time.time()),
        'seed': True
    }
]
if not os.path.exists(DATA):
    with open(DATA, 'w', encoding='utf-8') as f:
        json.dump(DEFAULT, f, ensure_ascii=False, indent=2)

# 摘自蓝狮子《觉察之道》公开书摘与读者划线（四川文艺出版社，2025）
QUOTES = [
    {'text': '觉察，是知道此刻的正在发生。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '当你看见山，你已在山之外；当你看见河，你已在河之外；当你看见情绪，你已在情绪之外。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '觉察是一扇门，打开它，你会体验到一个全新的世界。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '不是控制念头，不是消灭念头，也不跟随念头，而是看见念头，知道念头，就像天空看着云卷云舒，就像大地看着万物生长。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '一旦看见情绪的本质，你就有了选择的自由。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '回到当下，感知所有的发生，不评判，不跟随，只是知道。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '能看见，才自由。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '修行不是某一刻，而是每一刻。生活与修行并不冲突，生活即道场。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '修行，让人越来越简单。觉察，就是让人变得简单的方法。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '征服世界，是英雄，而征服自己，是修行。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '生活还是以前的生活，但你看见的世界已经不一样了，你体验到的生活也不一样了。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '大道至简，真正强大的东西，都不会很复杂。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '我们走向彼岸的每一步，实际上都是到达彼岸本身。', 'source': '《觉察之道》自序 引 铃木俊隆'},
    {'text': '生命只发生在此时此刻。过去和未来，只是此刻脑海中的念头。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '放下不是放弃，而是不再抗拒事实真相。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '你无法阻止波浪，但你可以学会冲浪——无法阻止情绪和思绪的发生，但可以通过觉察与之和平共处。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '情绪只是经过你身体的能量，你不是情绪本身，你是觉察情绪的那个存在。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '真正的力量不在反应中，而在回应前的那个停顿里。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '看、盯、挖、改：看清情绪的本质，盯住情绪的表现，挖掘执着的根源，改变反应的模式。', 'source': '《觉察之道》· 蓝狮子'},
    {'text': '觉察很简单，简单到你不用学，因为你本来就会。', 'source': '《觉察之道》· 蓝狮子'},
]

RIBBONS = ['red', 'pine', 'cream', 'silver']
lock = threading.Lock()
last_submit = {}


def load(path, fallback):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return fallback


def save(path, items):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def is_seed_message(m):
    """开场引导留言不参与礼物抽取，避免大家反复抽到同一句。"""
    return bool(m.get('seed')) or (m.get('id') == 1 and m.get('name') == '写给你的人')


def load_msgs():
    items = load(DATA, list(DEFAULT))
    for it in items:
        if is_seed_message(it):
            it['seed'] = True
    return items


def load_gifts():
    return load(GIFTS, [])


def make_box(bid, kind, content):
    return {
        'id': bid,
        'ribbon': RIBBONS[(bid - 1) % len(RIBBONS)],
        'kind': kind,
        'content': content,
        'takenBy': None,
        'takenToken': None,
        'takenAt': None
    }


def top_up(boxes, msgs):
    """把同学的新留言装进礼盒，并保证树下的礼物始终充足。"""
    seed_ids = {m['id'] for m in msgs if is_seed_message(m)}
    # 清掉历史遗留的开场引导礼盒
    boxes = [b for b in boxes if not (b.get('kind') == 'note' and b.get('content', {}).get('msgId') in seed_ids)]
    used_notes = {b['content'].get('msgId') for b in boxes if b['kind'] == 'note'}
    used_quotes = [b['content'].get('text') for b in boxes if b['kind'] == 'quote']
    bid = max([b['id'] for b in boxes], default=0) + 1
    # 同学的留言优先入盒
    for m in msgs:
        if is_seed_message(m):
            continue
        if m.get('id') not in used_notes and bid < 80:
            boxes.append(make_box(bid, 'note', {
                'msgId': m['id'], 'name': m['name'], 'message': m['message'],
                'pen': m.get('pen', 'ink'), 'sticker': m.get('sticker', 'snow')
            }))
            used_notes.add(m['id'])
            bid += 1
    # 保证至少 12 份未拆的礼物
    free = sum(1 for b in boxes if not b.get('takenToken'))
    pool = [q for q in QUOTES if q['text'] not in used_quotes] or QUOTES
    random.shuffle(pool)
    i = 0
    while free < 16 and len(boxes) < 60:
        boxes.append(make_box(bid, 'quote', dict(pool[i % len(pool)])))
        bid += 1
        free += 1
        i += 1
    save(GIFTS, boxes)
    return boxes


def public_box(b, token):
    taken = bool(b.get('takenToken'))
    mine = taken and token and b['takenToken'] == token
    d = {
        'id': b['id'], 'ribbon': b['ribbon'], 'kind': b['kind'],
        'taken': taken, 'mine': bool(mine),
        'takenBy': b.get('takenBy') if taken else None,
        'takenAt': b.get('takenAt') if taken else None
    }
    if mine:
        d['content'] = b['content']
    return d


app = Flask(__name__)


@app.route('/')
def index():
    return send_from_directory(BASE, 'index.html')


@app.route('/vendor/<path:filename>')
def vendor_file(filename):
    resp = send_from_directory(os.path.join(BASE, 'vendor'), filename)
    if filename.endswith('.wasm'):
        resp.mimetype = 'application/wasm'
    elif filename.endswith(('.js', '.mjs')):
        resp.mimetype = 'text/javascript'
    resp.headers['Cache-Control'] = 'public, max-age=604800'
    return resp


@app.route('/api/messages', methods=['GET'])
def get_messages():
    with lock:
        return jsonify({'messages': load_msgs()})


@app.route('/api/messages', methods=['POST'])
def add_message():
    ip = request.remote_addr or 'unknown'
    now = time.time()
    with lock:
        if now - last_submit.get(ip, 0) < 3:
            return jsonify({'error': '写得太快啦，歇三秒再签～'}), 429
        last_submit[ip] = now
        body = request.get_json(silent=True) or {}
        name = str(body.get('name', '')).strip()[:16]
        message = str(body.get('message', '')).strip()[:120]
        pen = body.get('pen') if body.get('pen') in ('ink', 'red', 'pine', 'gold') else 'ink'
        sticker = body.get('sticker') if body.get('sticker') in ('snow', 'bell', 'holly', 'star') else 'snow'
        if not name or not message:
            return jsonify({'error': '昵称和留言都要写一点哦'}), 400
        items = load_msgs()
        item = {
            'id': int(time.time() * 1000),
            'name': name,
            'message': message,
            'pen': pen,
            'sticker': sticker,
            'likes': 0,
            'ts': int(now)
        }
        items.append(item)
        save(DATA, items)
        top_up(load_gifts(), items)
        return jsonify({'ok': True, 'message': item}), 201


@app.route('/api/messages/<int:mid>/like', methods=['POST'])
def like_message(mid):
    with lock:
        items = load_msgs()
        for it in items:
            if it.get('id') == mid:
                it['likes'] = int(it.get('likes', 0)) + 1
                save(DATA, items)
                return jsonify({'ok': True, 'likes': it['likes']})
    return jsonify({'error': 'not found'}), 404


@app.route('/api/gifts', methods=['GET'])
def get_gifts():
    token = str(request.args.get('token', '')).strip()[:64]
    with lock:
        boxes = top_up(load_gifts(), load_msgs())
        mine = next((public_box(b, token) for b in boxes if token and b.get('takenToken') == token), None)
        return jsonify({
            'boxes': [public_box(b, token) for b in boxes],
            'mine': mine,
            'free': sum(1 for b in boxes if not b.get('takenToken'))
        })


@app.route('/api/gifts/draw', methods=['POST'])
def draw_gift():
    ip = request.remote_addr or 'unknown'
    now = time.time()
    with lock:
        if now - last_submit.get('draw:' + ip, 0) < 1.2:
            return jsonify({'error': '手慢一点，让丝带慢慢解开～'}), 429
        last_submit['draw:' + ip] = now
        body = request.get_json(silent=True) or {}
        token = str(body.get('token', '')).strip()[:64]
        name = str(body.get('name', '')).strip()[:16] or '一位同学'
        bid = body.get('boxId')
        if not token:
            return jsonify({'error': '缺少身份标识'}), 400
        boxes = load_gifts()
        # 每人只取一份：已经取过就幂等返回自己的那份
        for b in boxes:
            if b.get('takenToken') == token:
                return jsonify({'ok': True, 'already': True, 'gift': public_box(b, token)})
        target = next((b for b in boxes if b['id'] == bid), None)
        if not target:
            return jsonify({'error': '这只礼物不在树下'}), 404
        if target.get('takenToken'):
            return jsonify({'error': '这份已经被别的同学取走啦，换一只吧'}), 409
        target['takenBy'] = name
        target['takenToken'] = token
        target['takenAt'] = int(now)
        save(GIFTS, boxes)
        return jsonify({'ok': True, 'already': False, 'gift': public_box(target, token)})


@app.route('/api/export', methods=['GET'])
def export_messages():
    with lock:
        return jsonify({'messages': load_msgs()})


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
