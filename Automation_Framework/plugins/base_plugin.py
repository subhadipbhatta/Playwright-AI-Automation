# Base Plugin Interface (stub)
from abc import ABC, abstractmethod
class TestAutomationPlugin(ABC):
    @abstractmethod
    def get_plugin_info(self):
        pass
    @abstractmethod
    async def initialize(self, config):
        pass
    @abstractmethod
    async def execute_action(self, action):
        pass
    @abstractmethod
    async def cleanup(self):
        pass
    @abstractmethod
    def get_supported_actions(self):
        pass
