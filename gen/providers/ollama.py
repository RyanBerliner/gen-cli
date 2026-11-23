import json

from gen.providers.base_provider import BaseProvider


class Ollama(BaseProvider):
    endpoint_path = '/api/generate'

    def _build_payload(self, system_prompt, prompt):
        return {
            'model': self.model,
            'system': system_prompt,
            'prompt': prompt,
            # yes/no. this is older ollama api ... newer versions seem to
            # support reasoning levels
            'think': bool(self.effort),
            'stream': True,
        }

    def _extract_output_token(self, line):
        data = json.loads(line)

        if not data['done']:
            return data['response']

    def _is_thinking_progress(self, line):
        data = json.loads(line)

        # i've only tested gemma, i have no clue if this is standardized
        # across other models
        return bool(data.get('thinking', False))
