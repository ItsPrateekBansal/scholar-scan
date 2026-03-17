"""Flask API for Vercel serverless deployment."""
import sys
import os

# Add parent scholarscan dir to path so imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

if not os.environ.get("NVIDIA_API_KEY"):
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="../static", static_url_path="")


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "app": "ScholarScan"})


@app.route("/api/scholarships", methods=["GET"])
def get_scholarships():
    from tools.scholarship_db import ScholarshipDB
    db = ScholarshipDB()
    return jsonify(db.get_stats())


@app.route("/api/match", methods=["POST"])
def match():
    body = request.get_json()
    if not body or "profile" not in body:
        return jsonify({"error": "Missing 'profile' in request body"}), 400

    profile = body["profile"]
    skip_essays = body.get("skip_essays", True)

    try:
        import agent.llm as llm
        llm._client = None

        from tools.scholarship_db import ScholarshipDB
        from generators.match_engine import score_scholarships
        from generators.deadline_ranker import rank_scholarships

        db = ScholarshipDB()
        filtered = db.search(profile)
        scored = score_scholarships(profile, filtered)
        ranked, stats = rank_scholarships(scored)

        essays = []
        if not skip_essays and ranked:
            from generators.essay_drafter import draft_essays
            essays = draft_essays(profile, ranked[:3])

        return jsonify({
            "ranked_scholarships": ranked,
            "summary_stats": stats,
            "essay_drafts": essays,
            "total_filtered": len(filtered),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/parse-resume", methods=["POST"])
def parse_resume_endpoint():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    try:
        import agent.llm as llm
        llm._client = None

        from tools.resume_parser import parse_resume
        pdf_file = request.files["file"]
        profile = parse_resume(pdf_file)
        return jsonify({"profile": profile})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/essays", methods=["POST"])
def essays():
    body = request.get_json()
    if not body or "profile" not in body or "scholarships" not in body:
        return jsonify({"error": "Missing 'profile' and 'scholarships'"}), 400

    try:
        import agent.llm as llm
        llm._client = None

        from generators.essay_drafter import draft_essays
        result = draft_essays(body["profile"], body["scholarships"][:3])
        return jsonify({"essays": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
