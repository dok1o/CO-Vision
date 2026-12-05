"""Optional: render the small-sample case study figure (requires reportlab)."""
import json
from pathlib import Path

from reportlab.graphics import renderSVG
from reportlab.graphics.shapes import Circle, Drawing, Line, PolyLine, Rect, String
from reportlab.lib.colors import HexColor

MODEL_DIR = Path(__file__).resolve().parent


def draw(results):
    studies = results["studies"]
    height, width = 200 + 87 * len(studies), 888
    canvas = Drawing(width, height)
    color = HexColor
    ink, muted, teal = "#173237", "#47656B", "#087B73"

    def label(x, y, value, size=12, shade=ink, bold=False, anchor="start"):
        canvas.add(String(x, y, str(value), fontName="Helvetica-Bold" if bold else "Helvetica",
                          fontSize=size, fillColor=color(shade), textAnchor=anchor))

    canvas.add(Rect(0, 0, width, height, strokeColor=None, fillColor=color("#FAFCFB")))
    label(24, height-37, "Weather around reported CO incidents", 26, bold=True)
    label(24, height-60, "Each row shows 15 local nights. The dot marks the reported incident night.", 13, muted)
    label(24, height-95, "Location / evening date", 11, bold=True)
    left, right = 235, 652
    mid = (left+right)/2
    for x, name in [(left,"−7 nights"),(mid,"Case night"),(right,"+7 nights")]:
        label(x, height-95, name, 11, muted, anchor="middle")
    for x, name in [(765, "Case index"), (865, "Control mean")]:
        label(x, height-95, name, 11, bold=True, anchor="end")
    scale_max = max(65, max((v["index"] for s in studies for v in s["timeline"]), default=0))
    for i, s in enumerate(studies):
        y = height - 175 - i*87
        label(24, y+33, s["place"], 16, bold=True)
        label(24, y+12, s["night"], 12, muted)
        values = s["timeline"]
        xy = [(left+j*(right-left)/14, y+64*v["index"]/scale_max) for j,v in enumerate(values)]
        for val in (0,60):
            yy = y + val*64/scale_max
            canvas.add(Line(left,yy,right,yy,strokeColor=color("#B7C7CA" if val==0 else "#B85649"),
                            strokeWidth=.7,strokeDashArray=None if val==0 else [3,3]))
        canvas.add(PolyLine([n for pair in xy for n in pair], strokeColor=color(teal), strokeWidth=1.9))
        canvas.add(Circle(*xy[7], 4.5, fillColor=color(teal), strokeColor=color("#FFFFFF"), strokeWidth=1))
        label(765,y+24,f"{s['index']:.1f}",18,teal,True,"end")
        control = sum(v["index"] for v in s["controls"])/len(s["controls"])
        label(865,y+24,f"{control:.1f}",18,ink,False,"end")
    label(24, 51, "Red line = threshold (60). Controls match place, month, year and weekday.", 12, muted)
    label(24, 31, "Weather: Open-Meteo ERA5. Incident reports and data limitations are linked in the model notes.", 11, muted)
    return canvas


if __name__ == "__main__":
    results = json.loads((MODEL_DIR / "backtest_results.json").read_text(encoding="utf-8"))
    renderSVG.drawToFile(draw(results), str(MODEL_DIR / "case_studies.svg"))
