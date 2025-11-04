import os
from datetime import datetime

import yaml


class mainConfig:
    def __init__(self):
        self.config = {
            "screen": {
                "x_grid_max": 64,
                "y_grid_max": 32,
                "square_tam": 10,
                "space_tam": 2,
            },
            "game": {"characters_num": 4},
        }

    def read_config(self):
        # Try mirror_test module path first
        config_paths = ["mirror_test/config/config.yaml", "config/config.yaml"]
        config_path = None

        for path in config_paths:
            if os.path.isfile(path):
                config_path = path
                break

        if config_path:
            with open(config_path) as yfile:
                # Load YAML configuration file
                data = yaml.load(yfile, Loader=yaml.loader.SafeLoader)
            self.config = data
        else:
            print("No config file. Loading default.")
            # Create config directory in mirror_test if it doesn't exist
            if not os.path.exists("mirror_test/config"):
                os.makedirs("mirror_test/config")
            # Write default configuration to file
            with open("mirror_test/config/config.yaml", "w") as yfile:
                yaml.dump(self.config, yfile)

    def update_config(self):
        timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        config_paths = ["mirror_test/config/config.yaml", "config/config.yaml"]
        config_path = None

        for path in config_paths:
            if os.path.isfile(path):
                config_path = path
                break

        if config_path:
            base_path = os.path.dirname(config_path)
            os.rename(config_path, f"{base_path}/config_{timestamp}.yaml")
            with open(config_path, "w") as yfile:
                yaml.dump(self.config, yfile)


if __name__ == "__main__":
    a = mainConfig()
    a.read_config()
