import json
import requests


class LMStudioClient:

    def __init__(
        self,
        model_name,
        api_url
    ):
        self.model_name = model_name
        self.api_url = api_url

    def generate(self, prompt):

        response = requests.post(
            self.api_url,
            json={
                "model": self.model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 8000
            },
            timeout=300
        )

        if response.status_code != 200:
            print("\n================================")
            print("LM STUDIO ERROR")
            print("================================")
            print("Status:", response.status_code)
            print(response.text)

            raise Exception(
                f"LM Studio returned {response.status_code}"
            )

        data = response.json()

        return (
            data["choices"][0]
            ["message"]
            ["content"]
        )

    def generate_json(self, prompt):

        response = self.generate(prompt)

        try:

            json_start = response.find("{")
            json_end = response.rfind("}")

            if json_start == -1 or json_end == -1:
                raise ValueError(
                    "No JSON found in model response"
                )

            json_text = response[
                json_start:json_end + 1
            ]

            return json.loads(json_text)

        except Exception as e:

            print(
                "Failed to parse AI resolver JSON:"
            )

            print(response)

            return {
                "action": "REVIEW",
                "target": "",
                "confidence": "low",
                "reason": str(e)
            }