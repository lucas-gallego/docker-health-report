"""Summarize Docker state without exporting raw inspection records."""
import argparse
import html
import json
import subprocess
from pathlib import Path


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True, timeout=30)


def collect():
    ids = docker("ps", "-aq", "--no-trunc").split()
    fields = '{{json .Name}} {{json .State.Status}} {{if .State.Health}}{{json .State.Health.Status}}{{else}}"-"{{end}} {{.RestartCount}} {{len .Mounts}}'
    records = []
    for pos in range(0, len(ids), 50):
        lines = docker("inspect", "--type", "container", "--format", fields, *ids[pos:pos+50])
        for line in lines.splitlines():
            name, state, health, restarts, mounts = line.split()
            records.append(dict(name=json.loads(name).lstrip("/"), state=json.loads(state),
                                health=json.loads(health), restarts=int(restarts), mounts=int(mounts)))
    return records


def render(records, names=False):
    rows = []
    alerts = 0
    for i, item in enumerate(records, 1):
        state = item["state"]
        health = item["health"]
        if state not in {"running", "created", "exited", "restarting", "paused", "dead", "removing"}:
            state = "?"
        if health not in {"healthy", "unhealthy", "starting", "-"}:
            health = "?"
        alert = state != "running" or health not in {"healthy", "-"}
        alerts += alert
        label = item["name"] if names else f"service-{i:02d}"
        cells = [label, state, health, int(item["restarts"]), int(item["mounts"]),
                 "À vérifier" if alert else "En marche"]
        rows.append('<tr class="{}">'.format("warn" if alert else "ok") +
                    "".join(f"<td>{html.escape(str(v))}</td>" for v in cells) + "</tr>")
    return f"""<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>État des conteneurs</title>
<style>body{{font:16px system-ui;color:#172f47;background:#f3f6fa;margin:6% auto;padding:0 4%;max-width:980px}}
b{{color:#007667}}section{{overflow:auto}}table{{width:100%;border-collapse:collapse;background:white}}
th,td{{padding:14px;text-align:left;border-bottom:1px solid #dae2eb}}th{{background:#163450;color:white}}
.warn td:last-child{{color:#a0390f;font-weight:bold}}.ok td:last-child{{color:#007667}}</style>
<b>DOCKER / RAPPORT LOCAL</b><h1>{len(rows)} conteneur(s) · {alerts} à vérifier</h1>
<section><table><thead><tr><th>Service</th><th>État</th><th>Santé</th><th>Redémarrages</th>
<th>Montages</th><th>Bilan</th></tr></thead><tbody>{''.join(rows)}</tbody></table></section>
<p>« - » indique l’absence de contrôle de santé. Un arrêt peut être volontaire.</p></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Inventaire JSON hors ligne")
    parser.add_argument("--names", action="store_true", help="Afficher les vrais noms")
    parser.add_argument("--output", type=Path, default=Path("report.html"))
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8")) if args.input else collect()
    with args.output.open("x", encoding="utf-8") as file:
        file.write(render(data, args.names))
    print(args.output)
