from dify_plugin import DifyPluginEnv, Plugin

# A first lookup of a new domain can take up to 45 seconds while Fidem gathers the public sources.
plugin = Plugin(DifyPluginEnv(MAX_REQUEST_TIMEOUT=120))

if __name__ == "__main__":
    plugin.run()
