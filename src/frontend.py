import gradio as gr
from ctransformers import AutoModelForCausalLM

# Load the model (adjust paths as needed)
llm = AutoModelForCausalLM.from_pretrained(
    "../models/",
    model_file="mistral-7b-instruct-v0.2.Q4_0.gguf",
    model_type="mistral",
    gpu_layers=30,   # tune for your GPU
    threads=6
)

# Format prompt for Mistral Instruct
def chat(prompt):
    formatted = f"<s>[INST] {prompt.strip()} [/INST]"
    response = llm(formatted, max_new_tokens=256, temperature=0.7)
    return response

# Gradio interface
demo = gr.Interface(fn=chat,
                    inputs=gr.Textbox(label="Enter your prompt"),
                    outputs=gr.Textbox(label="Response"),
                    title="🧠 Mistral LLM Demo")

demo.launch()
