"""Persistencia gratis: espelha promo_agg/data/ numa branch 'state' do proprio repo GitHub.
Render free tem filesystem efemero; no boot restauramos de la, e a cada 60s (se mudou) gravamos de volta.
Env: GH_STATE_KEY (chave privada de deploy, texto) ou GH_STATE_KEY_B64 (base64). Sem chave = no-op.
Opcional: GH_STATE_REPO (default git@github.com:maitetrindadesoares-hue/onsabots.git), GH_STATE_BRANCH (default state).
Um unico commit amendado + force push (historico nao cresce). Nao dispara deploy (sem auto-deploy)."""
import base64, filecmp, os, shutil, subprocess, threading, time

REPO = os.environ.get("GH_STATE_REPO", "git@github.com:maitetrindadesoares-hue/onsabots.git")
BRANCH = os.environ.get("GH_STATE_BRANCH", "state")
WORK = "/tmp/state_repo"
KEYFILE = "/tmp/gh_state_key"
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
_lock = threading.Lock()

def enabled():
    return bool(os.environ.get("GH_STATE_KEY") or os.environ.get("GH_STATE_KEY_B64"))

def _env():
    if not os.path.exists(KEYFILE):
        k = os.environ.get("GH_STATE_KEY")
        k = k.replace("\\n", "\n") if k else base64.b64decode(os.environ["GH_STATE_KEY_B64"]).decode()
        if not k.endswith("\n"):
            k += "\n"
        with open(KEYFILE, "w") as f:
            f.write(k)
        os.chmod(KEYFILE, 0o600)
    e = dict(os.environ)
    e["GIT_SSH_COMMAND"] = f"ssh -i {KEYFILE} -o StrictHostKeyChecking=no -o IdentitiesOnly=yes"
    return e

def _git(*a, check=True):
    return subprocess.run(["git", "-C", WORK, "-c", "user.name=onsabots", "-c", "user.email=onsabots@local", *a],
                          env=_env(), capture_output=True, text=True, timeout=90, check=check)

def restore():
    """Boot: clona a branch state e copia pra data/. Retorna n de arquivos restaurados."""
    if not enabled():
        print("state_sync: sem chave, persistencia desligada", flush=True)
        return 0
    shutil.rmtree(WORK, ignore_errors=True)
    r = subprocess.run(["git", "clone", "--depth", "1", "--branch", BRANCH, REPO, WORK], env=_env(),
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        print("state_sync: clone falhou (branch ainda nao existe?):", r.stderr.strip()[-200:], flush=True)
        os.makedirs(WORK, exist_ok=True)
        subprocess.run(["git", "init", "-q", "-b", BRANCH, WORK], check=True)
        subprocess.run(["git", "-C", WORK, "remote", "add", "origin", REPO], check=True)
        return 0
    os.makedirs(DATA_DIR, exist_ok=True)
    n = 0
    for name in os.listdir(WORK):
        if name.endswith((".json", ".txt")) and os.path.isfile(os.path.join(WORK, name)):
            shutil.copy(os.path.join(WORK, name), os.path.join(DATA_DIR, name)); n += 1
    print(f"state_sync: restaurados {n} arquivos da branch {BRANCH}", flush=True)
    return n

def push_if_changed():
    with _lock:
        changed = False
        if not os.path.isdir(DATA_DIR):
            return False
        for name in os.listdir(DATA_DIR):
            if not name.endswith((".json", ".txt")):
                continue
            src, dst = os.path.join(DATA_DIR, name), os.path.join(WORK, name)
            if not os.path.exists(dst) or not filecmp.cmp(src, dst, shallow=False):
                shutil.copy(src, dst); changed = True
        if not changed:
            return False
        _git("add", "-A")
        has_head = _git("rev-parse", "--verify", "HEAD", check=False).returncode == 0
        _git("commit", "-q", "--amend", "-m", "state", "--allow-empty") if has_head else _git("commit", "-q", "-m", "state")
        r = _git("push", "-q", "--force", "origin", f"HEAD:{BRANCH}", check=False)
        if r.returncode != 0:
            print("state_sync: push falhou:", r.stderr.strip()[-200:], flush=True)
            return False
        return True

def loop(interval=60):
    while True:
        time.sleep(interval)
        try:
            push_if_changed()
        except Exception as e:
            print("state_sync error:", e, flush=True)
