import yaml
import os

class Settings:
    def __init__(self):
        self.config = self.load_config()
        
    def load_config(self):
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "config.yaml")
        if not os.path.exists(config_path):
             # Fallback for when running from backend dir
             config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config.yaml")
        
        with open(config_path, "r") as f:
            return yaml.safe_load(f)

    @property
    def app_host(self):
        return self.config.get("app", {}).get("host", "0.0.0.0")

    @property
    def app_port(self):
        return self.config.get("app", {}).get("port", 11000)

    @property
    def project_root(self):
        return self.config.get("app", {}).get("project_root", "backend/user_projects")

settings = Settings()
