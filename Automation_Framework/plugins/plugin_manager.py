# Plugin Manager for registering and managing plugins
class PluginManager:
    def __init__(self):
        self.plugins = {}
    def register_plugin(self, name, plugin):
        self.plugins[name] = plugin
    async def initialize_all(self, configs):
        for name, plugin in self.plugins.items():
            await plugin.initialize(configs.get(name, {}))
    async def execute_plugin_action(self, name, action):
        plugin = self.plugins.get(name)
        if plugin:
            return await plugin.execute_action(action)
        return None
    def get_available_plugins(self):
        return list(self.plugins.keys())
