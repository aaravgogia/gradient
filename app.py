import json
import os
import sys
import gradio as gr
from fastapi import HTTPException

try:
    import spaces
except ImportError:
    class _SpacesFallback:
        @staticmethod
        def GPU(fn):
            return fn
    spaces = _SpacesFallback()

# Run from backend/ so relative .joblib and .json paths in main.py resolve
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
os.chdir(backend_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

import main as backend


def _handle_http_error(exc: HTTPException):
    raise gr.Error(str(exc.detail))


async def chat_endpoint(payload: dict):
    """Stream chat metadata and cumulative reply text from backend.run_chat."""
    try:
        req = backend.ChatRequest(**(payload or {}))
        resp = backend.run_chat(req)
        state = {"metadata": None, "reply": ""}

        async for raw_chunk in resp.body_iterator:
            text = raw_chunk.decode("utf-8") if isinstance(raw_chunk, (bytes, bytearray)) else str(raw_chunk)
            for line in text.splitlines():
                if not line.startswith("data: "):
                    continue
                data_obj = json.loads(line[6:])
                if data_obj.get("type") == "metadata":
                    state["metadata"] = data_obj
                    yield dict(state)
                elif data_obj.get("type") == "chunk":
                    state["reply"] += data_obj.get("text", "")
                    yield dict(state)
    except HTTPException as exc:
        _handle_http_error(exc)
    except Exception as exc:
        raise gr.Error(str(exc))


def triage_endpoint(payload: dict):
    try:
        return backend.run_triage(backend.TriageRequest(**(payload or {})))
    except HTTPException as exc:
        _handle_http_error(exc)
    except Exception as exc:
        raise gr.Error(str(exc))


def translate_endpoint(payload: dict):
    try:
        return backend.run_translation(backend.TranslateRequest(**(payload or {})))
    except HTTPException as exc:
        _handle_http_error(exc)
    except Exception as exc:
        raise gr.Error(str(exc))


def hospitals_endpoint(payload: dict):
    try:
        data = payload or {}
        return backend.get_hospitals(float(data["lat"]), float(data["lon"]))
    except HTTPException as exc:
        _handle_http_error(exc)
    except Exception as exc:
        raise gr.Error(str(exc))


async def analyze_document_endpoint(payload: dict):
    try:
        return await backend.analyze_document(backend.DocumentPayload(**(payload or {})))
    except HTTPException as exc:
        _handle_http_error(exc)
    except Exception as exc:
        raise gr.Error(str(exc))


def followup_endpoint(payload: dict):
    try:
        return backend.run_followup(backend.FollowUpRequest(**(payload or {})))
    except HTTPException as exc:
        _handle_http_error(exc)
    except Exception as exc:
        raise gr.Error(str(exc))


@spaces.GPU
def health_endpoint(_payload: dict = None):
    return backend.read_root()


with gr.Blocks(title="Asclepio Backend API") as demo:
    gr.Markdown("# Asclepio Backend API\nGradio API server is running and ready for requests.")

    # Hidden API wiring so each backend route is exposed cleanly at /gradio_api/call/<name>
    with gr.Group(visible=False):
        in_chat = gr.JSON()
        out_chat = gr.JSON()
        btn_chat = gr.Button("chat")
        btn_chat.click(chat_endpoint, inputs=in_chat, outputs=out_chat, api_name="chat")

        in_triage = gr.JSON()
        out_triage = gr.JSON()
        btn_triage = gr.Button("triage")
        btn_triage.click(triage_endpoint, inputs=in_triage, outputs=out_triage, api_name="triage")

        in_translate = gr.JSON()
        out_translate = gr.JSON()
        btn_translate = gr.Button("translate")
        btn_translate.click(translate_endpoint, inputs=in_translate, outputs=out_translate, api_name="translate")

        in_hospitals = gr.JSON()
        out_hospitals = gr.JSON()
        btn_hospitals = gr.Button("hospitals")
        btn_hospitals.click(hospitals_endpoint, inputs=in_hospitals, outputs=out_hospitals, api_name="hospitals")

        in_doc = gr.JSON()
        out_doc = gr.JSON()
        btn_doc = gr.Button("analyze_document")
        btn_doc.click(analyze_document_endpoint, inputs=in_doc, outputs=out_doc, api_name="analyze_document")

        in_followup = gr.JSON()
        out_followup = gr.JSON()
        btn_followup = gr.Button("followup")
        btn_followup.click(followup_endpoint, inputs=in_followup, outputs=out_followup, api_name="followup")

        in_health = gr.JSON()
        out_health = gr.JSON()
        btn_health = gr.Button("health")
        btn_health.click(health_endpoint, inputs=in_health, outputs=out_health, api_name="health")


if __name__ == "__main__":
    demo.launch(ssr_mode=False)
