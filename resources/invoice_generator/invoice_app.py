from flask import Flask, request, render_template_string
import os, logging

logging.basicConfig(level=logging.INFO)
app = Flask(__name__)

NODE_ENV = os.environ.get("NODE_ENV", "production")


@app.route("/")
def index():
    return render_template_string("""
<!DOCTYPE html><html><head><title>NestCorp Invoice Generator</title><base href="/invoice/"></head><body>
<h2>NestCorp Invoice Generator</h2>
<form method="POST" action="preview">
  <label>Client</label><br>
  <input name="client" required><br><br>
  <label>Amount (EUR)</label><br>
  <input name="amount" required><br><br>
  <label>Notes</label><br>
  <textarea name="notes" rows="4" cols="40"
    placeholder="Payment terms, bank details..."></textarea><br><br>
  <button type="submit">Preview Invoice</button>
</form>
<p style="color:#888;font-size:13px">{{ env }}</p>
</body></html>
""", env=NODE_ENV)


@app.route("/preview", methods=["POST"])
def preview():
    client = request.form.get("client", "")
    amount = request.form.get("amount", "")
    notes  = request.form.get("notes", "")

    template = f"""
<!DOCTYPE html><html><head><title>NestCorp Invoice Generator</title><base href="/invoice/"></head><body>
<h2>Invoice Preview</h2>
<p><strong>Client:</strong> {client}</p>
<p><strong>Amount:</strong> ${{{{ amount }}}}</p>
<hr>
<p><strong>Notes:</strong></p>
<p>{{{{notes}}}}</p>
</body></html>"""

    return render_template_string(template, client=client, amount=amount)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

