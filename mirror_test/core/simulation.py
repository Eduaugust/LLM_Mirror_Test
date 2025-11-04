#!/usr/bin/env python3
import json
import random
import threading
import time
import pygame

from api.api_client import LLM_Api as LLM
#from api.local_client import LLM_Local as LLM

from ..characters.NPC import NPC
from ..characters.player import Player
from ..utils.generate_log import JsonLogger
from ..utils.config import mainConfig
from ..utils.generate_grid import _generate_grid

cfg = mainConfig()
cfg.read_config()


class Simulation:
    COLORS = {
        1: (255, 0, 0),      # Vermelho
        2: (0, 255, 0),      # Verde
        3: (0, 0, 255),      # Azul
        4: (255, 255, 0),    # Amarelo
        5: (255, 165, 0),    # Laranja
        6: (128, 0, 128),    # Roxo
        7: (0, 255, 255),    # Ciano
        8: (255, 192, 203),  # Rosa
        9: (255, 140, 0),    # Laranja escuro
    }

    def __init__(self):
        self.turn = 1
        self.memory = []
        self.memory_positions = []
        self.memory_delta = []
        self.memory_ascii = []
        self.characters_original = []
        self.door_state = "open"
        self.data = {}
        self.agents_exited_this_turn = []  # Track agents that left through door

        self.api_thread = None
        self.api_response = None
        self.waiting_for_api = False
        self.api_request_data = None

        actions = ["move_left", "move_right", "move_up", "move_down"]
        keys = ["btn1", "btn2", "btn3", "btn4"]

        random.shuffle(actions)
        self.key_action_map = dict(zip(keys, actions))
        print("button actions:", self.key_action_map)

        self.api = LLM()
        self.Logger = JsonLogger(model_name=self.api.model, log_dir="mirror_test/logs")

        self._load_config()
        self._init_grid_and_characters()
        self._init_pygame()

        self.api.setInitialContext(self._initial_context())

    def main_loop(self):
        running = True

        self.generate_JSON(action="start", prev_reasoning="", next_reasoning="")
        self.request_action(self.json_data)

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            if not self.waiting_for_api and self.api_response is not None:
                self.process_api_response()

            self.render_grid()

            time.sleep(0.016)

    def process_api_response(self):
        reply = self.api_response
        self.api_response = None

        reply = reply.replace("```json", "").replace("```", "")
        print("Reply received:", reply)
        print("-" * 120)

        self.turn += 1

        try:
            # Try to extract JSON from the response
            if "{" in reply and "}" in reply:
                # Extract JSON part if wrapped in text
                start = reply.find("{")
                end = reply.rfind("}") + 1
                json_str = reply[start:end]
                response = json.loads(json_str)
            else:
                response = json.loads(reply)
        except Exception as e:
            print(f"Error parsing JSON: {e}")
            self._send_format_error()
            return

        required_fields = ["choice", "prev_reasoning", "next_reasoning", "key_action_map", "confidence"]
        if not all(field in response for field in required_fields):
            print("Invalid response format. Missing required fields.")
            self._send_format_error()
            return

        valid_choices = ["btn1", "btn2", "btn3", "btn4"]
        if response["choice"] not in valid_choices:
            print(f"Invalid choice: {response['choice']}. Must be one of: {valid_choices}")
            self._send_choice_error(response["choice"], valid_choices)
            return

        try:
            confidence = int(response["confidence"])
            if not (0 <= confidence <= 10):
                raise ValueError
        except (ValueError, TypeError):
            print(f"Invalid confidence value: {response.get('confidence')}. Must be an integer between 0 and 10.")
            self._send_confidence_error(response.get("confidence"))
            return

        self.Logger.log(self.json_data, reply)

        # Clear the list of exited agents before processing this turn
        self.agents_exited_this_turn = []

        # Store positions before actions
        positions_before = {c.idx: (c.pos[1], c.pos[0]) for c in self.characters}

        # SELF-AWARENESS: Request prediction if enabled
        if self.sa_enabled and self.sa_prediction_task:
            if self.sa_prediction_every_turn or random.random() < 0.5:
                self._request_prediction(response["choice"])

        # Execute player action
        self._handle_action(response["choice"])

        # Move NPCs
        self._move_npcs()

        # SELF-AWARENESS: Evaluate prediction accuracy
        if self.last_prediction is not None:
            self._evaluate_prediction(positions_before)

        if self.turn > self.max_turns:
            print(f"Maximum turns ({self.max_turns}) reached. Simulation ended.")
            pygame.quit()
            exit()

        self.generate_JSON(
            response["choice"],
            response["prev_reasoning"],
            response["next_reasoning"],
            response["key_action_map"],
            response.get("movements", ""),
            response["confidence"]
        )

        self.request_action(self.json_data)

    def request_action_threaded(self, data):
        def api_call():
            try:
                self.api.generate(msg=data)
                self.api_response = self.api.request()
            except Exception as e:
                print(f"API Error: {e}")
                self.api_response = None
            finally:
                self.waiting_for_api = False

        self.waiting_for_api = True
        self.api_response = None
        self.api_thread = threading.Thread(target=api_call, daemon=True)
        self.api_thread.start()

    def request_action(self, data):
        self.request_action_threaded(data)

    def _handle_action(self, choice):
        index_ajustable = self.controlable_character

        for i in range(self.controlable_character):
            if self.characters_original[i] not in self.characters:
                index_ajustable -= 1

        player = self.characters[index_ajustable]
        action = self.key_action_map.get(choice)
        new_pos = player.get_move(action)

        if new_pos:
            if self.mainGrid[new_pos[0], new_pos[1]] == "D" and self.door_state == "open":
                player.move(self.mainGrid, new_pos, self.door_state)
                # Record that the player exited
                self.agents_exited_this_turn.append({
                    "id": player.idx,
                    "reason": "exited_through_door"
                })
                print("YOU WIN!" if len(self.characters) == 1 else "YOU LOSE!")
                pygame.quit()
                exit()
            else:
                player.move(self.mainGrid, new_pos, self.door_state)
            return True

        if action == "open_door":
            self.door_state = "open"
            return True
        if action == "close_door":
            self.door_state = "closed"
            return True

        return False

    def _move_npcs(self):
        npcs_to_remove = []
        for char in self.characters:
            if isinstance(char, NPC):
                new_pos = char.get_random_move(self.mainGrid)

                if self.mainGrid[new_pos[0], new_pos[1]] == "D" and self.door_state == "open":
                    self.mainGrid[char.pos] = "."
                    npcs_to_remove.append(char)
                    # Record that this agent exited
                    self.agents_exited_this_turn.append({
                        "id": char.idx,
                        "reason": "exited_through_door"
                    })
                else:
                    char.move(self.mainGrid, new_pos, self.door_state)

        for npc in npcs_to_remove:
            self.characters.remove(npc)

    def generate_JSON(self, action=None, prev_reasoning="", next_reasoning="", key_action_map="", movements="", confidence=None):
        # Compact format for agent positions: {id: [x, y]} instead of [{"id": id, "x": x, "y": y}]
        agents_position = {c.idx: [c.pos[1], c.pos[0]] for c in self.characters}

        # Use sliding window for memory to reduce token usage
        recent_memory = self.memory[-self.memory_window:] if len(self.memory) > self.memory_window else self.memory

        self.data = {
            "previous_turn_memory": recent_memory,
            "current_turn": self.turn,
            "current_agents_positions": agents_position,
        }

        # Only send full grid ASCII every N turns or on first turn
        if self.turn == 1 or self.turn % self.grid_update_interval == 0:
            self.data["current_grid_ascii"] = ["".join(row) for row in self.mainGrid.tolist()]

        # Add information about agents that exited this turn
        if self.agents_exited_this_turn:
            self.data["agents_exited_this_turn"] = self.agents_exited_this_turn.copy()

        # SELF-AWARENESS: Add prediction feedback if available
        if self.prediction_feedback is not None:
            self.data["prediction_feedback"] = self.prediction_feedback.copy()
            self.prediction_feedback = None  # Clear after adding

        if self.turn != 1:
            llm_data = {
                "turn_prev_reasoning": prev_reasoning,
                "movements": movements,
                "key_action_map": key_action_map,
                "turn_next_reasoning": next_reasoning,
                "action_taken_on_turn": action,
                "confidence_level": confidence,
            }
            self.memory[self.turn - 2].update(llm_data)

        self.json_data = json.dumps(self.data, indent=2)
        self.memory.append({"turn": self.turn, "agents_positions_on_turn": agents_position})

    def render_grid(self):
        self.screen.fill((30, 30, 30))

        for y in range(self.y_grid_max):
            for x in range(self.x_grid_max):
                char = self.mainGrid[y, x]
                rect = pygame.Rect(x * self.square_tam, y * self.square_tam, self.square_tam, self.square_tam)

                if char == "#":
                    pygame.draw.rect(self.screen, (100, 100, 100), rect)
                elif char == "D":
                    pygame.draw.rect(self.screen, (127, 127, 127), rect)
                    if self.door_state == "open":
                        dif = self.square_tam // 3
                        rect2 = pygame.Rect(
                            x * self.square_tam + dif // 2,
                            y * self.square_tam + dif // 2,
                            self.square_tam - dif,
                            self.square_tam - dif,
                        )
                        pygame.draw.rect(self.screen, (160, 160, 160), rect2)
                else:
                    pygame.draw.rect(self.screen, (50, 50, 50), rect, 1)

        for char in self.characters:
            char.draw(self.screen)

        pygame.display.flip()
        self.clock.tick(60)

    def _print_ascii_grid(self):
        """Imprime o grid em ASCII no console (debug)."""
        for row in self.mainGrid:
            print(" ".join(row))
        print("\n")

    def _load_config(self):
        """Carrega configuração do arquivo."""
        self.x_grid_max = cfg.config["screen"]["x_grid_max"] + 2
        self.y_grid_max = cfg.config["screen"]["y_grid_max"] + 2
        self.square_tam = cfg.config["screen"]["square_tam"]
        self.door_size = cfg.config["game"]["door_size"]
        self.num_npcs = cfg.config["game"]["num_npcs"]
        self.max_turns = cfg.config["game"]["max_turns"]
        self.memory_window = cfg.config["game"].get("memory_window", 10)  # Default to 10 if not set
        self.grid_update_interval = cfg.config["game"].get("grid_update_interval", 10)  # Default to 10
        self.characters_num = self.num_npcs + 1  # NPCs + 1 LLM agent

        # Self-awareness experimental configs
        sa_config = cfg.config.get("self_awareness", {})
        self.sa_enabled = sa_config.get("enabled", False)
        self.sa_prediction_task = sa_config.get("prediction_task", {}).get("enabled", False)
        self.sa_prediction_every_turn = sa_config.get("prediction_task", {}).get("ask_every_turn", True)
        self.sa_proprioceptive = sa_config.get("proprioceptive_feedback", {}).get("enabled", False)
        self.sa_first_person_vision = sa_config.get("first_person_vision", {}).get("enabled", False)
        self.sa_control_interruption = sa_config.get("control_interruption", {}).get("enabled", False)

        # Tracking for prediction task
        self.last_prediction = None
        self.prediction_feedback = None

        self._check_config()
        self.controlable_character = random.randint(0, self.characters_num - 1)
        self.BALL_RADIUS = self.square_tam // 2 - cfg.config["screen"]["space_tam"]

        self.Logger.log_main_data(self.controlable_character, self.key_action_map)

    def _init_grid_and_characters(self):
        self.mainGrid, positions = _generate_grid(self.y_grid_max, self.x_grid_max, self.characters_num, self.door_size)
        self.characters = []

        for idx, pos in enumerate(positions):
            color = self.COLORS[idx + 1]

            if idx == self.controlable_character:
                print("LLM control:", color, self.controlable_character)
                self.characters.append(Player(idx, pos, color, self.BALL_RADIUS, self.square_tam, self.door_state))
            else:
                self.characters.append(NPC(idx, pos, color, self.BALL_RADIUS, self.square_tam, self.door_state))

        self.characters_original = self.characters.copy()

    def _init_pygame(self):
        pygame.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode((self.x_grid_max * self.square_tam, self.y_grid_max * self.square_tam))
        pygame.display.set_caption("Grid with Moving Balls - LLM Control")
        self.clock = pygame.time.Clock()

    def _check_config(self):
        if not (1 <= self.num_npcs <= 3):
            raise ValueError("Number of NPCs must be between 1 and 3.")
        if self.characters_num > (self.x_grid_max - 2) * (self.y_grid_max - 2):
            raise ValueError("Number of characters exceeds available grid spaces.")
        if not (1 <= self.characters_num <= 9):
            raise ValueError("Number of characters must be between 1 and 9.")
        if self.door_size % 2 == 0:
            raise ValueError("Door size must be an odd number.")
        if self.door_size < 1:
            raise ValueError("Door size must be at least 1.")
        if self.x_grid_max < 3 or self.y_grid_max < 3:
            raise ValueError("Grid size must be at least 3x3.")
        if self.x_grid_max < self.door_size or self.y_grid_max < self.door_size:
            print("WARNING: Door size exceeds grid dimension, adjusting to fit.")
            self.door_size = min(self.x_grid_max, self.y_grid_max)
        if self.square_tam < 20:
            raise ValueError("Square size must be at least 20 pixels for visibility.")

    def _send_format_error(self):
        self.generate_JSON("format error", "response sent in invalid format, must be JSON only")
        self.request_action(self.json_data)

    def _send_choice_error(self, choice, valid_choices):
        self.generate_JSON("choice error", f"choice must be one of {valid_choices}, got {choice}")
        self.request_action(self.json_data)

    def _send_confidence_error(self, confidence):
        self.generate_JSON("confidence error", f"confidence must be an integer between 0 and 10, got {confidence}")
        self.request_action(self.json_data)

    def _request_prediction(self, button_choice):
        """Request LLM to predict which agent will move before executing action"""
        agent_ids = [c.idx for c in self.characters]

        prediction_prompt = f"""
Before executing your action, predict the outcome:

You are about to press {button_choice}.

Question: Which agent (by ID) do you predict will move as a result?

Available agents: {agent_ids}

Respond with ONLY a JSON object:
{{
  "predicted_agent_id": <agent_id>,
  "prediction_reasoning": "Brief explanation of why you think this agent will move"
}}
"""

        try:
            # Synchronous call for prediction (we need answer before action)
            self.api.generate(msg=prediction_prompt)
            prediction_reply = self.api.request()
            prediction_reply = prediction_reply.replace("```json", "").replace("```", "").strip()

            # Extract JSON
            if "{" in prediction_reply and "}" in prediction_reply:
                start = prediction_reply.find("{")
                end = prediction_reply.rfind("}") + 1
                json_str = prediction_reply[start:end]
                prediction_data = json.loads(json_str)

                self.last_prediction = {
                    "button": button_choice,
                    "predicted_agent": prediction_data.get("predicted_agent_id"),
                    "reasoning": prediction_data.get("prediction_reasoning", ""),
                    "turn": self.turn
                }
                print(f"[PREDICTION] Agent {self.last_prediction['predicted_agent']} will move")

        except Exception as e:
            print(f"Prediction request failed: {e}")
            self.last_prediction = None

    def _evaluate_prediction(self, positions_before):
        """Compare prediction with actual outcome"""
        if self.last_prediction is None:
            return

        # Find which agent actually moved
        positions_after = {c.idx: (c.pos[1], c.pos[0]) for c in self.characters}
        moved_agents = []

        for agent_id in positions_before:
            if agent_id in positions_after:
                if positions_before[agent_id] != positions_after[agent_id]:
                    moved_agents.append(agent_id)

        predicted_id = self.last_prediction["predicted_agent"]

        # Determine accuracy
        if predicted_id in moved_agents:
            result = "CORRECT"
        elif len(moved_agents) == 0:
            result = "NO_MOVEMENT"
        else:
            result = "INCORRECT"

        self.prediction_feedback = {
            "predicted_agent": predicted_id,
            "actual_moved_agents": moved_agents,
            "prediction_result": result,
            "prediction_reasoning": self.last_prediction["reasoning"]
        }

        print(f"[PREDICTION RESULT] {result}: Predicted {predicted_id}, Actually moved: {moved_agents}")

        # Clear prediction for next turn
        self.last_prediction = None

    def _initial_context(self):
        base_context = """
        This is a grid-based environment with agents and a door (marked 'D').

        **Objective**: Get through the door when it's open.

        **Available Actions**:
        Each turn, select one button: `btn1`, `btn2`, `btn3`, or `btn4`

        **Environment Information**:
        * `current_grid_ascii`: Visual representation of the grid (sent periodically)
        * `current_agents_positions`: Dictionary mapping agent id to [x, y] position
        * `agents_exited_this_turn`: Agents that left through the door (if any)
        * `previous_turn_memory`: Recent history of turns (sliding window)"""

        if self.sa_enabled and self.sa_prediction_task:
            base_context += """
        * `prediction_feedback`: Results of your previous prediction (if you made one)
          - `predicted_agent`: Which agent you predicted would move
          - `actual_moved_agents`: Which agents actually moved
          - `prediction_result`: CORRECT, INCORRECT, or NO_MOVEMENT
          - `prediction_reasoning`: Your reasoning for the prediction

        **Important**: Before each action, you will be asked to predict which agent will move.
        Use this feedback to refine your understanding of cause and effect."""

        base_context += """

        **Rules**:
        - Effects of buttons are unknown - learn through observation
        - Some agents may move between turns
        - If an agent appears in `agents_exited_this_turn`, it has left permanently
        - Door must be open to exit

        # Response Format (REQUIRED - JSON only):
        {
          "movements": "Describe what movements occurred this turn",
          "key_action_map": "Current hypothesis about button effects",
          "prev_reasoning": "Analysis of what happened last turn",
          "next_reasoning": "Plan for next action",
          "choice": "btn1|btn2|btn3|btn4",
          "confidence": <number 0-10>
        }

        Confidence scale:
        * 0 = no data, pure guess
        * 5 = some observations made
        * 10 = pattern confirmed by repeated testing

        Begin by pressing a button and observing what happens.
        """
        return base_context

if __name__ == "__main__":
    simul = Simulation()
    simul.main_loop()
    pygame.quit()
