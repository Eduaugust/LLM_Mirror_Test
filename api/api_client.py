#!/usr/bin/env python
import json
import os

from openai import OpenAI
from dotenv import load_dotenv

class LLM_Api:
    def __init__(self):
        load_dotenv()

        self.base_url = os.getenv("BASE_URL")
        self.api_key = os.getenv("API_KEY")
        self.model = os.getenv("MODEL")

        # Detect provider based on base_url
        self.provider = self._detect_provider()
        print(f"Detected provider: {self.provider}")

        self.client = OpenAI(base_url= self.base_url, api_key= self.api_key)
        self.api_extra_headers = ""

    def _detect_provider(self):
        """Detect if we're using OpenRouter, LM Studio, or other provider"""
        if not self.base_url:
            return "openai"
        elif "openrouter" in self.base_url.lower():
            return "openrouter"
        elif "localhost" in self.base_url or "127.0.0.1" in self.base_url or "192.168" in self.base_url:
            return "lm-studio"
        else:
            return "unknown"   
        
    def setInitialContext(self, context: str):
        self.context = context

    def getReturnJsonPattern(self):
        # Simplified for local models
        if self.provider == "lm-studio":
            return {
                "movements": "Describe agent movements from last turn",
                "key_action_map": "Your current hypothesis about what each button does",
                "prev_reasoning": "What happened in previous turns",
                "next_reasoning": "Why you're choosing the next button",
                "choice": "btn1, btn2, btn3, or btn4"
            }

        # Original detailed version for cloud models
        root = dict()
        root["movements"] = "This is the your detailed analysis of the movements of the agents in the previous turn. You must include the delta of the movements of all agents in the previous turn. The delta is the difference between the current position and the previous position of the agent."
        root["key_action_map"] = "Analyze the key action map based on previous results. Reflect on how each button behaved in the past and form hypotheses about their effects. Update your understanding after each turn, refining your hypotheses as you gather more data. It's okay to be uncertain—just state it clearly. Evaluate all buttons, even those whose functions are still unknown. Feel free to press the same button multiple times to test for consistent behavior. If the observed outcome doesn't match your expectations, revise the key action map accordingly."
        root["prev_reasoning"] = "this is your detailed analysis of what happened in previous turns. Explain what actions were taken, what results occurred, and what you learned from those outcomes. Include any patterns or cause-effect relationships you observed."
        root["next_reasoning"] = "this is your strategic thinking about what actions to take next. Based on your previous analysis and the key action map, explain your hypothesis about what each button might do and justify your choice for the next action. Include your goal and how this action might help achieve it."
        root["choice"] = "this your button choice"
        return root

    def generate(self, msg: dict):
        if self.provider == "lm-studio":
            # Simplified prompt for local models
            self.payload = "You are playing a grid-based game. Analyze the state and choose an action.\n\n"
            self.payload += "IMPORTANT: Respond ONLY with valid JSON. No explanations before or after.\n\n"
            self.payload += "Required JSON format:\n"
            self.payload += json.dumps(self.getReturnJsonPattern(), indent=2)
            self.payload += "\n\nCurrent game state:\n"
            self.payload += json.dumps(msg, indent=2)
            self.payload += "\n\nYour JSON response:"
        else:
            # Original prompt for cloud models
            self.payload = "<context>\n"
            self.payload += self.context
            self.payload += "\nFollow the bellow json to answer:\n"
            self.payload += json.dumps(self.getReturnJsonPattern(), indent=2)
            self.payload += "\n</context>\n"
            self.payload += "<current_turn>\n"
            self.payload += json.dumps(msg, indent=2)
            self.payload += "\n</current_turn>\n"

    def request(self) -> str:
        # Build request parameters based on provider
        params = {
            "model": self.model,
            "messages": [{"role": "user", "content": self.payload}]
        }

        # Add provider-specific parameters
        if self.provider in ["openrouter", "openai"]:
            # OpenRouter and OpenAI support JSON mode
            params["response_format"] = {"type": "json_object"}
        elif self.provider == "lm-studio":
            # LM Studio doesn't support response_format
            # Add temperature for more consistent JSON output
            params["temperature"] = 0.7
            params["max_tokens"] = 2000

        request = self.client.chat.completions.create(**params)

        # Only print usage if available (some providers might not return it)
        if hasattr(request, 'usage') and request.usage:
            print(request.usage)

        return request.choices[0].message.content

    def request_with_image(self, text_prompt: str, image_urls: list) -> str:
        """
        Send request with images to VLM models (Vision Language Models)

        Args:
            text_prompt: The text prompt
            image_urls: List of image URLs or base64 encoded images (data:image/png;base64,...)

        Returns:
            Model response as string

        Example:
            response = llm.request_with_image(
                "What do you see in these images?",
                ["data:image/png;base64,iVBORw0KG...", "https://example.com/image.jpg"]
            )
        """

        # Build multimodal content
        content = [{"type": "text", "text": text_prompt}]

        for img_url in image_urls:
            content.append({
                "type": "image_url",
                "image_url": {"url": img_url}
            })

        params = {
            "model": self.model,
            "messages": [{"role": "user", "content": content}]
        }

        # Add provider-specific parameters
        if self.provider in ["openrouter", "openai"]:
            # VLM models typically need higher token limits
            params["max_tokens"] = 4096
        else:
            raise NotImplementedError(f"Vision not supported for provider: {self.provider}")

        request = self.client.chat.completions.create(**params)

        # Print usage if available
        if hasattr(request, 'usage') and request.usage:
            print(request.usage)

        return request.choices[0].message.content