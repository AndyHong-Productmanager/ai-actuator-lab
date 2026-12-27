"""블렌더 안에서 도는 쪽. 블렌더의 스크립팅 탭에 붙여 넣고 실행한다. 정해 둔 명령만 받는다."""
import bpy, json, os, queue, socket, tempfile, threading

jobs = queue.Queue()

def list_objects():
    return [{"이름": o.name, "위치": [round(v, 2) for v in o.location]} for o in bpy.data.objects]

def add_row(count, gap, start=0):
    if not (1 <= count <= 200 and 0.1 <= gap <= 100): raise ValueError("개수는 1~200, 간격은 0.1~100 사이여야 합니다")
    for i in range(count):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(start + i * gap, 0, 0.5))
    return f"상자 {count}개를 {start}부터 {gap} 간격으로 세웠습니다."

def add_bars(labels, values):
    if not (len(labels) == len(values) <= 20) or not all(0 <= v <= 1000 for v in values): raise ValueError("이름과 값의 개수가 같아야 하고, 20개 이하, 0~1000 사이여야 합니다")
    for i, (name, v) in enumerate(zip(labels, values)):
        h = max(v, 0.05)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 2, 0, h / 2)); bar = bpy.context.object
        bar.scale.z = h; bar.name = f"막대_{name}"
    return f"막대 {len(values)}개를 세웠습니다."

def look():
    path = os.path.join(tempfile.gettempdir(), "blender_look.png")
    win = bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    region = next(r for r in area.regions if r.type == "WINDOW")
    scene = bpy.context.scene; old = scene.render.filepath
    scene.render.filepath = path                   # 3D 화면만 사진으로 뽑는다
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.view3d.view_all()
        bpy.context.view_layer.update()
        bpy.ops.render.opengl(write_still=True, view_context=True)
    scene.render.filepath = old
    return path

COMMANDS = {"list_objects": list_objects, "add_row": add_row, "add_bars": add_bars, "look": look}

def work():                                        # 블렌더가 0.1초마다 직접 부른다
    while not jobs.empty():
        req, box = jobs.get()
        try: box.put({"ok": COMMANDS[req["cmd"]](**req.get("args", {}))})
        except Exception as e: box.put({"error": f"{type(e).__name__}: {e}"})
    return 0.1

def listen():                                      # 다른 줄기에서 요청만 받아 줄을 세운다
    with socket.create_server(("127.0.0.1", 9877)) as s:
        while True:
            c, _ = s.accept()
            with c:
                try:
                    c.settimeout(5); req = json.loads(c.makefile("r", encoding="utf-8").readline())
                    box = queue.Queue(); jobs.put((req, box)); c.settimeout(30)
                    c.sendall((json.dumps(box.get(timeout=25), ensure_ascii=False) + "\n").encode())
                except Exception as e: print("요청 실패:", e)

threading.Thread(target=listen, daemon=True).start()
bpy.app.timers.register(work, persistent=True)
print("블렌더 쪽 준비 끝")
