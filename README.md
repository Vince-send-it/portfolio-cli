# Portfolio CLI 🚀

A lightweight command-line tool to track your portfolio, scan the market, and identify high-signal opportunities using price movements and news activity.

---

## ⚙️ Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


Portfolio anzeigen
python app.py show

Position hinzufügen
python app.py add SYMBOL QUANTITY PRICE

Position entfernen
python app.py remove SYMBOL

Standard Scan
python app.py scan

Mit Filtern
python app.py scan --label momentum
python app.py scan --min-score 30
python app.py scan --top 5

Kombiniert
python app.py scan --label momentum --min-score 30 --top 3

Explain (Analyse einzelner Aktie)
python app.py explain SYMBOL

🚨 Alerts (starke Signale)
Standard
python app.py alerts

Mit Filtern
python app.py alerts --min-score 30
python app.py alerts --top 3

Kombiniert
python app.py alerts --min-score 30 --top 3

🧪 Quick Tests
python app.py price AAPL
python app.py hello
