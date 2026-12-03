"""Every pre-rendered room in one go: cameras, hall papers, booth, after-hours views.

Each script runs with its own fresh globals, in the order the art depends on.
Progress is written to blender/preview/render_everything.log.
"""
import time
import traceback

ROOT = r"C:\Users\antho\Desktop\FNAF Fangame\blender"
LOG = ROOT + r"\preview\render_everything.log"
NAMES = globals().get("NAMES", ("render_cams", "render_posters", "render_booth", "render_roam"))
done = {}
with open(LOG, "w") as log:
    for name in NAMES:
        t = time.time()
        log.write(f"{name} started {time.strftime('%H:%M:%S')}\n")
        log.flush()
        scope = {"__name__": "__main__"}
        try:
            with open(ROOT + rf"\{name}.py", encoding="utf8") as f:
                exec(compile(f.read(), name, "exec"), scope)
        except Exception:
            log.write(f"{name} FAILED\n{traceback.format_exc()}ALL DONE\n")
            raise
        done[name] = [scope.get("result", {}).get("images", scope.get("count")), round(time.time() - t)]
        log.write(f"{name} done in {done[name][1]} s\n")
        log.flush()
    log.write("ALL DONE\n")
result = done
