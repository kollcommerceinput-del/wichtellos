"""Nächtliche Aktualisierung der Amazon-Produktkarten (Marketing, Toni 08.12.: täglich 2:00 Uhr).
Seit 13.12. (wichtellos): täglich nur Preise (~15 Min.), volle Suche 1× pro Woche (~3 Std.) oder mit --voll.

Ablauf: frische Kopie (git worktree) vom Online-Stand origin/main → Preise über die Creators API holen
→ Seite bauen → prüfen → nur amazon-daten.json + website/ committen → push (GitHub Pages veröffentlicht).
Halbfertige, nicht committete Änderungen anderer Sitzungen im Haupt-Repo gehen so nie mit.
Zugangsdaten bleiben in marketing/creators-api.csv im Haupt-Repo (git-ignoriert).
Protokoll: G:\\wichtellos-amazon-nacht.log
Aufgabe in der Windows-Aufgabenplanung: „WichtelLos Amazon-Preise“ (täglich 02:00, weckt aus dem Standby).
"""
import shutil, subprocess, sys, traceback
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WT = REPO.parent / 'wichtellos-amazon-nacht'
LOG = REPO.parent / 'wichtellos-amazon-nacht.log'
# Die Aufgabe läuft seit 29.12. mit pythonw.exe (kein Fenster, das jemand schließen kann, Toni: ja).
# Unterprogramme laufen mit python.exe und OHNE_FENSTER, sonst blitzt für jeden git-Aufruf ein Fenster auf.
PY = str(Path(sys.executable).with_name('python.exe'))
OHNE_FENSTER = subprocess.CREATE_NO_WINDOW


def log(t):
    with LOG.open('a', encoding='utf-8') as f:
        f.write(f'{datetime.now():%d.%m.%Y %H:%M:%S}  {t}\n')


def run(cmd, cwd, ok_fehler=False):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace',
                       creationflags=OHNE_FENSTER)
    if r.returncode and not ok_fehler:
        raise RuntimeError(f'{" ".join(map(str, cmd))} → {r.returncode}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}')
    return r


def weg_mit_worktree():
    run(['git', 'worktree', 'remove', '--force', str(WT)], REPO, ok_fehler=True)
    if WT.exists():
        shutil.rmtree(WT, ignore_errors=True)
    run(['git', 'worktree', 'prune'], REPO, ok_fehler=True)


def pruefen(web):
    seiten = list(Path(web).rglob('index.html'))
    if len(seiten) < 50:
        raise RuntimeError(f'nur {len(seiten)} Seiten gebaut')
    karten = 0
    for p in seiten:
        s = p.read_text(encoding='utf-8')
        if 'http-equiv="refresh"' in s and p.stat().st_size < 2000:
            continue  # bewusste Weiterleitungsseite (z. B. finder-vorschau-q7m, geschenkfinder)
        if p.stat().st_size < 8000 or '</footer>' not in s:
            raise RuntimeError(f'Seite kaputt: {p}')
        karten += s.count('class="idea pk"')
    if karten < 500:
        raise RuntimeError(f'nur {karten} Produktkarten')
    return len(seiten), karten


def voll_faellig():
    """Volle Suche fällig? Ja, wenn --voll, Datei fehlt, Nacht 18.12. einmalig, sonst wenn die letzte volle Suche ≥ 6,5 Tage her ist.
    Ausverkaufte Produkte füllt seit 18.12. der tägliche Preislauf selbst nach (amazon_daten.py, Nachfüllen, Marketing)."""
    if '--voll' in sys.argv:
        return True
    if '--preise' in sys.argv:  # von Hand: nur Preise, volle Suche bleibt für die nächste Nacht fällig
        return False
    if datetime.now() < datetime(2026, 12, 18, 12):  # nur Nacht 18.12. einmal voll (Toni „ok heute auf jeden Fall“)
        return True
    f = WT / 'amazon-daten.json'
    if not f.exists():
        return True
    import json
    from datetime import timezone
    d = json.loads(f.read_text(encoding='utf-8'))
    t = datetime.fromisoformat(d.get('suche_stand') or d['stand'])
    return (datetime.now(timezone.utc) - t).total_seconds() > 6.5 * 86400


def main():
    log('Start')
    weg_mit_worktree()
    run(['git', 'fetch', '-q', 'origin'], REPO)
    run(['git', 'worktree', 'add', '-q', '--detach', str(WT), 'origin/main'], REPO)
    # 1) Preise holen: Suchbegriffe aus dem Online-Stand, Skript + Zugangsdaten aus dem Haupt-Repo.
    #    Volle Suche nur 1× pro Woche (oder mit --voll), sonst nur Preise der genutzten Produkte (wichtellos 13.12.)
    cmd = [PY, str(REPO / 'tools' / 'amazon_daten.py'), str(WT / 'website'), str(WT / 'amazon-daten.json')]
    if not voll_faellig():
        cmd.append('--preise')
    log('Art: ' + ('Preise' if '--preise' in cmd else 'VOLL (Wochensuche)'))
    r = run(cmd, REPO)
    log(r.stdout.strip().splitlines()[-1])
    daten = (WT / 'amazon-daten.json').read_bytes()
    # 2) bauen + prüfen
    r = run([PY, 'build.py', 'website'], WT)
    zeile = [z for z in r.stdout.splitlines() if z.startswith('Amazon-Produktkarten')]
    log(zeile[0] if zeile else 'Build ohne Amazon-Zeile')
    n, k = pruefen(WT / 'website')
    log(f'Prüfung ok: {n} Seiten, {k} Karten')
    # 3) veröffentlichen
    run(['git', 'add', 'amazon-daten.json', 'website'], WT)
    if not run(['git', 'diff', '--cached', '--quiet'], WT, ok_fehler=True).returncode:
        log('Keine Änderung, nichts zu veröffentlichen')
        return
    run(['git', 'commit', '-q', '-m', f'Amazon-Preise aktualisiert ({datetime.now():%d.%m.%Y %H:%M})'], WT)
    for _ in range(3):
        if not run(['git', 'push', '-q', 'origin', 'HEAD:main'], WT, ok_fehler=True).returncode:
            log('Veröffentlicht')
            return
        # jemand hat in der Zwischenzeit gepusht: neu aufsetzen und Build wiederholen
        run(['git', 'fetch', '-q', 'origin'], WT)
        run(['git', 'reset', '-q', '--hard', 'origin/main'], WT)
        (WT / 'amazon-daten.json').write_bytes(daten)
        run([PY, 'build.py', 'website'], WT)
        pruefen(WT / 'website')
        run(['git', 'add', 'amazon-daten.json', 'website'], WT)
        run(['git', 'commit', '-q', '-m', f'Amazon-Preise aktualisiert ({datetime.now():%d.%m.%Y %H:%M})'], WT)
    raise RuntimeError('Push dreimal abgelehnt')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        log('FEHLER: ' + traceback.format_exc().strip().replace('\n', ' | ')[-2500:])
        sys.exit(1)
    finally:
        weg_mit_worktree()
