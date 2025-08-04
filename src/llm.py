from ctransformers import AutoModelForCausalLM
import time

model = "mistral-7b-instruct-v0.2.Q4_0.gguf"
start = time.time()

print(f"[LLM] Loading model {model}...")

llm = AutoModelForCausalLM.from_pretrained("../models/", 
                                           model_file=model, 
                                           model_type="mistral", 
                                           threads=4,
                                           gpu_layers=30   # try 20–40 depending on your VRAM (RTX 2060 = 6 GB)
                                           )
print(f"[LLM] Model loaded in {time.time() - start:.2f} seconds")

#print(llm("Say hello"))  # example usage
#print(f"Time taken: {time.time() - start:.2f} seconds")

def generate_text(prompt, max_length=512, temperature=0.7):
    """
    Generate text using the LLM model.
    
    Args:
        prompt (str): The input prompt for text generation.
        max_length (int): The maximum length of the generated text.
        
    Returns:
        str: The generated text.
    """
    formatted_prompt = f"<s>[INST] {prompt} [/INST]"
    response = llm(formatted_prompt, max_new_tokens=max_length, temperature=temperature)
    return response