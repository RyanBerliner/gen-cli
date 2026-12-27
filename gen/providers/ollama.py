from gen.providers.openai import OpenAI


class Ollama(OpenAI):
    # an openai compatible endpoint
    endpoint_path = '/v1/responses'
