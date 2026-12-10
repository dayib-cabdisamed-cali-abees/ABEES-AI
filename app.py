from flask import Flask, request, jsonify, send_from_directory
import abees_web_core as brain

app = Flask(__name__)

@app.route("/")
def home():
    return send_from_directory(".", "index.html")

@app.route("/robots.txt")
def robots():
    return send_from_directory(".", "robots.txt", mimetype="text/plain")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"reply": "Fadlan qor su'aashaada."}), 400
    try:
        reply = brain.jawaab(brain.nadiifi(message))
        return jsonify({"reply": str(reply)})
    except Exception:
        app.logger.exception("Chat error")
        return jsonify({"reply": "Cilad ayaa dhacday."}), 500



@app.route("/sitemap.xml")
def sitemap():
    xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://abees-ai.onrender.com/</loc>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>'''
    return app.response_class(xml, mimetype="application/xml")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
