from html import escape


def html_report(host, data):
    parts = ['<!doctype html><html lang="de"><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Kaliki · Systembericht</title>',
             '<style>body{font:16px/1.5 system-ui;margin:4vw auto;max-width:65rem;padding:1rem;color:#1c2330}'
             'td,th{text-align:left;padding:.6rem;border-bottom:1px solid #bbb}table{border-collapse:collapse}'
             'section{overflow-x:auto}h2{margin-top:2rem}</style>',
             f'<h1>Systembericht · {escape(host)}</h1>',
             f'<p>{data["samples"]} Messungen · {data["gaps"]} Zeitlücken</p>']
    for name, stats in data["metrics"].items():
        parts.append(f'<section><h2>{escape(name)}</h2><p>{stats["available_samples"]} gültige Messungen, '
                     f'{stats["missing_samples"]} ohne Wert.</p>')
        if not stats["episodes"]:
            parts.append('<p>Keine beobachtete Engpassphase.</p></section>')
            continue
        parts.append('<table><tr><th>Erste Messung</th><th>Letzte Messung</th><th>Minimum</th>'
                     '<th>Messungen</th><th>Abschluss</th></tr>')
        for item in stats["episodes"]:
            values = [item["first"], item["last"], str(item["minimum_pct"]) + "%", item["samples"], item["ended_by"]]
            parts.append("<tr>" + "".join("<td>" + escape(str(v)) + "</td>" for v in values) + "</tr>")
        parts.append("</table></section>")
    return "\n".join(parts) + "</html>"
