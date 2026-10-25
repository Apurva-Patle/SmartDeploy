import os
from datetime import datetime, timezone
from flask import Flask, jsonify, request

app = Flask(__name__)

# Beginner-friendly in-memory error list for this demo.
# In a production system, use a proper logging/monitoring system.
recent_errors = []


def record_error(message):
    """Save a demo error so the diagnosis endpoint can inspect it."""
    entry = {
        "time": datetime.now(timezone.utc).isoformat(),
        "message": message,
    }
    recent_errors.append(entry)
    # Keep only the most recent 20 errors.
    del recent_errors[:-20]
    app.logger.error(message)


def explain_error(message):
    """Simple rule-based explanations; this works without an AI API."""
    text = message.lower()

    if "app_secret" in text or "environment variable" in text:
        return {
            "likely_cause": "A required environment variable is missing.",
            "suggested_action": "Set APP_SECRET in the runtime environment. Do not hard-code or commit secrets.",
        }
    if "database connection timeout" in text:
        return {
            "likely_cause": "The application could not reach its database in the simulated test.",
            "suggested_action": "Check the database host, network connectivity, service status, and credentials.",
        }
    if "health check failed" in text or "unhealthy" in text:
        return {
            "likely_cause": "The application health endpoint is reporting an unhealthy state.",
            "suggested_action": "Inspect application logs and configuration, then check the container health endpoint.",
        }
    if "port" in text:
        return {
            "likely_cause": "The application may be using a different port from the one exposed by Docker.",
            "suggested_action": "Check the app's PORT setting and the Docker port mapping (host_port:container_port).",
        }
    return {
        "likely_cause": "The demo could not match this message to a known failure pattern.",
        "suggested_action": "Read the full error message, reproduce the issue, and inspect the relevant configuration.",
    }


@app.get("/")
def home():
    return jsonify(
        project="SmartDeploy",
        message="AI-assisted deployment failure detector demo",
        endpoints=["/health", "/simulate-failure?type=missing_env",
                   "/simulate-failure?type=database_timeout",
                   "/simulate-failure?type=port", "/diagnose", "/ai-diagnose"],
    )


@app.get("/health")
def health():
    """A simple health endpoint that monitoring tools can call."""
    if os.getenv("SIMULATE_UNHEALTHY", "false").lower() == "true":
        message = "Health check failed: SIMULATE_UNHEALTHY=true"
        record_error(message)
        return jsonify(status="unhealthy", message=message), 503

    return jsonify(status="healthy"), 200


@app.get("/simulate-failure")
def simulate_failure():
    """Create a controlled demo failure. This does not break your computer."""
    failure_type = request.args.get("type", "missing_env").lower()

    if failure_type == "missing_env":
        if not os.getenv("APP_SECRET"):
            message = "Missing required environment variable: APP_SECRET"
        else:
            message = "Demo failure: APP_SECRET check was requested, but APP_SECRET is set."
        record_error(message)
        return jsonify(status="simulated_failure", error=message), 500

    if failure_type == "database_timeout":
        message = "Database connection timeout (simulated)"
        record_error(message)
        return jsonify(status="simulated_failure", error=message), 503

    if failure_type == "port":
        message = "Possible port mismatch: verify the application PORT and Docker port mapping."
        record_error(message)
        return jsonify(status="simulated_failure", error=message), 500

    return jsonify(
        error="Unknown failure type",
        supported_types=["missing_env", "database_timeout", "port"],
    ), 400


@app.get("/diagnose")
def diagnose():
    """Explain the most recent recorded error using simple rules."""
    if not recent_errors:
        return jsonify(
            message="No errors recorded yet.",
            next_step="Visit /simulate-failure?type=missing_env first.",
        ), 200

    latest = recent_errors[-1]
    return jsonify(
        source="rule-based demo (not an LLM)",
        error=latest,
        diagnosis=explain_error(latest["message"]),
    ), 200


@app.get("/ai-diagnose")
def ai_diagnose():
    """Optional LLM feature. Requires OPENAI_API_KEY and the optional package."""
    if not recent_errors:
        return jsonify(error="No errors recorded. Simulate a failure first."), 400

    try:
        from ai_assistant import ask_ai
        result = ask_ai(recent_errors[-1]["message"])
        return jsonify(source="LLM-assisted", error=recent_errors[-1], diagnosis=result), 200
    except Exception as exc:
        # Avoid returning secrets or environment values to the browser.
        app.logger.exception("AI diagnosis failed")
        return jsonify(
            error="AI diagnosis is not available.",
            detail="Check the optional AI setup and server logs. The rule-based /diagnose endpoint still works.",
        ), 503


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
