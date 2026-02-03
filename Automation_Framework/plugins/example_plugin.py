# Example Plugin: Mainframe (stub)
from .base_plugin import TestAutomationPlugin

class MainframePlugin(TestAutomationPlugin):
    def get_plugin_info(self):
        return {"name": "mainframe", "description": "Mainframe automation plugin"}
    async def initialize(self, config):
        self.config = config
        return True
    async def execute_action(self, action):
        # Stub: just echo action
        return {"status": "success", "action": action}
    async def cleanup(self):
        return True
    def get_supported_actions(self):
        return ["connect", "send_command", "disconnect"]
