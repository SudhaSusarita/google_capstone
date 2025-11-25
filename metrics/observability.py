"""
OTEL Observability Configuration
Configure optional observability with Logfire
"""

import os


def configure_observability():
    """
    Configure OTEL observability (optional - gracefully degrades if OTEL Desktop not running)
    """
    try:
        import logfire
        
        # Check if OTEL endpoint is available
        ENABLE_OTEL = os.environ.get("ENABLE_OTEL", "false").lower() == "true"
        
        if ENABLE_OTEL:
            os.environ.setdefault("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:5173/api/v1/private/otel")
            logfire.configure(send_to_logfire=False)
            logfire.instrument_pydantic_ai()
            logfire.instrument_httpx(capture_all=True)
            print("✅ OTEL observability enabled (localhost:5173)")
        else:
            # Disable OTEL export
            logfire.configure(send_to_logfire=False, console=False)
            print("ℹ️  OTEL observability disabled (set ENABLE_OTEL=true to enable)")
    except ImportError:
        print("ℹ️  logfire not available - OTEL observability disabled")
    except Exception as e:
        print(f"⚠️  OTEL configuration warning: {e}")

