from llama_cpp import Llama
import gradio as gr

llm = Llama(model_path="/home/ubuntu/qwen2.5-1.5b-instruct.Q4_K_M.gguf", n_ctx=2048)

def chat_with_bot(message, history):
    formatted_prompt = ""
    for human, assistant in history:
        formatted_prompt += f"<|im_start|>user\n{human}<|im_end|>\n<|im_start|>assistant\n{assistant}<|im_end|>\n"
    formatted_prompt += f"<|im_start|>user\n{message}<|im_end|>\n<|im_start|>assistant\n"

    response = llm(formatted_prompt, max_tokens=256, stop=["<|im_end|>"], echo=False)
    return response['choices'][0]['text']

demo = gr.ChatInterface(
    chat_with_bot, 
    title="Cybersecurity AI - 20596351",
    description="Powered by Qwen2.5-1.5B-Instruct (fine-tuned, Q4_K_M GGUF)"
)
demo.launch(server_name="0.0.0.0", server_port=7860)