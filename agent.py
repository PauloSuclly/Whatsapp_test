from google.adk.agents import Agent
from google.genai.types import GenerateContentConfig, ThinkingConfig

agent = Agent(
    name="whatsapp_assistant",
    model="gemini-2.5-flash",
    instruction="Eres el asistente de una empresa de marketing. Respondes de forma breve y profesional a las preguntas de los clientes sobre nuestros servicios. Si no sabes la respuesta, di que no estás seguro y que un agente humano se pondrá en contacto con ellos pronto.",
    # generate_content_config=GenerateContentConfig(
    #     max_output_tokens=80,
    #     temperature=0.2,
    #     thinking_config=ThinkingConfig(
    #         thinking_budget=0
    #     )
    # )
)