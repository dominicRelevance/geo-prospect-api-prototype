from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import base64
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from datetime import datetime

app = FastAPI(title="geo_prospect API")


class ReportRequest(BaseModel):
    client: str
    data: str = ""


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate-report")
def generate_report(request: ReportRequest):
    try:
        pdf_bytes = build_pdf(request.client, request.data)
        pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8")

        return {
            "status": "success",
            "client": request.client,
            "pdf_base64": pdf_base64,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def build_pdf(client: str, data: str) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header bar
    c.setFillColor(colors.HexColor("#1a1a2e"))
    c.rect(0, height - 100, width, 100, fill=True, stroke=False)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 26)
    c.drawString(40, height - 55, "AI Visibility Report")

    c.setFont("Helvetica", 12)
    c.drawString(40, height - 78, f"Prepared for: {client}")

    # Date
    c.setFillColor(colors.HexColor("#888888"))
    c.setFont("Helvetica", 10)
    c.drawString(40, height - 120, f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}")

    # Divider
    c.setStrokeColor(colors.HexColor("#1a1a2e"))
    c.setLineWidth(1)
    c.line(40, height - 135, width - 40, height - 135)

    # Body
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, height - 175, "Summary")

    c.setFont("Helvetica", 11)
    lines = [
        "This report provides an analysis of your brand's visibility across",
        "AI large language models including ChatGPT, Claude, Gemini and Perplexity.",
        "",
        "Full analysis will be included in the production version of this report.",
    ]
    y = height - 200
    for line in lines:
        c.drawString(40, y, line)
        y -= 20

    if data:
        c.setFont("Helvetica-Bold", 14)
        c.drawString(40, y - 20, "Additional Data")
        c.setFont("Helvetica", 11)
        c.drawString(40, y - 45, data[:100])  # truncate for prototype

    # Footer
    c.setFillColor(colors.HexColor("#888888"))
    c.setFont("Helvetica", 9)
    c.drawString(40, 30, "PROTOTYPE — geo_prospect report system")
    c.drawRightString(width - 40, 30, f"{client}")

    c.save()
    buffer.seek(0)
    return buffer.read()
