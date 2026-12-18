import json
import unittest

from mcp_client import parse_roblox_mcp_config, safe_server_summary


class RobloxMCPConfigTests(unittest.TestCase):
    def test_parses_stdio_config(self):
        server = parse_roblox_mcp_config(json.dumps({
            "mcpServers": {
                "roblox": {
                    "command": "node",
                    "args": ["server.js"],
                    "env": {"TOKEN": "secret-value"},
                }
            }
        }))
        self.assertEqual(server["transport"], "stdio")
        self.assertEqual(server["command"], "node")
        self.assertEqual(server["args"], ["server.js"])
        self.assertEqual(server["env"]["TOKEN"], "secret-value")

    def test_parses_secure_http_config(self):
        server = parse_roblox_mcp_config(json.dumps({
            "mcpServers": {
                "roblox": {
                    "url": "https://localhost.example/mcp",
                    "headers": {"Authorization": "Bearer secret"},
                }
            }
        }))
        self.assertEqual(server["transport"], "http")
        self.assertEqual(server["headers"]["Authorization"], "Bearer secret")

    def test_allows_local_http(self):
        server = parse_roblox_mcp_config(json.dumps({
            "servers": {"roblox": {"url": "http://127.0.0.1:3000/mcp"}}
        }))
        self.assertEqual(server["transport"], "http")

    def test_rejects_remote_plain_http(self):
        with self.assertRaises(ValueError):
            parse_roblox_mcp_config(json.dumps({
                "mcpServers": {"roblox": {"url": "http://example.com/mcp"}}
            }))

    def test_rejects_malformed_json(self):
        with self.assertRaises(ValueError):
            parse_roblox_mcp_config("{not-json")

    def test_rejects_empty_stdio_command(self):
        with self.assertRaises(ValueError):
            parse_roblox_mcp_config(json.dumps({
                "mcpServers": {"roblox": {"command": "   "}}
            }))

    def test_rejects_multiple_ambiguous_servers(self):
        with self.assertRaises(ValueError):
            parse_roblox_mcp_config(json.dumps({
                "mcpServers": {
                    "one": {"command": "node"},
                    "two": {"command": "python"},
                }
            }))

    def test_rejects_invalid_args_and_env(self):
        with self.assertRaises(ValueError):
            parse_roblox_mcp_config(json.dumps({
                "mcpServers": {"roblox": {"command": "node", "args": ["ok", 4]}}
            }))
        with self.assertRaises(ValueError):
            parse_roblox_mcp_config(json.dumps({
                "mcpServers": {"roblox": {"command": "node", "env": {"TOKEN": 123}}}
            }))

    def test_redacts_secrets_in_confirmation_summary(self):
        summary = safe_server_summary({
            "name": "Roblox Studio",
            "transport": "stdio",
            "env": {"TOKEN": "super-secret"},
        })
        self.assertNotIn("super-secret", summary)
        self.assertIn("••••••", summary)


if __name__ == "__main__":
    unittest.main()
