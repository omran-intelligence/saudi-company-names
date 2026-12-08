"""Small Gradio demo for a Hugging Face Space."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import gradio as gr  # noqa: E402

from saudi_company_names import compare, normalize  # noqa: E402


def run(a: str, b: str):
    return normalize(a), normalize(b), compare(a, b)


demo = gr.Interface(
    fn=run,
    inputs=[gr.Textbox(label="Name A"), gr.Textbox(label="Name B")],
    outputs=[gr.JSON(label="Forms of A"), gr.JSON(label="Forms of B"), gr.Textbox(label="Verdict")],
    title="Saudi company name matcher",
    description=("Normalise two company names (Latin or Arabic) and compare them. "
                 "'question' means only the core name matches: check other evidence. "
                 "Built by Omran Intelligence, Saudi real-estate data."),
    examples=[["Al-Zubara Sons Co", "Alzubara Sons Company LLC"],
              ["Qamar Nakheel Real Estate", "Qamar Nakheel Development"]],
)

if __name__ == "__main__":
    demo.launch()
